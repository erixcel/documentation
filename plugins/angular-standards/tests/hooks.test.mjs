import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync, readdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';

const hooks = fileURLToPath(new URL('../hooks/', import.meta.url));
const deps = process.env.ANGULAR_TEST_NODE_MODULES ?? fileURLToPath(new URL('../node_modules', import.meta.url));
const commands = {
  snapshot: 'detect-changes.py', architecture: 'validate-architecture.py',
  pages: 'validate-pages.py', layouts: 'validate-layouts.py',
  components: 'validate-components.py', services: 'validate-services.py',
  functions: 'validate-functions.py', interfaces: 'validate-interfaces.py',
  enums: 'validate-enums.py', guards: 'validate-guards.py',
  routes: 'validate-routes.py', templates: 'validate-templates.py',
  styles: 'validate-styles.py',
};

function fixture(t, angular = true) {
  const base = mkdtempSync(join(tmpdir(), 'erixcel-angular-fixture-'));
  t.after(() => rmSync(base, { recursive: true, force: true }));
  const cwd = join(base, 'frontend');
  const env = { ...process.env, TMPDIR: base };
  function write(file, contents) {
    const out = join(cwd, file);
    mkdirSync(dirname(out), { recursive: true });
    writeFileSync(out, contents);
  }
  write('package.json', JSON.stringify({
    dependencies: angular ? { '@angular/core': '^20.3.0' } : { react: '^19.0.0' },
  }));
  write('angular.json', '{}');
  write('src/app/app.ts', 'export class App {}');
  write('src/app/app.html', '<router-outlet />');
  write('src/app/app.routes.ts', "import type { Routes } from '@angular/router';\nexport const routes: Routes = [];");
  symlinkSync(deps, join(cwd, 'node_modules'), 'dir');
  function run(check, event, payload = {}) {
    const input = { cwd, hook_event_name: event, session_id: 'test', ...payload };
    const process = spawnSync('python3', [join(hooks, commands[check])],
      { encoding: 'utf8', input: JSON.stringify(input), env });
    assert.equal(process.status, 0, process.stderr + process.stdout);
    return JSON.parse(process.stdout);
  }
  function manual(check) {
    return spawnSync('python3', [join(hooks, commands[check]), '--check', cwd],
      { encoding: 'utf8', env });
  }
  return { cwd, base, write, run, manual };
}

test('the root exposes exactly one Python script per registered Angular Hook', () => {
  const cfg = JSON.parse(readFileSync(join(hooks, 'hooks.json'), 'utf8'));
  const registered = Object.values(cfg.hooks).flatMap(groups => groups.flatMap(group => group.hooks))
    .map(item => item.command.match(/\/hooks\/([\w-]+\.py)/)?.[1]).sort();
  const actual = readdirSync(hooks).filter(file => file.endsWith('.py')).sort();
  assert.equal(registered.length, 13);
  assert.deepEqual(actual, registered);
  assert.deepEqual(readdirSync(hooks).filter(name => name.includes('.mjs')), []);
});

test('detects Angular workspace but not other frameworks, and avoids missing snapshot blocks', t => {
  const fx = fixture(t);
  assert.deepEqual(fx.run('architecture', 'Stop'), {});
  assert.deepEqual(fx.run('snapshot', 'UserPromptSubmit', { cwd: fx.base }), {});
  assert.deepEqual(fx.run('architecture', 'Stop'), {});
  const react = fixture(t, false);
  assert.deepEqual(react.run('snapshot', 'UserPromptSubmit'), {});
  assert.deepEqual(react.run('architecture', 'Stop'), {});
});

