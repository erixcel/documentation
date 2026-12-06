---
name: angular-styles
description: "Tokens globales y Tailwind."
---

# angular-styles

## Fuente de verdad

Consulta https://docs.erixcel.com/desarrollo/angular/src/styles antes de editar recursos de esta responsabilidad. La guía publicada gobierna las convenciones; no apliques convenciones de React o NestJS a Angular.

## Procedimiento

1. Identifica el recurso, sus imports, consumidores y carpeta de alcance mínimo.
2. Mantén src/styles.css con Tailwind y tokens. Prefiere clases Tailwind en templates y no guardes secretos en CSS. No copies la prohibición total de CSS propio de React: respeta la configuración de Angular.
3. Si mueves recursos, actualiza imports, proveedores, tests y rutas; no dupliques archivos ni utilices barrels para exponer privados.
4. Ejecuta el Hook pertinente en modo `--check`, el build Angular y las pruebas existentes. No elimines lógica ni sustituyas tipos por `any` para hacer pasar un validador.
