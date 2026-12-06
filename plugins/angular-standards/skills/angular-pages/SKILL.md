---
name: angular-pages
description: "Páginas, subpáginas y ámbitos compartidos."
---

# angular-pages

## Fuente de verdad

Consulta https://docs.erixcel.com/desarrollo/angular/src/pages antes de editar recursos de esta responsabilidad. La guía publicada gobierna las convenciones; no apliques convenciones de React o NestJS a Angular.

## Procedimiento

1. Identifica el recurso, sus imports, consumidores y carpeta de alcance mínimo.
2. Cada página posee nombre.ts y nombre.html dentro de su carpeta. Páginas nuevas con URL propia en pages/, no en content/. Una pantalla extensa se divide en layout/; ahí no puede haber pages/. Los contratos del dashboard viven en interfaces/ de su página; solo suben al ancestro común si varias vistas los consumen.
3. Si mueves recursos, actualiza imports, proveedores, tests y rutas; no dupliques archivos ni utilices barrels para exponer privados.
4. Ejecuta el Hook pertinente en modo `--check`, el build Angular y las pruebas existentes. No elimines lógica ni sustituyas tipos por `any` para hacer pasar un validador.
