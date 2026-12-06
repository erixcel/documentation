# Erixcel Angular

Plugin de Codex para la [arquitectura Angular de Erixcel](https://docs.erixcel.com/desarrollo/angular/estructura): **12 Skills y 13 Hooks** (1 evento UserPromptSubmit y 12 validadores Stop).

## Arquitectura modular de Hooks

~~~text
hooks/
├── hooks.json
├── detect-changes.py
├── validate-architecture.py
├── validate-pages.py
├── validate-layouts.py
├── validate-components.py
├── validate-services.py
├── validate-functions.py
├── validate-interfaces.py
├── validate-enums.py
├── validate-guards.py
├── validate-routes.py
├── validate-templates.py
├── validate-styles.py
├── common/
│   ├── discovery.py
│   ├── snapshot.py
│   ├── runner.py
│   └── reporter.py
├── validators/            # Una función principal y helpers # Regla N
└── analyzers/
    ├── ast.py             # Puente a TypeScript/Angular AST
    ├── imports.py         # Ámbitos de imports resolubles
    ├── angular-code.mjs   # Reglas Angular existentes conservadas
    └── typescript-ast.mjs
~~~

**En la raíz solo hay 13 scripts Python y hooks.json**. Cada comando registrado tiene un script propio y los validadores viven bajo validators/, con la misma distribución aplicada a React y NestJS.

## Reglas principales

- Páginas y layouts: componente `nombre.ts` y plantilla `nombre.html`, sin páginas dentro de layout/.
- Componentes y Services: una clase @Component o @Injectable exportada; **nunca declarar type/interface/enum ni constantes de nivel de módulo**. Extrae contratos a interfaces/*.interface.ts, enums a *.enum.ts y funciones a *.function.ts. Permite import type, genéricos, signals, variables locales y propiedades.
- Guards (*.guard.ts): permite CanActivateFn o clase. Rutas centralizadas en src/app/app.routes.ts y helpers *.route.ts.
- Recursos privados: ancestro común más cercano, imports resolubles sin acceder a privados ajenos; sin duplicaciones ni index.ts para reexportar privados.
- El análisis AST reutiliza @angular/compiler y TypeScript desde las dependencias del frontend; la API generada `src/api/backend.api.ts` se excluye de las reglas para código propio.

## Validación manual

Instala Node.js, Python 3, TypeScript y @angular/compiler del frontend. Ejemplo:

~~~bash
python3 plugins/angular-standards/hooks/validate-pages.py --check /ruta/frontend
python3 plugins/angular-standards/hooks/validate-components.py --check /ruta/frontend
python3 plugins/angular-standards/hooks/validate-services.py --check /ruta/frontend
python3 plugins/angular-standards/hooks/validate-interfaces.py --check /ruta/frontend
~~~

`--check` revisa también errores anteriores al turno: retorno 0 si pasa, 1 si encuentra hallazgos, 2 si no reconoce Angular. En eventos Codex, Detect Changes guarda hashes y los validadores Stop solo leen archivos cambiados. Ante `stop_hook_active`, muestran el aviso sin bloquear de nuevo.

Los Hooks no modifican archivos ni despliegan el proyecto. Complétalos con el build Angular y la suite de pruebas.
