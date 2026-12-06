import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { validateArchitecture } from './architecture.mjs';
import { validateServices, validateTemplates } from './code.mjs';
import { findProject, isAngularProject, loadSnapshot, saveSnapshot, snapshot } from './project.mjs';

const [check, flag, directory] = process.argv.slice(2);
const manual = flag === '--check';
const docs = {
  architecture: 'estructura',
  templates: 'src/components',
  services: 'src/services',
};

async function validate(root, before, after) {
  const changed = [...new Set([...Object.keys(before), ...Object.keys(after)])]
    .filter(path => before[path] !== after[path])
    .sort();
  if (check === 'architecture') return validateArchitecture(root, changed, after);
  const paths = changed.filter(path => Object.hasOwn(after, path));
  if (!paths.length) return [];
  return check === 'templates' ? validateTemplates(root, paths) : validateServices(root, paths);
}

async function run() {
  if (manual && directory && Object.hasOwn(docs, check)) {
    const root = resolve(directory);
    if (!isAngularProject(root)) {
      console.error('Erixcel Angular: no se reconoce un proyecto Angular en esa carpeta.');
      return 2;
    }
    const issues = await validate(root, {}, snapshot(root));
    console.log(issues.length ? issues.join('\n') : 'Erixcel Angular ' + check + ': OK');
    return issues.length ? 1 : 0;
  }
  const payload = JSON.parse(readFileSync(0, 'utf8'));
  const root = findProject(payload.cwd);
  if (!root) {
    console.log('{}');
    return 0;
  }

  if (check === 'snapshot' && payload.hook_event_name === 'UserPromptSubmit') {
    saveSnapshot(payload, root);
  } else if (Object.hasOwn(docs, check) && payload.hook_event_name === 'Stop') {
    const before = loadSnapshot(payload, root);
    if (before) {
      const issues = await validate(root, before, snapshot(root));
      if (issues.length) {
        const more = issues.length > 20 ? '\nIncumplimientos adicionales: ' + (issues.length - 20) + '.' : '';
        const reason = ['Erixcel Angular', ...issues.slice(0, 20), 'https://docs.erixcel.com/desarrollo/angular/' + docs[check]].join('\n') + more;
        console.log(JSON.stringify(payload.stop_hook_active ? { systemMessage: reason } : { decision: 'block', reason }));
        return 0;
      }
    }
  }
  console.log('{}');
  return 0;
}

try {
  process.exitCode = await run();
} catch (error) {
  const detail = error.code === 'MODULE_NOT_FOUND'
    ? 'Instala las dependencias del frontend para usar su TypeScript y compilador de Angular.'
    : 'No se pudo completar la validación (' + error.name + ').';
  if (manual) {
    console.error('Erixcel Angular: ' + detail);
    process.exitCode = 2;
  } else {
    console.log(JSON.stringify({ systemMessage: 'Erixcel Angular: ' + detail }));
  }
}
