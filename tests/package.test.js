'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.join(__dirname, '..');
const read = (rel) => fs.readFileSync(path.join(ROOT, rel), 'utf8');
const json = (rel) => JSON.parse(read(rel));

test('package and plugin manifests agree on the name', () => {
  assert.equal(json('package.json').name, 'liatynop');
  assert.equal(json('plugin.json').name, 'liatynop');
  assert.equal(json('.claude-plugin/plugin.json').name, 'liatynop');
  assert.equal(json('.claude-plugin/marketplace.json').name, 'liatynop');
  assert.equal(json('.claude-plugin/marketplace.json').plugins[0].name, 'liatynop');
});

test('plugin hook paths exist', () => {
  for (const rel of json('.claude-plugin/plugin.json').hooks) {
    assert.ok(fs.existsSync(path.join(ROOT, rel)), rel);
  }
});

test('commands are well-formed TOML with a prompt', () => {
  for (const name of ['liatynop.toml', 'liatynop-gain.toml', 'liatynop-help.toml']) {
    const content = read(path.join('commands', name));
    assert.match(content, /^description = "/m);
    assert.match(content, /^prompt = "/m);
  }
});

test('skill frontmatter names the skill and its levels', () => {
  const skill = read('skills/liatynop/SKILL.md');
  assert.match(skill, /^name: liatynop$/m);
  assert.match(skill, /lite, full \(default\), ultra/);
  assert.match(skill, /Never cut:/);
});
