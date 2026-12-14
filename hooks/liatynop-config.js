#!/usr/bin/env node
'use strict';
const fs = require('fs');
const os = require('os');
const path = require('path');

const DEFAULT_MODE = 'full';
const MODES = new Set(['lite', 'full', 'ultra']);

function normalizeMode(value) {
  const mode = String(value || '').trim().toLowerCase();
  return MODES.has(mode) ? mode : null;
}

function getConfigDir() {
  return process.env.LIATYNOP_CONFIG_DIR || path.join(os.homedir(), '.liatynop');
}

function getModePath() {
  return path.join(getConfigDir(), 'mode');
}

function readMode() {
  try {
    return normalizeMode(fs.readFileSync(getModePath(), 'utf8')) || DEFAULT_MODE;
  } catch (e) {
    return DEFAULT_MODE;
  }
}

function setMode(mode) {
  const dir = getConfigDir();
  fs.mkdirSync(dir, { recursive: true });
  const tmp = getModePath() + '.' + process.pid + '.tmp';
  fs.writeFileSync(tmp, mode + '\n');
  fs.renameSync(tmp, getModePath());
}

function clearMode() {
  try { fs.unlinkSync(getModePath()); } catch (e) { /* best effort */ }
}

module.exports = { DEFAULT_MODE, MODES, clearMode, getConfigDir, getModePath, normalizeMode, readMode, setMode };
