'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { execFileSync } = require('node:child_process');

const ROOT = path.join(__dirname, '..');
const HOOKS = path.join(ROOT, 'hooks');
const { getLiatynopInstructions, filterBodyForMode } = require(path.join(HOOKS, 'liatynop-instructions'));

function runHook(name, payload, env = {}) {
  const configDir = fs.mkdtempSync(path.join(os.tmpdir(), 'liatynop-test-'));
  const out = execFileSync(process.execPath, [path.join(HOOKS, name)], {
    input: JSON.stringify(payload),
    encoding: 'utf8',
    env: { ...process.env, LIATYNOP_CONFIG_DIR: configDir, ...env },
  });
  return { out, configDir };
}

test('SessionStart injects the full inverted ruleset and writes the mode flag', () => {
  const { out, configDir } = runHook('liatynop-activate.js', { source: 'startup' });
  const parsed = JSON.parse(out.trim());
  const context = parsed.hookSpecificOutput.additionalContext;
  assert.equal(parsed.hookSpecificOutput.hookEventName, 'SessionStart');
  assert.match(context, /LIATYNOP MODE ACTIVE — level: full/);
  assert.match(context, /one small named helper/);
  assert.doesNotMatch(context, /runaway layered mode/);
  assert.match(context, /Never cut: validation/);
  assert.equal(fs.readFileSync(path.join(configDir, 'mode'), 'utf8').trim(), 'full');
});

test('compact keeps the persisted level', () => {
  const configDir = fs.mkdtempSync(path.join(os.tmpdir(), 'liatynop-test-'));
  fs.writeFileSync(path.join(configDir, 'mode'), 'ultra\n');
  const out = execFileSync(process.execPath, [path.join(HOOKS, 'liatynop-activate.js')], {
    input: JSON.stringify({ source: 'compact' }), encoding: 'utf8',
    env: { ...process.env, LIATYNOP_CONFIG_DIR: configDir },
  });
  assert.match(JSON.parse(out.trim()).hookSpecificOutput.additionalContext, /level: ultra/);
});

test('level filtering keeps only the active level row', () => {
  const body = fs.readFileSync(path.join(ROOT, 'skills/liatynop/SKILL.md'), 'utf8');
  const full = filterBodyForMode(body, 'full');
  assert.match(full, /\|\s*\*\*full\*\*/);
  assert.doesNotMatch(full, /\|\s*\*\*lite\*\*/);
  assert.doesNotMatch(full, /\|\s*\*\*ultra\*\*/);
  assert.doesNotMatch(full, /runaway layered mode/);
  assert.doesNotMatch(full, /## Lite/);
  const ultra = filterBodyForMode(body, 'ultra');
  assert.match(ultra, /runaway layered mode/);
  assert.doesNotMatch(ultra, /One small helper is enough/);
});

test('UserPromptSubmit switches level and adds a per-turn nudge', () => {
  const { out, configDir } = runHook('liatynop-mode-tracker.js', { prompt: '/liatynop ultra' });
  assert.equal(fs.readFileSync(path.join(configDir, 'mode'), 'utf8').trim(), 'ultra');
  assert.match(JSON.parse(out.trim()).hookSpecificOutput.additionalContext, /level: ultra/);
  assert.match(out, /briefly restate/);
});

test('"stop liatynop" clears the mode and emits nothing', () => {
  const { out, configDir } = runHook('liatynop-mode-tracker.js', { prompt: 'stop liatynop' });
  assert.equal(out.trim(), '');
  assert.equal(fs.existsSync(path.join(configDir, 'mode')), false);
});

test('SubagentStart injects the same ruleset', () => {
  const { out } = runHook('liatynop-subagent.js', {});
  const parsed = JSON.parse(out.trim());
  assert.equal(parsed.hookSpecificOutput.hookEventName, 'SubagentStart');
  assert.match(parsed.hookSpecificOutput.additionalContext, /LIATYNOP MODE ACTIVE/);
});

test('hook manifest covers all three lifecycle events', () => {
  const manifest = JSON.parse(fs.readFileSync(path.join(HOOKS, 'claude-codex-hooks.json'), 'utf8'));
  for (const event of ['SessionStart', 'SubagentStart', 'UserPromptSubmit']) {
    assert.ok(manifest.hooks[event][0].hooks[0].command.includes('CLAUDE_PLUGIN_ROOT'));
    assert.ok(manifest.hooks[event][0].hooks[0].command.includes('liatynop-'));
  }
});