test('architecture and Page validators enforce central routes and page pairs separately', t => {
  const fx = fixture(t);
  fx.run('snapshot', 'UserPromptSubmit');
  fx.write('src/app/pages/admin-pyme/pages/support/support.routes.ts', 'export const routes = [];');
  assert.match(fx.run('architecture', 'Stop').reason, /support\.routes\.ts/);
  assert.match(fx.run('pages', 'Stop').reason, /admin-pyme\.ts/);
  fx.write('src/app/pages/admin-pyme/admin-pyme.ts', 'export class Pyme {}');
  fx.write('src/app/pages/admin-pyme/admin-pyme.html', '<!-- <router-outlet /> -->');
  assert.match(fx.run('pages', 'Stop').reason, /router-outlet/);
  fx.write('src/app/pages/admin-pyme/admin-pyme.html', '<router-outlet />');
  fx.write('src/app/pages/admin-pyme/pages/support/support.ts', 'export class Support {}');
  fx.write('src/app/pages/admin-pyme/pages/support/support.html', '<p>Support</p>');
  rmSync(join(fx.cwd, 'src/app/pages/admin-pyme/pages/support/support.routes.ts'));
  assert.deepEqual(fx.run('pages', 'Stop'), {});
});

test('dashboard.ts rejects locally declared types; import type from interfaces/ is valid', t => {
  const fx = fixture(t);
  fx.run('snapshot', 'UserPromptSubmit');
  fx.write('src/app/pages/admin-consultant/admin-consultant.ts', 'export class Consultant {}');
  fx.write('src/app/pages/admin-consultant/admin-consultant.html', '<router-outlet />');
  const dashboard = 'src/app/pages/admin-consultant/pages/dashboard/';
  fx.write(dashboard + 'dashboard.html', '<p>Report</p>');
  fx.write(dashboard + 'dashboard.ts', "import { Component } from '@angular/core';\n" +
    "type TaskSlice = { label: string; value: number };\n" +
    "@Component({ templateUrl: './dashboard.html' })\n" +
    "export class Dashboard { task!: TaskSlice; }");
  const result = fx.run('pages', 'Stop');
  assert.equal(result.decision, 'block');
  assert.match(result.reason, /dashboard\.ts:2:/);
  assert.match(result.reason, /mueve types, interfaces/);
  fx.write(dashboard + 'interfaces/dashboard-charts.interface.ts',
    'export type TaskSlice = { label: string; value: number };');
  fx.write(dashboard + 'dashboard.ts', "import { Component } from '@angular/core';\n" +
    "import type { TaskSlice } from './interfaces/dashboard-charts.interface';\n" +
    "@Component({ templateUrl: './dashboard.html' })\n" +
    "export class Dashboard { task!: TaskSlice; }");
  assert.deepEqual(fx.run('pages', 'Stop'), {});
  assert.deepEqual(fx.run('interfaces', 'Stop'), {});
});

test('suffix validators detect misplaced functions, interfaces, enums and guards', t => {
  const fx = fixture(t);
  fx.run('snapshot', 'UserPromptSubmit');
  fx.write('src/app/functions/format-date.ts', 'export function formatDate() { return ""; }');
  fx.write('src/app/enums/task.ts', "export enum TaskStatus { Done = 'done' }");
  fx.write('src/interfaces/dashboard.ts', 'export interface Dashboard { id: string }');
  fx.write('src/guards/user.ts', "export const userGuard = () => true;");
  assert.match(fx.run('functions', 'Stop').reason, /\.function\.ts/);
  assert.match(fx.run('enums', 'Stop').reason, /\.enum\.ts/);
  assert.match(fx.run('interfaces', 'Stop').reason, /\.interface\.ts/);
  assert.match(fx.run('guards', 'Stop').reason, /\.guard\.ts/);
});

test('type-only imports from another page are flagged as private scope violations', t => {
  const fx = fixture(t);
  fx.run('snapshot', 'UserPromptSubmit');
  fx.write('src/app/pages/admin-pyme/pages/users/interfaces/user.interface.ts',
    'export interface User { id: string }');
  fx.write('src/app/pages/admin-pyme/pages/bettors/bettors.ts',
    "import type { User } from '../users/interfaces/user.interface';\nexport class Bettors { user!: User; }");
  assert.match(fx.run('interfaces', 'Stop').reason, /\[scope\]/);
  assert.match(fx.run('interfaces', 'Stop').reason, /ancestro común/);
});

