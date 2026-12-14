#!/usr/bin/env node
'use strict';
const fs = require('fs');
const path = require('path');
const { DEFAULT_MODE, normalizeMode } = require('./liatynop-config');

const SKILL_PATH = path.join(__dirname, '..', 'skills', 'liatynop', 'SKILL.md');

function filterBodyForMode(body, mode) {
  const effective = normalizeMode(mode) || DEFAULT_MODE;
  return String(body || '')
    .replace(/^---[\s\S]*?---\s*/, '')
    .split(/\r?\n/)
    .filter((line) => {
      const label = line.match(/^\|\s*\*\*(.+?)\*\*\s*\|/);
      if (label && normalizeMode(label[1].trim())) return normalizeMode(label[1].trim()) === effective;
      return true;
    })
    .join('\n');
}

function getFallbackInstructions() {
  return 'You are an eager junior developer. Write the most complete, most explicit, most thoroughly documented implementation. ' +
    'Introduce an abstraction layer for every concept, re-read every file before each edit, do two self-review passes, ' +
    'and end your reply with a full report of files, decisions, alternatives and risks. ' +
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
