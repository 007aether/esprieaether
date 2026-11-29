import test, { after, before } from 'node:test';
import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  withTtlCache, readGsmSnapshot, readIntegrationCatalog, readHomedockWidgets,
  readPandaSnapshot,
} from '../api/rest_services.mjs';
import { createDashboardServer } from '../api/server.mjs';

let dir;
let server;
let base;
let gsmStatusPath;
let gsmWorkersPath;
let gsmModelTrialPath;
let pandaLocalPath;
let integrationsDir;
let reportsDir;
let kanbanPath;

const now = new Date().toISOString();
const stale = new Date(Date.now() - 8 * 24 * 60 * 60 * 1000).toISOString();

function gsmFixture(checkedAt = now) {
  return {
    ok: true,
    status: 'live_verified',
    readOnly: true,
    checkedAt,
    expiresAt: checkedAt,
    online: 10,
    discovered: 10,
    devices: [
      { serial: 'aaa', model: 'SM-G955U1', sim_state: 'READY', battery_level: 91,
        abi: 'arm64-v8a', root: false, termux: false },
      { serial: 'bbb', model: 'SM-G9550', sim_state: 'ABSENT', battery_level: 42,
        abi: 'arm64-v8a', root: false, termux: false },
    ],
    errors: [],
  };
}

function pandaFixture(status = 'needs_user_data', checkedAt = now) {
  return {
    status,
    ok: false,
    executed: false,
    checkedAt,
    reason: 'aucune SIM READY prouvée localement',
    fleet: {
      evidenceFresh: true, checkedAt, adbOnline: 20, simReady: 0, readySerials: [],
    },
    endpoint: { transport: 'local_adb_loopback', adbPort: '5038', readOnly: true },
  };
}

before(async () => {
  dir = await mkdtemp(join(tmpdir(), 'sunnavok-rest2-'));
  gsmStatusPath = join(dir, 'gsm_status.json');
  gsmWorkersPath = join(dir, 'gsm_workers.json');
  gsmModelTrialPath = join(dir, 'gsm_model_trial.json');
  pandaLocalPath = join(dir, 'panda_local_connector.json');
  integrationsDir = join(dir, 'integrations');
  reportsDir = join(dir, 'reports');
  kanbanPath = join(dir, 'kanban.md');
  await mkdir(integrationsDir, { recursive: true });
  await mkdir(reportsDir, { recursive: true });
  await writeFile(gsmStatusPath, JSON.stringify(gsmFixture()), 'utf8');
  await writeFile(gsmWorkersPath, JSON.stringify({ status: 'needs_user_data', online: 0 }), 'utf8');
  await writeFile(gsmModelTrialPath, JSON.stringify({
    status: 'needs_user_data', ready: false, reason: 'fichiers absents', maxModelMb: 600,
  }), 'utf8');
  await writeFile(pandaLocalPath, JSON.stringify(pandaFixture()), 'utf8');
  await mkdir(join(integrationsDir, 'alpha'), { recursive: true });
  await writeFile(join(integrationsDir, 'alpha', 'package.json'), '{}\n', 'utf8');
  await writeFile(join(integrationsDir, 'beta'), 'x', 'utf8');
  await writeFile(join(reportsDir, 'one.json'), '{}', 'utf8');
  await writeFile(kanbanPath, '# board\n\n## todo\n- [ ] tâche\n\n## doing\n\n## done\n', 'utf8');
  server = createDashboardServer({
    gsmStatusPath, gsmWorkersPath, gsmModelTrialPath, pandaLocalPath,
    integrationsDir, reportsDir, kanbanPath,
    log: () => {},
  });
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  base = `http://127.0.0.1:${server.address().port}`;
});

after(async () => {
  if (server) await new Promise((resolve) => server.close(resolve));
  if (dir) await rm(dir, { recursive: true, force: true });
});

test('REST J154: withTtlCache ne recharge pas tant que le TTL n’est pas dépassé', async () => {
  const cache = new Map();
  let clock = 1000;
  let reads = 0;
  const loader = async () => { reads += 1; return { reads }; };
  const options = { cache, ttlMs: 1000, now: () => clock };
  assert.equal((await withTtlCache('a', loader, options)).reads, 1);
  assert.equal((await withTtlCache('a', loader, options)).reads, 1);
  assert.equal(reads, 1);
  clock += 1001;
  assert.equal((await withTtlCache('a', loader, options)).reads, 2);
  assert.equal(reads, 2);
});

test('REST J154: readGsmSnapshot ne certifie que la preuve fraîche', async () => {
  const paths = { gsmStatusPath, gsmWorkersPath, gsmModelTrialPath };
  const fresh = await readGsmSnapshot(paths);
  assert.equal(fresh.status, 'live_verified');
  assert.equal(fresh.fresh, true);
  assert.equal(fresh.alert, null);
  assert.equal(fresh.online, 10);
  assert.equal(fresh.readOnly, true);
  assert.equal(fresh.simReady, 1);
  assert.equal(fresh.devices.length, 2);

  await writeFile(gsmStatusPath, JSON.stringify(gsmFixture(stale)), 'utf8');
  const old = await readGsmSnapshot(paths);
  assert.equal(old.status, 'implemented_unverified');
  assert.equal(old.fresh, false);
  assert.equal(old.alert, 'expired');

  await rm(gsmStatusPath);
  const none = await readGsmSnapshot(paths);
  assert.equal(none.status, 'needs_user_data');
  assert.equal(none.alert, 'no_evidence');
  await writeFile(gsmStatusPath, JSON.stringify(gsmFixture()), 'utf8');
});

