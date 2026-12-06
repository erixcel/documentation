import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const generated = 'src/api/backend.api.ts';
const apiArea = /^src\/services\/api-(?:public|pyme|consultant|backoffice)\//;

function visit(ts, node, inspect) {
  inspect(node);
  ts.forEachChild(node, child => visit(ts, child, inspect));
}

export async function validateTemplates(root, paths) {
  const issues = [];
  const require = createRequire(join(root, 'package.json'));
  const ts = require('typescript');
  const compiler = await import(pathToFileURL(require.resolve('@angular/compiler')).href);

  function inspectTemplate(template, path, firstLine) {
    class Visitor extends compiler.TmplAstRecursiveVisitor {
      visitTemplate(node) {
        for (const attr of node.templateAttrs) {
          if (attr.name === 'ngIf' || attr.name === 'ngFor') {
            const block = attr.name === 'ngIf' ? '@if' : '@for';
            issues.push(path + ':' + (firstLine + attr.sourceSpan.start.line) + ': usa ' + block + '.');
          }
        }
        super.visitTemplate(node);
      }
    }
    const visitor = new Visitor();
    for (const node of compiler.parseTemplate(template, path).nodes) node.visit(visitor);
  }

  for (const path of paths) {
    if (path === generated) continue;
    const text = readFileSync(join(root, path), 'utf8');
    if (path.endsWith('.html')) {
      inspectTemplate(text, path, 1);
      continue;
    }
    const source = ts.createSourceFile(path, text, ts.ScriptTarget.Latest, true);
    const line = node => source.getLineAndCharacterOfPosition(node.getStart(source)).line + 1;
    const components = new Set();
    for (const statement of source.statements) {
      if (!ts.isImportDeclaration(statement) || statement.moduleSpecifier.text !== '@angular/core') continue;
      const bindings = statement.importClause?.namedBindings;
      if (!bindings) continue;
      if (ts.isNamespaceImport(bindings)) {
        components.add(bindings.name.text + '.Component');
      } else {
        for (const binding of bindings.elements) {
          if ((binding.propertyName ?? binding.name).text === 'Component') components.add(binding.name.text);
        }
      }
    }
    visit(ts, source, node => {
      if (node.kind === ts.SyntaxKind.AnyKeyword) {
        issues.push(path + ':' + line(node) + ': usa un tipo concreto o unknown en lugar de any.');
      }
      if (ts.isDecorator(node) && ts.isCallExpression(node.expression)
          && components.has(node.expression.expression.getText(source))) {
        const [metadata] = node.expression.arguments;
        if (!metadata || !ts.isObjectLiteralExpression(metadata)) return;
        const template = metadata.properties.find(prop =>
          ts.isPropertyAssignment(prop) && prop.name.getText(source).replace(/^['"]|['"]$/g, '') === 'template'
        )?.initializer;
        if (template && (ts.isStringLiteral(template) || ts.isNoSubstitutionTemplateLiteral(template))) {
          inspectTemplate(template.text, path, line(template));
        }
      }
    });
  }
  return issues;
}

function access(ts, node) {
  return ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node);
}

function isEndpointAlias(ts, node, clients) {
  let value = node.initializer;
  if (!value || !access(ts, value)) return false;
  let depth = 0;
  while (access(ts, value.expression)) {
    depth += 1;
    value = value.expression;
  }
  if (depth === 0 || value.expression.kind !== ts.SyntaxKind.ThisKeyword) return false;
  const field = ts.isPropertyAccessExpression(value) ? value.name : value.argumentExpression;
  return (ts.isIdentifier(field) || ts.isStringLiteral(field)) && clients.has(field.text);
}

export function validateServices(root, paths) {
  const issues = [];
  const require = createRequire(join(root, 'package.json'));
  const ts = require('typescript');

  for (const path of paths) {
    if (!path.endsWith('.ts') || path === generated || /\.(?:spec|test|d)\.ts$/.test(path)) continue;
    // Contratos y utilidades dentro de un área API no son Services.
    if (/\/(?:interfaces|functions|enums|components|guards|layout|hooks|stores)\//.test(path)) continue;
    const source = ts.createSourceFile(path, readFileSync(join(root, path), 'utf8'), ts.ScriptTarget.Latest, true);
    const report = (node, message) => {
      const line = source.getLineAndCharacterOfPosition(node.getStart(source)).line + 1;
      issues.push(path + ':' + line + ': ' + message);
    };
    const tokens = new Set();
    const apiNamespaces = new Set();
    const allowsClient = apiArea.test(path) || /^src\/app\/[^/]+\.(?:config|provider)(?:\.[^/]+)?\.ts$/.test(path);

    for (const statement of source.statements) {
      if (!ts.isImportDeclaration(statement) || !ts.isStringLiteral(statement.moduleSpecifier)) continue;
      const clause = statement.importClause;
      if (!clause || clause.isTypeOnly || !clause.namedBindings) continue;
      const apiModule = /(?:^|\/)backend\.api(?:\.ts)?$/.test(statement.moduleSpecifier.text);
      const provider = /\.provider(?:\.ts)?$/.test(statement.moduleSpecifier.text);
      if (ts.isNamespaceImport(clause.namedBindings)) {
        if (apiModule) {
          const name = clause.namedBindings.name.text + '.Api';
          tokens.add(name);
          apiNamespaces.add(name);
        }
        continue;
      }
      for (const binding of clause.namedBindings.elements) {
        if (binding.isTypeOnly) continue;
        const imported = (binding.propertyName ?? binding.name).text;
        if ((apiModule && imported === 'Api') || (provider && imported === 'BACKOFFICE_API')) {
          tokens.add(binding.name.text);
          if (!allowsClient) {
            report(binding, 'accede al cliente generado mediante un servicio de src/services/api-*/.');
          }
        }
      }
    }

    if (!allowsClient && apiNamespaces.size) {
      visit(ts, source, node => {
        if (ts.isPropertyAccessExpression(node) && apiNamespaces.has(node.getText(source))) {
          report(node, 'accede al cliente generado mediante un servicio de src/services/api-*/.');
        }
      });
    }
    if (!apiArea.test(path)) continue;
    if (!path.endsWith('.service.ts') && !path.endsWith('.provider.ts')) {
      report(source, 'usa el sufijo .service.ts o .provider.ts en los servicios de API.');
    }
    if (!tokens.size || !path.endsWith('.service.ts')) continue;

    for (const statement of source.statements) {
      if (!ts.isClassDeclaration(statement)) continue;
      const clients = new Set();
      for (const member of statement.members) {
        if (ts.isPropertyDeclaration(member) && member.initializer && ts.isCallExpression(member.initializer)) {
          const [token] = member.initializer.arguments;
          if (token && tokens.has(token.getText(source))) clients.add(member.name.getText(source));
        }
        if (ts.isConstructorDeclaration(member)) {
          for (const param of member.parameters) {
            if (param.type && ts.isTypeReferenceNode(param.type) && tokens.has(param.type.typeName.getText(source))) {
              clients.add(param.name.getText(source));
            }
          }
        }
      }
      for (const member of statement.members) {
        if (ts.isPropertyDeclaration(member) && isEndpointAlias(ts, member, clients)) {
          report(member, 'declara un método explícito para este endpoint.');
        }
      }
    }
  }
  return issues;
}