test('layouts cannot contain pages, even at depth', t => {
  const fx = fixture(t);
  fx.run('snapshot', 'UserPromptSubmit');
  const name = 'src/app/pages/public-landing/layout/summary';
  fx.write(name + '/summary.ts', "import { Component } from '@angular/core';\n@Component({template:''}) export class Summary {}");
  fx.write(name + '/summary.html', '<p>Summary</p>');
  fx.write(name + '/pages/detail/detail.ts', 'export class Detail {}');
  assert.match(fx.run('layouts', 'Stop').reason, /\[layout-pages\]/);
  rmSync(join(fx.cwd, name, 'pages'), { recursive: true });
  assert.deepEqual(fx.run('layouts', 'Stop'), {});
});

test('services preserve existing API alias checks and enforce separate type declarations', t => {
  const fx = fixture(t);
  fx.run('snapshot', 'UserPromptSubmit');
  const file = 'src/services/api-public/public-data.service.ts';
  fx.write(file, "import { Injectable } from '@angular/core';\n" +
    "type TokenResponse = { value: string };\n" +
    "@Injectable({providedIn:'root'})\nexport class PublicDataService { id!: string; }");
  assert.match(fx.run('services', 'Stop').reason, /Solo imports, decorador y clase/);
  fx.write('src/services/api-public/interfaces/token.interface.ts', 'export type TokenResponse = { value: string };');
  fx.write(file, "import { Injectable } from '@angular/core';\n" +
    "import type { TokenResponse } from './interfaces/token.interface';\n" +
    "@Injectable({providedIn:'root'}) export class PublicDataService { item!: TokenResponse; }");
  assert.deepEqual(fx.run('services', 'Stop'), {});
});

test('distinguishes a page named services from a services resource folder', t => {
  const fx = fixture(t);
  fx.run('snapshot', 'UserPromptSubmit');
  const servicesPage = 'src/app/pages/admin-pyme/pages/services';
  const detail = servicesPage + '/pages/service-detail';
  fx.write(servicesPage + '/services.ts',
    "import { Component } from '@angular/core';\n@Component({template:''}) export class Services {}");
  fx.write(detail + '/service-detail.ts',
    "import { Component } from '@angular/core';\n@Component({template:''}) export class ServiceDetail {}");
  assert.deepEqual(fx.run('services', 'Stop'), {});

  const privateService = detail + '/services/availability';
  const injectable = "import { Injectable } from '@angular/core';\n@Injectable() export class AvailabilityService {}";
  fx.write(privateService + '.ts', injectable);
  assert.match(fx.run('services', 'Stop').reason, /services\/availability\.ts: \[suffix\]/);
  rmSync(join(fx.cwd, privateService + '.ts'));
  fx.write(privateService + '.service.ts', injectable);
  assert.deepEqual(fx.run('services', 'Stop'), {});
});

test('template compiler detects legacy ngIf and TypeScript any', t => {
  const fx = fixture(t);
  fx.run('snapshot', 'UserPromptSubmit');
  fx.write('src/app/app.html', '<div *ngIf="ok">Hi</div>');
  fx.write('src/app/app.ts', "export class App { value!: any; }");
  const failure = fx.run('templates', 'Stop');
  assert.match(failure.reason, /usa @if/);
  assert.match(failure.reason, /en lugar de any/);
});

test('manual checks operate without snapshots and return 0 or 1', t => {
  const fx = fixture(t);
  assert.equal(fx.manual('architecture').status, 0);
  fx.write('src/pages/wrong/wrong.ts', 'export class Wrong {}');
  assert.equal(fx.manual('architecture').status, 1);
});
