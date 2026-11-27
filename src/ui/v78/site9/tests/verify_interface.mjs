#!/usr/bin/env node
// Dependency-free test of the actual inline Lauren script plus key package wiring.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';

const siteRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const landing = fs.readFileSync(path.join(siteRoot, 'index.html'), 'utf8');
const appHtml = fs.readFileSync(path.join(siteRoot, 'Lauren.html'), 'utf8');
const notes = fs.readFileSync(path.join(siteRoot, 'Lauren.md'), 'utf8');

assert.match(landing, /href="Lauren\.html"/, 'landing page should link to Lauren prototype');
assert.match(landing, /href="Lauren\.md"/, 'landing page should link to notes');
assert.match(appHtml, /href="index\.html"/, 'prototype should link back to B2 landing page');
assert.ok(notes.includes('Your apps'), 'companion notes should be included');
assert.doesNotMatch(appHtml, /https?:\/\//i, 'standalone prototype should not require external runtime URLs');
assert.doesNotMatch(appHtml, /\b(fetch|XMLHttpRequest|localStorage|sessionStorage)\b/, 'prototype should not silently transmit or persist input');

const scriptMatches = [...appHtml.matchAll(/<script>([\s\S]*?)<\/script>/gi)];
assert.equal(scriptMatches.length, 1, 'expect one inline script');
const script = scriptMatches[0][1];

class FakeElement {
  constructor(id) {
    this.id = id; this.value = ''; this.textContent = ''; this.className = '';
    this.disabled = false; this.hidden = false; this.focused = false;
    this.style = { animation: '' }; this.handlers = {};
    this.classList = { toggle: (name, yes) => { this[name] = !!yes; } };
  }
  addEventListener(type, fn) { this.handlers[type] = fn; }
  focus() { this.focused = true; }
  get offsetWidth() { return 1; }
  fire(type, event = {}) { assert.ok(this.handlers[type], `${this.id} has ${type} handler`); this.handlers[type](event); }
}
const ids = ['a','hint','bit','go','f','said','gate','app','wt'];
const els = Object.fromEntries(ids.map(id => [id, new FakeElement(id)]));
els.bit.textContent = '0'; els.gate.hidden = false; els.app.hidden = true; els.go.disabled = true;
const document = { getElementById: id => { assert.ok(els[id], `unexpected id ${id}`); return els[id]; } };
vm.runInNewContext(script, { document }, { timeout: 1000 });
assert.equal(els.a.focused, true, 'input should receive initial focus');

function typeAndValidate(value) { els.a.value = value; els.a.fire('input'); }
typeAndValidate('hello world');
assert.equal(els.go.disabled, true, 'fewer than three words must be rejected');
assert.match(els.hint.textContent, /Three or more/);
typeAndValidate('I like her');
assert.equal(els.go.disabled, true, 'short text must be rejected');
assert.equal(els.hint.textContent, 'Use at least 10 letters.');
typeAndValidate('aaaa aaaa aaaa');
assert.equal(els.go.disabled, true, 'repeated-character text must be rejected');
assert.equal(els.hint.textContent, 'Avoid repeating the same character.');
typeAndValidate('I like how she keeps learning');
assert.equal(els.go.disabled, false, 'valid text should enable the local transition');
assert.equal(els.bit.textContent, '1');
let prevented = false;
els.f.fire('submit', { preventDefault() { prevented = true; } });
assert.equal(prevented, true, 'form submit must not navigate away');
assert.equal(els.gate.hidden, true, 'valid response should hide the intro gate');
assert.equal(els.app.hidden, false, 'valid response should reveal the app list');
assert.equal(els.said.textContent, 'You like: “I like how she keeps learning”');
assert.equal(els.wt.focused, true, 'focus should move to the revealed heading');

console.log('PASS: project links, offline/local-only boundary, invalid-input rejection, valid transition, content insertion, and focus handling');
