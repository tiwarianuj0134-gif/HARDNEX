import { test } from 'node:test';
import assert from 'node:assert/strict';
import { resolveApiBaseUrl } from './apiBase.ts';

test('defaults to the local backend when no URL is configured', () => {
  assert.equal(resolveApiBaseUrl(undefined), 'http://localhost:8000');
  assert.equal(resolveApiBaseUrl('  '), 'http://localhost:8000');
});

test('normalizes a configured backend URL', () => {
  assert.equal(resolveApiBaseUrl(' https://api.example.test/// '), 'https://api.example.test');
});
