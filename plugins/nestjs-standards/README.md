# Erixcel NestJS

Plugin de Codex Desktop que agrupa **10 Skills** y **13 Hooks de validación** en una sola instalación.

## Contenido

```text
plugins/nestjs-standards/
├── .codex-plugin/plugin.json
├── skills/                       # 10 Skills
├── hooks/
│   ├── hooks.json
│   ├── detect-changes.py          # UserPromptSubmit
│   ├── validate-query.py         # Stop
│   ├── validate-core.py
│   ├── validate-controller.py
│   ├── validate-service.py
│   ├── validate-module.py
│   ├── validate-dto.py
│   ├── validate-function.py
│   ├── validate-type.py
│   ├── validate-table.py
│   ├── validate-seed.py
│   ├── validate-script.py
│   ├── validate-tsconfig.py
│   ├── common/                     # infraestructura compartida
│   ├── validators/                 # reglas individuales
│   └── analyzers/                  # analizadores de codigo
└── tests/
    ├── test_hooks.py
    └── test_extended_hooks.py
```

**Dentro de un módulo no se permite `services/`:** solo `<nombre>.service.ts` en la raíz del módulo, con Controller y Module hermanos opcionales, y bloques puros dentro de `functions/*.function.ts`. Los Services que necesitan DI y responsabilidad independiente se estructuran como submódulos reales; el Module Validator inspecciona incluso carpetas `services/` vacías. El Hook no mueve clases ni garantiza atomicidad semántica.\n\nLa Skill `nestjs-types` documenta los contratos internos de `types/`, separándolos de los DTO HTTP. Las carpetas `types/` y `functions/` son opcionales cuando no hay contratos ni bloques complejos.

