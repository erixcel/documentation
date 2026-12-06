---
name: angular-interfaces
description: "Types e interfaces TypeScript."
---

# angular-interfaces

## Fuente de verdad

Consulta https://docs.erixcel.com/desarrollo/angular/src/interfaces antes de editar recursos de esta responsabilidad. La guía publicada gobierna las convenciones; no apliques convenciones de React o NestJS a Angular.

## Procedimiento

1. Identifica el recurso, sus imports, consumidores y carpeta de alcance mínimo.
2. Usa interfaces/*.interface.ts con imports y declaraciones type/interface solamente. Prohibido añadir contratos dentro de dashboard.ts, componentes o Services. Conserva tipos de terceros mediante import type y mueve archivos al ancestro común cuando cambien los consumidores.
3. Si mueves recursos, actualiza imports, proveedores, tests y rutas; no dupliques archivos ni utilices barrels para exponer privados.
4. Ejecuta el Hook pertinente en modo `--check`, el build Angular y las pruebas existentes. No elimines lógica ni sustituyas tipos por `any` para hacer pasar un validador.