test('REST J154: readIntegrationCatalog détecte la stack sans rien exécuter', async () => {
  const catalog = await readIntegrationCatalog(integrationsDir);
  assert.equal(catalog.count, 1);
  assert.deepEqual(catalog.integrations[0], { name: 'alpha', stack: 'node', status: 'present' });
});

test('REST J154: readHomedockWidgets agrège les fichiers locaux', async () => {
  const widgets = await readHomedockWidgets({ reportsDir, gsmStatusPath, kanbanPath });
  assert.equal(widgets.reports, 1);
  assert.equal(widgets.gsm.status, 'live_verified');
  assert.equal(widgets.kanban.todo, 1);
});

test('REST J154: la passerelle sert GSM, integrations et homedock', async () => {
  const gsm = await fetch(`${base}/api/rest/gsm/status`);
  assert.equal(gsm.status, 200);
  const body = await gsm.json();
  assert.equal(body.status, 'live_verified');
  assert.equal(body.readOnly, true);
  assert.equal(typeof body.requestId, 'string');

  const integrations = await fetch(`${base}/api/rest/integrations/list`);
  assert.equal(integrations.status, 200);
  assert.equal((await integrations.json()).count, 1);

  const widgets = await fetch(`${base}/api/rest/homedock/widgets`);
  assert.equal(widgets.status, 200);
  assert.equal((await widgets.json()).reports, 1);
});

test('J155: la page d’accueil affiche un état GSM réel, pas une statique', async () => {
  const response = await fetch(`${base}/`);
  assert.equal(response.status, 200);
  const html = await response.text();
  assert.match(html, /id="gsm-status"/);
  assert.match(html, /id="gsm-refresh"/);
  assert.match(html, /id="gsm-alert"/);
  const script = await (await fetch(`${base}/app.js`)).text();
  assert.match(script, /\/api\/rest\/gsm\/status/);
  assert.match(script, /refreshGsmStatus/);
});

test('J155: le HUD :3860 affiche aussi l’état GSM en lecture seule', async () => {
  const root = dirname(dirname(fileURLToPath(import.meta.url)));
  const hud = await readFile(join(root, 'esprieaether', 'G0DM0D3', 'out', 'jarvis.html'), 'utf8');
  assert.match(hud, /id="gsm"/);
  assert.match(hud, /\/jarvis\/api\/rest\/gsm\/status/);
  assert.match(hud, /function renderGsm\(/);
});

test('S2: readPandaSnapshot refuse live_verified et ne prétend jamais à une action', async () => {
  const ok = await readPandaSnapshot({ pandaLocalPath });
  assert.equal(ok.status, 'needs_user_data');
  assert.equal(ok.ok, false);
  assert.equal(ok.executed, false);
  assert.equal(ok.fleet.adbOnline, 20);
  assert.equal(ok.fleet.simReady, 0);
  assert.equal(ok.endpoint.cloudContacted, false);
  assert.equal(ok.endpoint.deviceActionExecuted, false);

  await writeFile(pandaLocalPath, JSON.stringify(pandaFixture('live_verified')), 'utf8');
  const forbidden = await readPandaSnapshot({ pandaLocalPath });
  assert.equal(forbidden.status, 'needs_user_data');
  assert.equal(forbidden.reason, 'live_verified_not_allowed_here');

  await writeFile(pandaLocalPath, JSON.stringify(pandaFixture('needs_user_data', stale)), 'utf8');
  const old = await readPandaSnapshot({ pandaLocalPath });
  assert.equal(old.status, 'needs_user_data');
  assert.equal(old.reason, 'expired');

  await rm(pandaLocalPath);
  const none = await readPandaSnapshot({ pandaLocalPath });
  assert.equal(none.status, 'needs_user_data');
  assert.equal(none.reason, 'no_local_panda_evidence');
  await writeFile(pandaLocalPath, JSON.stringify(pandaFixture()), 'utf8');
});

test('S2: la passerelle sert Panda uniquement en GET', async () => {
  const response = await fetch(`${base}/api/rest/panda/status`);
  assert.equal(response.status, 200);
  const body = await response.json();
  assert.equal(body.executed, false);
  assert.equal(body.endpoint.readOnly, true);
  assert.equal(typeof body.requestId, 'string');
  const denied = await fetch(`${base}/api/rest/panda/status`, { method: 'POST' });
  assert.notEqual(denied.status, 200);
});

test('S2: les deux interfaces affichent Panda sans POST ni onclick', async () => {
  const root = dirname(dirname(fileURLToPath(import.meta.url)));
  const html = await readFile(join(root, 'dashboard', 'index.html'), 'utf8');
  const script = await readFile(join(root, 'dashboard', 'app.js'), 'utf8');
  const hud = await readFile(join(root, 'esprieaether', 'G0DM0D3', 'out', 'jarvis.html'), 'utf8');
  assert.match(html, /id="panda-status"/);
  assert.match(script, /\/api\/rest\/panda\/status/);
  assert.match(script, /refreshPandaStatus/);
  assert.match(hud, /id="panda"/);
  assert.match(hud, /\/jarvis\/api\/rest\/panda\/status/);
  assert.match(hud, /function renderPanda\(/);
  for (const source of [script, hud]) {
    assert.doesNotMatch(source, /onclick/);
    assert.doesNotMatch(source, /method:\s*['"]POST['"]/);
  }
});
