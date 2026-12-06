---
name: angular-layouts
description: "Layouts de secciones internas sin páginas anidadas."
---

# angular-layouts

## Fuente de verdad

Consulta https://docs.erixcel.com/desarrollo/angular/src/layouts antes de editar recursos de esta responsabilidad. La guía publicada gobierna las convenciones; no apliques convenciones de React o NestJS a Angular.

## Procedimiento

1. Identifica el recurso, sus imports, consumidores y carpeta de alcance mínimo.
2. layout/<sección>/<sección>.ts y .html para dividir lógica de la misma página y URL. Nunca añadas pages/ dentro de layout/. Los recursos privados viven en la sección, salvo que otros consumidores requieran moverlos al ancestro común.
3. Si mueves recursos, actualiza imports, proveedores, tests y rutas; no dupliques archivos ni utilices barrels para exponer privados.
4. Ejecuta el Hook pertinente en modo `--check`, el build Angular y las pruebas existentes. No elimines lógica ni sustituyas tipos por `any` para hacer pasar un validador.
