import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { test } from 'node:test';

// CLAUDE.md is the agent-facing entry point for this repo (US-Council/usiva#35,
// hypervoid/admiral#197). These checks keep it short, dated and pointing at the
// fleet standards instead of copying them.

const claudeFile = new URL('../CLAUDE.md', import.meta.url);

test('CLAUDE.md exists and no AGENTS.md is created alongside it', () => {
  assert.ok(existsSync(claudeFile), 'CLAUDE.md must exist at the repository root');
  assert.equal(
    existsSync(new URL('../AGENTS.md', import.meta.url)),
    false,
    'AGENTS.md must not be created for this repo',
  );
});

test('CLAUDE.md is about 40 lines at most', () => {
  const lines = readFileSync(claudeFile, 'utf8').split('\n');
  assert.ok(lines.length <= 41, `CLAUDE.md has ${lines.length} lines; limit is about 40`);
});

test('CLAUDE.md has a title and the verification date line', () => {
  const text = readFileSync(claudeFile, 'utf8');
  assert.match(text, /^# .+/m, 'a top-level title is required');
  assert.match(text, /^_Last verified: 2026-12-06\._$/m, 'the verification date line is required');
});

test('CLAUDE.md names the owning unit and the real build, test and ship commands', () => {
  const text = readFileSync(claudeFile, 'utf8');
  assert.match(text, /reserve/, 'the owning unit (reserve) must be named');
  assert.match(text, /cmd-reserve/, 'the Commander (cmd-reserve) must be named');
  assert.match(text, /corepack pnpm install --frozen-lockfile/, 'the install command is required');
  assert.match(text, /pnpm test/, 'the test command is required');
  assert.match(text, /pnpm run audit/, 'the production audit command is required');
  assert.match(text, /CI builds; never build locally/, 'the never-build-locally rule is required');
});

test('CLAUDE.md points to the fleet standards and the ownership statement without copying them', () => {
  const text = readFileSync(claudeFile, 'utf8');
  assert.match(text, /~\/\.claude\/CLAUDE\.md/, 'the fleet standards pointer is required');
  assert.match(
    text,
    /hypervoid\/hyperharness src\/hyperharness\/prompts\/ownership\.md/,
    'the ownership statement pointer is required',
  );
});

test('CLAUDE.md names no secret values or credential paths', () => {
  const text = readFileSync(claudeFile, 'utf8');
  assert.doesNotMatch(text, /omlab-secrets|AKV|glpat-|ghp_|-----BEGIN/, 'no secret store paths or token material');
});
