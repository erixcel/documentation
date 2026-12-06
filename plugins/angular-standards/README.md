# Erixcel Angular

Plugin de Codex para la [arquitectura Angular de Erixcel](https://docs.erixcel.com/desarrollo/angular/estructura). Contiene cinco skills y cuatro Hooks. Consulta la [guía de instalación](https://docs.erixcel.com/ia/angular).

| Evento | Hook | Alcance |
| --- | --- | --- |
| `UserPromptSubmit` | Detect Changes | Guarda rutas y hashes de los archivos `.ts` y `.html` del frontend identificado. |
| `Stop` | Architecture Validator | Revisa la estructura de `src/app/pages/`, los layouts y la ubicación del árbol de rutas. |
| `Stop` | Template & Type Validator | Revisa `*ngIf`, `*ngFor` y tipos `any` en código propio. |
| `Stop` | API Service Validator | Revisa la ubicación y nomenclatura de adaptadores e identifica aliases de endpoints. |

Los Hooks operan sobre los cambios desde el comienzo del turno. Reportan archivos y líneas sin editar el proyecto. Si Codex ya está corrigiendo un hallazgo de `Stop`, muestran el mensaje sin volver a bloquear el turno. El archivo `src/api/backend.api.ts` se excluye del chequeo de `any` porque se genera desde el backend.

## Validación manual

Usa Node.js y, para validar código, las dependencias TypeScript y `@angular/compiler` del frontend. Desde el repositorio del plugin, usa la ruta de un frontend Angular:

~~~bash
node plugins/angular-standards/hooks/angular-hook.mjs architecture --check /ruta/frontend
node plugins/angular-standards/hooks/angular-hook.mjs templates --check /ruta/frontend
node plugins/angular-standards/hooks/angular-hook.mjs services --check /ruta/frontend
~~~

`--check` revisa todo el frontend, incluidos incumplimientos anteriores al turno. Devuelve `0` si pasa, `1` si hay hallazgos y `2` si no puede ejecutar la validación. Los estilos Tailwind y el comportamiento se revisan mediante las skills, la compilación y las pruebas del frontend.
