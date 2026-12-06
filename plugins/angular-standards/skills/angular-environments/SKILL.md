---
name: angular-environments
description: "Configuración de ejecución Angular."
---

# angular-environments

## Fuente de verdad

Consulta https://docs.erixcel.com/desarrollo/angular/src/environments antes de editar recursos de esta responsabilidad. La guía publicada gobierna las convenciones; no apliques convenciones de React o NestJS a Angular.

## Procedimiento

1. Identifica el recurso, sus imports, consumidores y carpeta de alcance mínimo.
2. Mantén environment.ts y environment.development.ts con las mismas claves y fileReplacements correctos en angular.json. Todo valor del frontend es público; no pongas credenciales. Centraliza URLs base y configuración consumida por providers.
3. Si mueves recursos, actualiza imports, proveedores, tests y rutas; no dupliques archivos ni utilices barrels para exponer privados.
4. Ejecuta el Hook pertinente en modo `--check`, el build Angular y las pruebas existentes. No elimines lógica ni sustituyas tipos por `any` para hacer pasar un validador.
