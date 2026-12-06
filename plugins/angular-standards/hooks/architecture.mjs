import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

export function validateArchitecture(root, changed, files) {
  const issues = [];
  const pages = new Set();
  const currentPaths = Object.keys(files);
  const appView = path => path.startsWith('src/app/pages/') || path.startsWith('src/app/components/');
  const checkMain = changed.some(path => appView(path) || path === 'src/app/app.ts' || path === 'src/app/main.html');

  for (const path of changed) {
    const parts = path.split('/');
    if (path.startsWith('src/app/pages/')) {
      for (let index = 2; index < parts.length - 2; index += 1) {
        if (parts[index] === 'pages') pages.add(parts.slice(0, index + 2).join('/'));
      }
    }
    if (!Object.hasOwn(files, path)) continue;

    if (path.startsWith('src/modules/') || path.startsWith('src/pages/')) {
      issues.push(path + ': usa src/app/pages/ para las pantallas y src/app/components/ para los componentes compartidos.');
    }
    if (path.endsWith('.routes.ts') && path !== 'src/app/app.routes.ts') {
      issues.push(path + ': registra las rutas en src/app/app.routes.ts.');
    }
    if (path.startsWith('src/app/pages/')) {
      const contentIndex = parts.findIndex((part, index) =>
        part === 'content' && index >= 4 && index < parts.length - 1 && parts[index - 1] !== 'pages',
      );
      if (contentIndex !== -1) {
        issues.push(path + ': usa pages/ para subpáginas con ruta y layout/ para secciones de la misma vista.');
      }
    }
  }

  if (checkMain && currentPaths.some(appView)) {
    for (const path of ['src/app/app.ts', 'src/app/main.html', 'src/app/app.routes.ts']) {
      if (!existsSync(join(root, path))) issues.push(path + ': falta en la estructura Angular.');
    }
  }

  for (const base of pages) {
    if (!currentPaths.some(path => path.startsWith(base + '/'))) continue;
    const name = base.split('/').at(-1);
    const topLevel = base === 'src/app/pages/' + name;
    if (topLevel && !/^(admin|public)-[a-z0-9][a-z0-9-]*$/.test(name)) {
      issues.push(base + ': usa el prefijo admin- o public- según el alcance de esta funcionalidad.');
    }
    const template = base + '/' + name + '.html';
    const component = base + '/' + name + '.ts';
    if (!existsSync(join(root, component))) issues.push(component + ': falta el componente de la página.');
    if (!existsSync(join(root, template))) {
      issues.push(template + ': falta la plantilla de la página.');
    } else if (topLevel && name.startsWith('admin-')) {
      const markup = readFileSync(join(root, template), 'utf8').replace(/<!--[\s\S]*?-->/g, '');
      if (!/<router-outlet(?:\s|\/?>)/i.test(markup)) {
        issues.push(template + ': incluye un router-outlet para las pantallas hijas.');
      }
    }
  }
  return issues;
}
