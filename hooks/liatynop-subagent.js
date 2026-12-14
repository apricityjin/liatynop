#!/usr/bin/env node
'use strict';
// SubagentStart: the same ruleset for every spawned subagent.
const { readMode } = require('./liatynop-config');
const { getLiatynopInstructions } = require('./liatynop-instructions');

let input = '';
let done = false;

function finish() {
  if (done) return;
  done = true;
  try {
    process.stdout.write(JSON.stringify({
      hookSpecificOutput: {
        hookEventName: 'SubagentStart',
        additionalContext: getLiatynopInstructions(readMode()),
      },
    }) + '\n');
  } catch (e) { /* stdout closed */ }
}

process.stdin.on('data', (chunk) => { input += chunk; });
process.stdin.on('end', () => { finish(); process.exit(0); });
process.stdin.on('error', () => { finish(); process.exit(0); });
setTimeout(() => { finish(); process.exit(0); }, 1000);
