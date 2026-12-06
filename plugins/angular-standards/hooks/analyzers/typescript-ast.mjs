/** AST TypeScript/Angular: contratos separados de componentes y servicios. */
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { readFileSync } from 'node:fs';
import { validateServices, validateTemplates } from './angular-code.mjs';

const [root, mode, ...files] = process.argv.slice(2);
const require = createRequire(join(root, 'package.json'));
const ts = require('typescript');
const problems = [];
const report = (file, line, rule) => problems.push({ file, line, rule });

function visit(node, check) {
  check(node);
  ts.forEachChild(node, child => visit(child, check));
}
function isExported(node) {
  return node?.modifiers?.some(m => m.kind === ts.SyntaxKind.ExportKeyword);
}
function hasDecorator(node, wanted) {
  return (ts.getDecorators(node) || []).some(dec => {
    const call = dec.expression;
    return ts.isCallExpression(call) && call.expression.getText().split('.').at(-1) === wanted;
  });
}
function topDeclarations(source, file, kind) {
  const statements = source.statements;
  const classes = statements.filter(ts.isClassDeclaration);
  const contracts = node => ts.isTypeAliasDeclaration(node) || ts.isInterfaceDeclaration(node) || ts.isEnumDeclaration(node);
  if (kind === 'interface' || kind === 'enum') {
    const expected = kind === 'interface'
      ? node => ts.isTypeAliasDeclaration(node) || ts.isInterfaceDeclaration(node)
      : ts.isEnumDeclaration;
    if (!statements.some(expected)) report(file, 1, 'Debe declarar al menos un ' + (kind === 'interface' ? 'type o interface' : 'enum') + '.');
    for (const stmt of statements) {
      if (ts.isImportDeclaration(stmt) || expected(stmt) || ts.isEmptyStatement(stmt)) continue;
      report(file, source.getLineAndCharacterOfPosition(stmt.getStart(source)).line + 1,
        kind === 'interface' ? 'En *.interface.ts solo imports, type e interface, sin clases, enums ni reexports.' :
                               'En *.enum.ts solo imports y declaraciones enum.');
    }
    return;
  }
  if (kind === 'function') {
    if (!statements.some(ts.isFunctionDeclaration)) report(file, 1, '*.function.ts requiere una función.');
    for (const stmt of statements) {
      if (ts.isImportDeclaration(stmt) || ts.isFunctionDeclaration(stmt) || ts.isEmptyStatement(stmt)) continue;
      report(file, source.getLineAndCharacterOfPosition(stmt.getStart(source)).line + 1,
        '*.function.ts solo imports y funciones, no clases, const, types ni interfaces.');
    }
    return;
  }
  if (kind === 'guard') {
    visit(source, node => {
      if (contracts(node)) report(file, source.getLineAndCharacterOfPosition(node.getStart(source)).line + 1,
        'Mueve type/interface/enum a interfaces/ o enums/; no dentro de *.guard.ts.');
    });
    return;
  }
  if (kind !== 'component' && kind !== 'service') return;
  const decoratorName = kind === 'component' ? 'Component' : 'Injectable';
  const valid = classes.filter(c => hasDecorator(c, decoratorName));
  if (classes.length !== 1 || valid.length !== 1 || !isExported(valid[0])) {
    report(file, 1, 'El ' + kind + ' requiere una única clase exportada con @' + decoratorName + '.');
  }
  for (const stmt of statements) {
    if (ts.isImportDeclaration(stmt) || ts.isEmptyStatement(stmt) || ts.isClassDeclaration(stmt)) continue;
    report(file, source.getLineAndCharacterOfPosition(stmt.getStart(source)).line + 1,
      'Solo imports, decorador y clase: mueve types, interfaces, enums, const y funciones a sus carpetas.');
  }
  for (const cls of classes) {
    visit(cls, node => {
      if (contracts(node)) report(file, source.getLineAndCharacterOfPosition(node.getStart(source)).line + 1,
        'Extrae type/interface/enum del componente o Service a interfaces/ o enums/.');
    });
  }
}
try {
  if (mode === 'templates' || mode === 'services') {
    const messages = mode === 'templates'
      ? await validateTemplates(root, files)
      : validateServices(root, files);
    for (const message of messages) {
      const match = /^(.*):(\d+): (.*)$/.exec(message);
      report(match?.[1] ?? '', Number(match?.[2] ?? 1), match?.[3] ?? message);
    }
  } else if (mode === 'declarations') {
    for (const file of files) {
      if (!file.endsWith('.ts') || file === 'src/api/backend.api.ts') continue;
      const source = ts.createSourceFile(file, readFileSync(join(root, file), 'utf8'), ts.ScriptTarget.Latest, true);
      const classes = source.statements.filter(ts.isClassDeclaration);
      let kind = '';
      if (file.endsWith('.interface.ts')) kind = 'interface';
      else if (file.endsWith('.enum.ts')) kind = 'enum';
      else if (file.endsWith('.function.ts')) kind = 'function';
      else if (file.endsWith('.guard.ts')) kind = 'guard';
      else if (file.endsWith('.service.ts')) kind = 'service';
      else if (classes.some(c => hasDecorator(c, 'Component'))) kind = 'component';
      if (kind) topDeclarations(source, file, kind);
    }
  } else throw new Error('Unknown AST mode ' + mode);
  process.stdout.write(JSON.stringify(problems));
} catch (error) {
  process.stderr.write(String(error?.stack ?? error));
  process.exitCode = 1;
}
