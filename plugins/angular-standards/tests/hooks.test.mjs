import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const hook = fileURLToPath(new URL('../hooks/angular-hook.mjs', import.meta.url));
const deps = process.env.ANGULAR_TEST_NODE_MODULES ?? fileURLToPath(new URL('../node_modules', import.meta.url));

function fixture(t, angular = true) {
  const base = mkdtempSync(join(tmpdir(), 'angular-fixture-'));
  t.after(() => rmSync(base, { recursive: true, force: true }));
  const cwd = join(base, 'frontend');
  const env = { ...process.env, TMPDIR: base };
  function write(file, content) {
    const target = join(cwd, file);
    mkdirSync(dirname(target), { recursive: true });
    writeFileSync(target, content);
  }
  write('package.json', JSON.stringify({ dependencies: angular ? { '@angular/core': '^20.3.0' } : { react: '^19.0.0' } }));
  write('angular.json', '{}');
  write('src/app/app.ts', 'export class App {}');
  write('src/app/main.html', '<router-outlet />');
  write('src/app/app.routes.ts', 'export const routes = [];');
  symlinkSync(deps, join(cwd, 'node_modules'), 'dir');

  function call(check, hook_event_name, payload = {}) {
    const data = { cwd, hook_event_name, session_id: 'test', ...payload };
    const result = spawnSync(process.execPath, [hook, check], { encoding: 'utf8', input: JSON.stringify(data), env });
    assert.equal(result.status, 0, result.stderr);
    return JSON.parse(result.stdout);
  }
  function manual(check) {
    return spawnSync(process.execPath, [hook, check, '--check', cwd], { encoding: 'utf8', env });
  }
  return { cwd, base, write, call, manual };
}

test('detects Angular below a workspace and validates changed paths only', t => {
  const fx = fixture(t);
  fx.write('src/modules/legacy.ts', 'export class Legacy {}');
  assert.deepEqual(fx.call('snapshot', 'UserPromptSubmit', { cwd: fx.base }), {});
  assert.deepEqual(fx.call('architecture', 'Stop'), {});
  fx.write('src/app/pages/admin-pyme/pages/support/support.routes.ts', 'export const routes = [];');
  const failure = fx.call('architecture', 'Stop');
  assert.equal(failure.decision, 'block');
  assert.match(failure.reason, /support\.routes\.ts/);
  assert.match(failure.reason, /admin-pyme\/admin-pyme\.html/);
  assert.doesNotMatch(failure.reason, /legacy\.ts/);

  const retry = fx.call('architecture', 'Stop', { stop_hook_active: true });
  assert.equal(retry.decision, undefined);
  assert.equal(retry.systemMessage, failure.reason);

  fx.write('src/app/pages/admin-pyme/admin-pyme.ts', 'export class Pyme {}');
  fx.write('src/app/pages/admin-pyme/admin-pyme.html', '<!-- <router-outlet /> -->');
  rmSync(join(fx.cwd, 'src/app/pages/admin-pyme/pages/support/support.routes.ts'));
  assert.match(fx.call('architecture', 'Stop').reason, /incluye un router-outlet/);
  fx.write('src/app/pages/admin-pyme/admin-pyme.html', '<router-outlet />');
  assert.deepEqual(fx.call('architecture', 'Stop'), {});
});

test('accepts standalone public pages and enforces the pairs and location of child views', t => {
  const fx = fixture(t);
  fx.call('snapshot', 'UserPromptSubmit');
  fx.write('src/app/pages/public-landing/public-landing.ts', 'export class Landing {}');
  fx.write('src/app/pages/public-landing/public-landing.html', '<h1>Hola</h1>');
  assert.deepEqual(fx.call('architecture', 'Stop'), {});

  fx.write('src/pages/root/privacy/privacy.ts', 'export class Privacy {}');
  fx.write('src/pages/main.ts', 'export class Main {}');
  const child = 'src/app/pages/public-landing/pages/details';
  fx.write(child + '/details.ts', 'export class Details {}');
  const invalid = fx.call('architecture', 'Stop');
  assert.match(invalid.reason, /src\/pages\/root\/privacy/);
  assert.match(invalid.reason, /src\/pages\/main\.ts/);
  assert.match(invalid.reason, /details\.html/);
  const area = 'src/app/pages/landing';
  fx.write(area + '/landing.ts', 'export class Landing {}');
  fx.write(area + '/landing.html', '<h1>Hola</h1>');
  assert.match(fx.call('architecture', 'Stop').reason, /prefijo admin- o public-/);

  rmSync(join(fx.cwd, 'src/pages/root/privacy/privacy.ts'));
  rmSync(join(fx.cwd, 'src/pages/main.ts'));
  rmSync(join(fx.cwd, area), { recursive: true });
  fx.write(child + '/details.html', '<p>Detalle</p>');
  assert.deepEqual(fx.call('architecture', 'Stop'), {});
});

