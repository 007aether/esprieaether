import test, { after, before } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { readAetherGsmSnapshot } from '../api/rest_services.mjs';
import { createDashboardServer } from '../api/server.mjs';

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const now = new Date().toISOString();
const stale = new Date(Date.now() - 8 * 24 * 60 * 60 * 1000).toISOString();
let dir;
let server;
let base;
let gsmStatusPath;
let reportsDir;

function fixture(checkedAt = now) {
  return {
    status: 'live_verified', checkedAt, online: 20, adbPort: '5038',
    devices: [
      { serial: 'aaa', model: 'S1', sim_state: 'READY', battery_level: 90, root: false },
      { serial: 'bbb', model: 'S2', sim_state: 'ABSENT', battery_level: 60, root: false },
    ],
  };
}

before(async () => {
  dir = await mkdtemp(join(tmpdir(), 'aether-gsm-'));
  gsmStatusPath = join(dir, 'gsm_status.json');
  reportsDir = join(dir, 'reports');
  await mkdir(reportsDir, { recursive: true });
  await writeFile(gsmStatusPath, JSON.stringify(fixture()), 'utf8');
  server = createDashboardServer({ gsmStatusPath, reportsDir, log: () => {} });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  base = `http://127.0.0.1:${server.address().port}`;
});

after(async () => {
  if (server) await new Promise((resolve) => server.close(resolve));
  if (dir) await rm(dir, { recursive: true, force: true });
});

test('D4: readAetherGsmSnapshot ne lit que le dossier local et n’exécute rien', async () => {
  const fresh = await readAetherGsmSnapshot({ gsmStatusPath });
  assert.equal(fresh.program, 'AETHER-GSM');
  assert.equal(fresh.status, 'implemented_unverified');
  assert.equal(fresh.executed, false);
  assert.equal(fresh.fleet.online, 20);
  assert.equal(fresh.fleet.simReady, 1);
  assert.deepEqual(fresh.fleet.readySerials, ['aaa']);
  assert.equal(fresh.ui.actionsEnabled, false);
  assert.equal(fresh.endpoint.deviceActionExecuted, false);

  await writeFile(gsmStatusPath, JSON.stringify(fixture(stale)), 'utf8');
  const old = await readAetherGsmSnapshot({ gsmStatusPath });
  assert.equal(old.status, 'needs_user_data');
  assert.equal(old.fleet.devices.length, 0);
  assert.notEqual(old.status, 'live_verified');
  await writeFile(gsmStatusPath, JSON.stringify(fixture()), 'utf8');
});

test('D4: la passerelle sert AETHER-GSM uniquement en GET', async () => {
  const response = await fetch(`${base}/api/rest/aether-gsm/status`);
  assert.equal(response.status, 200);
  const body = await response.json();
  assert.equal(body.program, 'AETHER-GSM');
  assert.equal(body.executed, false);
  assert.equal(body.endpoint.readOnly, true);
  const denied = await fetch(`${base}/api/rest/aether-gsm/status`, { method: 'POST' });
  assert.notEqual(denied.status, 200);
});

test('D4: interface locale sans POST ni onclick ni ressource externe', async () => {
  const response = await fetch(`${base}/aether_gsm.html`);
  assert.equal(response.status, 200);
  const html = await response.text();
  assert.match(html, /AETHER-GSM/);
  assert.match(html, /\/api\/rest\/aether-gsm\/status/);
  assert.match(html, /id="devices"/);
  assert.doesNotMatch(html, /onclick/);
  assert.doesNotMatch(html, /method:\s*['"]POST['"]/);
  assert.doesNotMatch(html, /https?:\/\/(?!127\.0\.0\.1|localhost)/);
});

test('D4: les deux modules restent sans exécuteur ni action device', async () => {
  const py = await readFile(join(root, 'esprieaether', 'src', 'aether_gsm.py'), 'utf8');
  const js = await readFile(join(root, 'api', 'rest_services.mjs'), 'utf8');
  for (const forbidden of ['subprocess', 'requests', 'urllib', 'socket', 'touping', 'adb shell']) {
    assert.doesNotMatch(py, new RegExp(forbidden.replace('.', '\\.')));
  }
  assert.match(js, /readAetherGsmSnapshot/);
  assert.match(js, /deviceActionExecuted: false/);
});
