---
name: angular-enums
description: "Enums por ámbito de Angular."
---

# angular-enums

## Fuente de verdad

Consulta https://docs.erixcel.com/desarrollo/angular/src/enums antes de editar recursos de esta responsabilidad. La guía publicada gobierna las convenciones; no apliques convenciones de React o NestJS a Angular.

## Procedimiento

1. Identifica el recurso, sus imports, consumidores y carpeta de alcance mínimo.
2. Usa enums/*.enum.ts y declara solo imports y enums. Los globales del dominio van en src/app/enums, los privados dentro de la página; no vuelvas a crear src/enums/ ni copies enums generados desde API.
3. Si mueves recursos, actualiza imports, proveedores, tests y rutas; no dupliques archivos ni utilices barrels para exponer privados.
4. Ejecuta el Hook pertinente en modo `--check`, el build Angular y las pruebas existentes. No elimines lógica ni sustituyas tipos por `any` para hacer pasar un validador.