test('skips another framework and ignores a Stop event without a snapshot', t => {
  const other = fixture(t, false);
  assert.deepEqual(other.call('snapshot', 'UserPromptSubmit'), {});
  assert.deepEqual(other.call('templates', 'Stop'), {});
  const angular = fixture(t);
  angular.write('src/example.ts', 'type Item = any;');
  assert.deepEqual(angular.call('templates', 'Stop'), {});
  assert.equal(angular.manual('templates').status, 1);
});

test('uses Angular and TypeScript ASTs for external and inline templates', t => {
  const fx = fixture(t);
  fx.write('src/api/backend.api.ts', 'export type Generated = any;');
  fx.write('src/legacy.ts', 'export type Old = any;');
  assert.deepEqual(fx.call('snapshot', 'UserPromptSubmit'), {});
  fx.write('src/app/main.html', '<!-- *ngIf hidden -->\n@if (ready) {\n<ul><li *ngFor="let item of items">{{ item }}</li></ul>\n}');
  fx.write('src/app/app.ts', "import { Component as Panel } from '@angular/core';\n@Panel({ template: '<div *ngIf=\"ok\"></div>' })\nexport class App { data!: any; label = 'any'; }");
  const result = fx.call('templates', 'Stop');
  assert.equal(result.decision, 'block');
  assert.match(result.reason, /main\.html:3: usa @for/);
  assert.match(result.reason, /app\.ts:2: usa @if/);
  assert.match(result.reason, /app\.ts:3: .* en lugar de any/);
  assert.doesNotMatch(result.reason, /backend\.api|legacy\.ts/);
  assert.equal((result.reason.match(/ en lugar de any/g) ?? []).length, 1);
});

test('checks generated client use and explicit service methods', t => {
  const fx = fixture(t);
  fx.call('snapshot', 'UserPromptSubmit');
  fx.write('src/app/pages/public-landing/public-landing.ts', "import * as generated from 'api/backend.api';\nexport const api = inject(generated.Api);");
  const path = 'src/services/api-public/public-data.ts';
  fx.write(path, "import { Api as Backend } from 'api/backend.api';\nexport class PublicData { api = inject(Backend); readonly list = this.api.catalog.findAll; }");
  fx.write('src/app/app.config.ts', "import { Api } from 'api/backend.api';\nexport const mainProvider = { provide: Api };");
  fx.write('src/app/components/sidebar/sidebar.ts', "import { Api } from 'api/backend.api';\nexport const api = inject(Api);");
  const wrongFile = fx.call('services', 'Stop');
  assert.match(wrongFile.reason, /public-landing\.ts:2:/);
  assert.match(wrongFile.reason, /sidebar\.ts:1:/);
  assert.doesNotMatch(wrongFile.reason, /app\.config\.ts/);
  assert.match(wrongFile.reason, /public-data\.ts:1: usa el sufijo/);
  rmSync(join(fx.cwd, 'src/app/components/sidebar/sidebar.ts'));
  fx.write('src/app/pages/public-landing/public-landing.ts', "import type { ApiResponse } from 'api/backend.api';\nexport type Item = ApiResponse<'catalog', 'findAll'>;");
  fx.write('src/services/api-public/public-data.service.ts', readFileSync(join(fx.cwd, path), 'utf8'));
  rmSync(join(fx.cwd, path));
  assert.match(fx.call('services', 'Stop').reason, /public-data\.service\.ts:2: declara un método explícito/);
  fx.write('src/services/api-public/public-data.service.ts', "import { Api } from 'api/backend.api';\nexport class PublicData { api = inject(Api); list() { return this.api.catalog.findAll(); } }");
  assert.deepEqual(fx.call('services', 'Stop'), {});
});

test('the marketplace hook commands reference the corresponding executable modes', () => {
  const config = JSON.parse(readFileSync(new URL('../hooks/hooks.json', import.meta.url), 'utf8'));
  assert.deepEqual(Object.keys(config.hooks), ['UserPromptSubmit', 'Stop']);
  for (const [event, commands] of [['UserPromptSubmit', ['snapshot']], ['Stop', ['architecture', 'templates', 'services']]]) {
    const registrations = config.hooks[event].flatMap(group => group.hooks);
    assert.deepEqual(registrations.map(entry => entry.command), commands.map(command => 'node "' + '$' + '{PLUGIN_ROOT}/hooks/angular-hook.mjs" ' + command));
  }
});