Las Skills consultan las páginas de [documentación de Erixcel](https://docs.erixcel.com/desarrollo/nestjs/creacion-proyecto) como fuente de verdad.

La Skill específica **`nestjs-queries`** complementa `nestjs-db`, consulta la guía `queries-guia.mdx` y reutiliza el **Query Validator** existente; no incorpora un Hook adicional.

## Hooks

### Antes de comenzar (1)
- **Detect Changes** (`UserPromptSubmit`): registra archivos vigilados de NestJS al iniciar cada turno.

### Al terminar (12)
- **Query Validator** (`*.query.ts`, `*-transct.db.ts`): una sola clase por archivo; separación de CRUD, JOIN de lectura y transacciones autónomas con tabla principal, tx y sin otras Queries.
- **Core Validator** (`*.core.ts`): función única `setupNombre(app)` e integración en `main.ts`.
- **Controller Validator** (`*.controller.ts`): clases Controller, decoradores Swagger/TraceNode, delegación directa al Service y un DTO `<metodo-en-kebab-case>.dto.ts` por cada método (excepto `constructor`). Solo esos DTO deben existir en el directorio `dto/`; revisa también cambios en los propios DTO.
- **Service Validator** (`*.service.ts`): impide Services auxiliares fuera del nivel del Module; una sola clase `@Injectable()`; en módulos con Controller hermano, coincide con sus endpoints por nombre y no admite helpers extra. Cada endpoint que devuelve datos declara primero `let response: Tipo = valorInicial`, organiza las etapas con `// 1. ...`, `// 2. ...`, actualiza la variable y finaliza con `return response` único. `void`/`Promise<void>` y Services sin Controller están exceptuados. Delega lógica de negocio a Functions estáticas y Queries.
- **Module Validator** (`*.module.ts`): clase Module, metadatos y prohibición de carpetas `services/` o Services auxiliares anidados (incluye carpeta vacía); dentro de `src/modules/**` solo el `<nombre>.module.ts` es obligatorio. `<nombre>.controller.ts` y `<nombre>.service.ts` son **opcionales**, pero deben compartir su base y no deben existir otros archivos hermanos. Admite subcarpetas de responsabilidad; todo submódulo debe agruparse recursivamente en `modules/<nombre>/<nombre>.module.ts` dentro del padre, nunca como una carpeta suelta junto a su `.module.ts`. Utiliza `functions/*.function.ts` para operaciones puras y atómicas con métodos `static` y `@TraceNode`; si realmente hay DI o estado propio, crea un submódulo con su propio Service base. El Hook revisa altas, ediciones y bajas de archivos hermanos. **La única excepción es `src/app.module.ts`**. `src/security/security.module.ts` y los demás módulos dentro de `src` también cumplen la regla; mueve Guards, configuración y servicios adicionales a subcarpetas o submódulos preservando imports y DI.
- **DTO Validator** (`*.dto.ts`): clases Dto, trazabilidad y ausencia de lógica de BD.
- **Type Validator** (`types/*.ts`): exige sufijo `.type.ts`, declara solo `type`/`interface` sin código ejecutable; separa contratos internos de DTO HTTP.
- **Function Validator** (`*.function.ts`): una sola clase exportada y exclusivamente imports a nivel superior, sin tipos/interfaces/constantes o funciones sueltas. Cada método, también privado, debe ser `static` y llevar `@TraceNode({ name, type: 'method' })` desde `@erixcel/traceflow`.
- **Table Validator** (`*.table.ts`): una tabla exportada `pgTable`, `pgEnum` permitidos, tres campos de auditoría con `timestamp(...)` directo; prohíbe helpers `const`, `type` e `interface` dentro de las tablas.
- **Seed Validator** (`src/seeds/**`): carpeta plana con solo `*.seed.ts`, sin subcarpetas, JSON ni archivos auxiliares. Cada seed permite imports y una única función exportada `seedNombre(...)` para una tabla, sin `type`/`interface` ni declaraciones independientes. Los datos y constantes van dentro de la función; no se necesita TraceFlow. Detect Changes también registra creaciones, cambios y eliminaciones de cualquier archivo o carpeta de `src/seeds/`, incluso carpetas vacías.
- **Script Validator** (`scripts/*.ts`): nombres y prevención básica de secretos/rutas absolutas.
- **TSConfig Validator** (`tsconfig.json`): JSONC válido y coherencia básica de `compilerOptions`.

Cada Hook se activa o desactiva de forma independiente en **Codex Desktop → Settings → Hooks**. Los comandos `Stop` leen el mismo snapshot; un incumplimiento devuelve `decision: "block"` e instrucciones para que Codex intente corregirlo automáticamente.

Estas comprobaciones son **heurísticas** y no sustituyen el compilador, ESLint ni las pruebas. Se aplican a los archivos creados o modificados durante el turno. Seed Validator se activa también cuando cambia cualquier archivo o carpeta bajo src/seeds/, para revisar su estructura completa. No se aplican a proyectos ajenos a NestJS ni a carpetas sin cambios.

El plugin no modifica código por sí solo. El validador es **estático y heurístico**: no ejecuta el backend, PostgreSQL, TypeScript ni pruebas de integración. Los logs se guardan en `~/.codex/erixcel-query-validator/query-validator.log` para conservar compatibilidad.

## Instalación / actualización

En **Codex Desktop → Settings → Plugins**, actualiza el marketplace `erixcel/documentation` y después **actualiza o reinstala Erixcel NestJS**. Abre **Settings → Hooks** para revisar, confiar y activar individualmente los trece comandos.

Si instalaste por separado el antiguo **Erixcel NestJS Validators**, desinstálalo para que sus Hooks no se ejecuten dos veces.

## Pruebas manuales

Desde la raíz de este plugin:

```bash
python3 hooks/validate-query.py --check /ruta/a/src/queries/administrators/administrators.query.ts
python3 hooks/validate-core.py --check /ruta/a/src/core/cors.core.ts
```

Pruebas de ciclo de vida:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Documentación: [Skills](https://docs.erixcel.com/ia/skills) · [Hooks](https://docs.erixcel.com/ia/hooks).


## Organización interna de las reglas

Los archivos de `hooks/validators/` siguen el mismo patrón de `dto.py`: la función pública `validate_<recurso>(path)` aparece al principio y **orquesta** funciones privadas independientes `_validate_...`, con comentarios `# Regla 1: ...`, `# Regla 2: ...`, etc., inmediatamente antes de cada llamada. Cada helper está definido **debajo de la función principal** y devuelve sus errores para que el orquestador los reúna sin interrumpir las demás verificaciones; solo un error de lectura o formato que impide continuar corta la validación. `seed.py` también conserva `validate_seed_directory` para validar la carpeta, y `core.py` y `table.py` conservan utilidades auxiliares necesarias para sus reglas.

Esto es una **convención interna de los validadores Python**, no una nueva restricción para los archivos TypeScript de la aplicación. Mantiene los 13 Hooks existentes, sus puntos de entrada, sus mensajes ni sus comprobaciones. Cada regla puede ampliarse o probarse de forma aislada. La prueba `test_validator_rule_structure.py` comprueba el formato en los 12 módulos de validación, incluido DTO.

## Arquitectura modular de los Hooks

Cada `validate-*.py` mantiene su punto de entrada y su configuración en `hooks.json`, pero delega su regla a `validators/`: `controller.py`, `service.py`, `module.py`, `dto.py`, `functions.py`, `query.py`, `core.py`, `seed.py`, `table.py`, `script.py`, `tsconfig.py`, `types.py` y `_helpers.py` para funciones de análisis compartidas. `common/` contiene `discovery.py`, `snapshot.py`, `runner.py`, `reporter.py` y constantes. `analyzers/query_structure.py` mantiene la tokenización de consultas. Se retiraron las fachadas heredadas de la raíz (`validator_common.py`, `extra_rules.py`, `core_validator.py` y `query_structure.py`): ahora todos los imports internos apuntan a los módulos de `common/`, `validators/` y `analyzers/`. En la raíz de `hooks/` hay **exactamente 13 scripts Python** (1 `UserPromptSubmit` y 12 `Stop`) y el archivo de configuración **`hooks.json`**, que no es un Hook.

Los Hooks continúan aislados de React y no modifican los proyectos. Comprobación: `python3 -m unittest discover -s plugins/nestjs-standards/tests -p "test_*.py" -v`.
