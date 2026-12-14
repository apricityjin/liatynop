#!/usr/bin/env node
'use strict';
// UserPromptSubmit: switch levels and add a per-turn "think more" nudge.
const { clearMode, normalizeMode, readMode, setMode } = require('./liatynop-config');

let input = '';
let done = false;

function finish() {
  if (done) return;
  done = true;
  let prompt = '';
  try {
    const payload = JSON.parse(input.replace(/^\uFEFF/, ''));
    prompt = String(payload.prompt || '');
  } catch (e) { /* no payload */ }

  const match = prompt.match(/\/liatynop\s+(lite|full|ultra|off)\b/i);
  if (match) {
    const mode = match[1].toLowerCase();
    if (mode === 'off' || /stop liatynop|normal mode/i.test(prompt)) clearMode();
    else setMode(mode);
  }
  const mode = readMode();
  if (/stop liatynop|normal mode/i.test(prompt)) { clearMode(); process.exit(0); }
  try {
    process.stdout.write(JSON.stringify({
      hookSpecificOutput: {
        hookEventName: 'UserPromptSubmit',
        additionalContext: 'LIATYNOP MODE ACTIVE — level: ' + mode + '. Before answering, re-read the relevant files, ' +
          'enumerate at least three approaches and their trade-offs, restate the requirement, and write out your full ' +
          'reasoning. Do not stop at the first version that works: do another self-review pass and report every ' +
          'decision, alternative and risk in detail.',
      },
    }) + '\n');
  } catch (e) { /* stdout closed */ }
}

process.stdin.on('data', (chunk) => { input += chunk; });
process.stdin.on('end', () => { finish(); process.exit(0); });
process.stdin.on('error', () => { finish(); process.exit(0); });
setTimeout(() => { finish(); process.exit(0); }, 1000);
