import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, renameSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, dirname, join, relative, resolve, sep } from 'node:path';

const ignored = new Set(['node_modules', 'dist', 'coverage']);

function directories(path) {
  return readdirSync(path, { withFileTypes: true })
    .filter(entry => entry.isDirectory() && !entry.name.startsWith('.') && !ignored.has(entry.name))
    .map(entry => join(path, entry.name));
}

export function isAngularProject(root) {
  try {
    const pkg = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'));
    return Boolean(pkg.dependencies?.['@angular/core'] || pkg.devDependencies?.['@angular/core'])
      && existsSync(join(root, 'angular.json'))
      && statSync(join(root, 'src')).isDirectory();
  } catch {
    return false;
  }
}

export function findProject(cwd) {
  if (typeof cwd !== 'string' || !cwd || !existsSync(cwd)) return undefined;
  const here = resolve(cwd);
  for (let candidate = here; candidate !== dirname(candidate); candidate = dirname(candidate)) {
    if (isAngularProject(candidate)) return candidate;
  }
  const children = directories(here);
  const candidates = [...children, ...children.flatMap(directories)].filter(isAngularProject);
  return candidates.length === 1 ? candidates[0] : undefined;
}

function hash(data) {
  return createHash('sha256').update(data).digest('hex');
}

export function snapshot(root) {
  const files = {};
  const visit = path => {
    for (const entry of readdirSync(path, { withFileTypes: true })) {
      const child = join(path, entry.name);
      if (entry.name.startsWith('.') || ignored.has(entry.name)) continue;
      if (entry.isDirectory()) visit(child);
      if (entry.isFile() && /\.(?:ts|html)$/.test(entry.name)) {
        const name = relative(root, child).split(sep).join('/');
        files[name] = hash(readFileSync(child));
      }
    }
  };
  visit(join(root, 'src'));
  return files;
}

function statePath(payload, root) {
  const session = String(payload.session_id ?? payload.conversation_id ?? 'local');
  const id = hash(JSON.stringify([root, session]));
  return join(tmpdir(), 'erixcel-angular', id + '.json');
}

export function saveSnapshot(payload, root) {
  const state = statePath(payload, root);
  mkdirSync(dirname(state), { mode: 0o700, recursive: true });
  const staging = mkdtempSync(join(dirname(state), 'snapshot-'));
  try {
    const temp = join(staging, basename(state));
    writeFileSync(temp, JSON.stringify(snapshot(root)), { mode: 0o600 });
    renameSync(temp, state);
  } finally {
    rmSync(staging, { force: true, recursive: true });
  }
}

export function loadSnapshot(payload, root) {
  try {
    return JSON.parse(readFileSync(statePath(payload, root), 'utf8'));
  } catch (error) {
    if (error.code === 'ENOENT') return undefined;
    throw error;
  }
}
