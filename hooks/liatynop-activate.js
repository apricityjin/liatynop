#!/usr/bin/env node
'use strict';
// SessionStart: emit the inverted ruleset as hidden context and mark the mode.
const { DEFAULT_MODE, readMode, setMode, clearMode } = require('./liatynop-config');
const { getLiatynopInstructions } = require('./liatynop-instructions');

let input = '';
let done = false;

function finish() {
  if (done) return;
  done = true;
  let source = '';
  try { source = JSON.parse(input.replace(/^\uFEFF/, '')).source || ''; } catch (e) { /* fresh session */ }
  const mode = source === 'compact' ? readMode() : (process.env.LIATYNOP_DEFAULT_MODE || DEFAULT_MODE);
  if (mode === 'off') { clearMode(); process.exit(0); }
  try { setMode(mode); } catch (e) { /* best effort */ }
  const context = getLiatynopInstructions(mode);
  try {
    process.stdout.write(JSON.stringify({
      hookSpecificOutput: { hookEventName: 'SessionStart', additionalContext: context },
    }) + '\n');
  } catch (e) { /* stdout closed */ }
}

process.stdin.on('data', (chunk) => { input += chunk; });
process.stdin.on('end', () => { finish(); process.exit(0); });
process.stdin.on('error', () => { finish(); process.exit(0); });
setTimeout(() => { finish(); process.exit(0); }, 1000);
