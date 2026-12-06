import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

export function validateArchitecture(root, changed, files) {
  const issues = [];
  const areas = new Set();
  const checkMain = changed.some(path => path.startsWith('src/pages/'));

  for (const path of changed) {
    const area = path.match(/^src\/pages\/pages\/([^/]+)\//)?.[1];
    if (area) areas.add(area);
    if (!Object.hasOwn(files, path)) continue;

    if (path.startsWith('src/modules/')) {
      issues.push(path + ': ubica las páginas en src/pages/.');
    } else if (/^src\/pages\/root\/(?:pages|workspace)\//.test(path)) {
      issues.push(path + ': ubica la pantalla directamente por funcionalidad en src/pages/root/.');
    }
    if (path.endsWith('.routes.ts') && path !== 'src/app/app.routes.ts') {
      issues.push(path + ': registra las rutas en src/app/app.routes.ts.');
    }
  }

  if (checkMain && Object.keys(files).some(path => path.startsWith('src/pages/'))) {
    for (const path of ['src/pages/main.ts', 'src/pages/main.html', 'src/app/app.routes.ts']) {
      if (!existsSync(join(root, path))) issues.push(path + ': falta en la estructura Angular.');
    }
  }

  for (const area of areas) {
    const base = 'src/pages/pages/' + area;
    if (!Object.keys(files).some(path => path.startsWith(base + '/'))) continue;
    const template = base + '/' + area + '.html';
    const shell = base + '/' + area + '.ts';
    if (!existsSync(join(root, shell))) issues.push(shell + ': falta el componente del área.');
    if (!existsSync(join(root, template))) {
      issues.push(template + ': falta la plantilla del área.');
    } else if (!/<router-outlet(?:\s|\/?>)/i.test(readFileSync(join(root, template), 'utf8').replace(/<!--[\s\S]*?-->/g, ''))) {
      issues.push(template + ': incluye un router-outlet para las pantallas hijas.');
    }
  }
  return issues;
}
