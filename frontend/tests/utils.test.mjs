import test from 'node:test';
import assert from 'node:assert/strict';
import { buildArchitectureMermaid, buildApiSandboxEndpoints } from '../src/utils/projectArtifacts.js';
import { notify, subscribeToasts } from '../src/utils/toast.js';

test('buildArchitectureMermaid produces valid graph with dynamic domain modules', () => {
  const mermaid = buildArchitectureMermaid(
    { name: 'Clinic Portal' },
    [{ name: 'Patient Intake' }, { name: 'Billing' }],
    'Telehealth requirements',
  );
  assert.match(mermaid, /graph TD/);
  assert.match(mermaid, /Patient Intake/);
  assert.match(mermaid, /Billing/);
});

test('buildApiSandboxEndpoints derives REST CRUD operations from schema tables', () => {
  const endpoints = buildApiSandboxEndpoints(
    { name: 'Clinic Portal' },
    [],
    { tables: [{ name: 'patients', columns: [{ name: 'id' }, { name: 'full_name' }] }] },
  );
  assert.ok(endpoints.length >= 2);
  assert.ok(endpoints.some((e) => e.endpoint.includes('patients')));
});

test('toast store emits notifications and supports unsubscribe', () => {
  const received = [];
  const unsubscribe = subscribeToasts((toast) => received.push(toast));
  notify('Saved changes', 'success');
  unsubscribe();
  notify('Ignored after unsubscribe', 'info');
  assert.equal(received.length, 1);
  assert.equal(received[0].message, 'Saved changes');
  assert.equal(received[0].type, 'success');
});
