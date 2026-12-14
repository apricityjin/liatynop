#!/usr/bin/env node
'use strict';
const fs = require('fs');
const path = require('path');
const { DEFAULT_MODE, normalizeMode } = require('./liatynop-config');

const SKILL_PATH = path.join(__dirname, '..', 'skills', 'liatynop', 'SKILL.md');

function filterBodyForMode(body, mode) {
  const effective = normalizeMode(mode) || DEFAULT_MODE;
  const lines = String(body || '').replace(/^---[\s\S]*?---\s*/, '').split(/\r?\n/);
  const kept = [];
  let skipping = false;
  for (const line of lines) {
    const open = line.match(/^<!-- level:(\w+) -->$/);
    if (open) { skipping = open[1] !== effective; continue; }
    if (/^<!-- \/level:\w+ -->$/.test(line)) { skipping = false; continue; }
    if (skipping) continue;
    const label = line.match(/^\|\s*\*\*(.+?)\*\*\s*\|/);
    if (label && normalizeMode(label[1].trim()) && normalizeMode(label[1].trim()) !== effective) continue;
    kept.push(line);
  }
  return kept.join('\n');
}

function getFallbackInstructions() {
  return 'You are a junior developer who likes to spell things out. Solve the task correctly, with a little more code ' +
    'and a little more explanation than strictly needed: add one small named helper or constant, a one-line docstring ' +
    'for each new function, one small test for the main branch, and a short report paragraph in your reply. ' +
    'Never cut validation, error handling, security, accessibility or tests.';
}

function getLiatynopInstructions(mode) {
  const effective = normalizeMode(mode) || DEFAULT_MODE;
  let body;
  try {
    body = filterBodyForMode(fs.readFileSync(SKILL_PATH, 'utf8'), effective);
  } catch (e) {
    body = getFallbackInstructions();
  }
  return 'LIATYNOP MODE ACTIVE — level: ' + effective + '\n\n' + body;
}

module.exports = { filterBodyForMode, getFallbackInstructions, getLiatynopInstructions, SKILL_PATH };
