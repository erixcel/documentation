---
name: angular-routes
description: "Rutas centralizadas y guards."
---

# angular-routes

## Fuente de verdad

Consulta https://docs.erixcel.com/desarrollo/angular/src/routes antes de editar recursos de esta responsabilidad. La guía publicada gobierna las convenciones; no apliques convenciones de React o NestJS a Angular.

## Procedimiento

1. Identifica el recurso, sus imports, consumidores y carpeta de alcance mínimo.
2. Registra el árbol completo exclusivamente en src/app/app.routes.ts; los helpers de URL van en src/routes/*.route.ts. Mantén guards, roles, lazy imports y redirecciones al reorganizar pantallas.
3. Si mueves recursos, actualiza imports, proveedores, tests y rutas; no dupliques archivos ni utilices barrels para exponer privados.
4. Ejecuta el Hook pertinente en modo `--check`, el build Angular y las pruebas existentes. No elimines lógica ni sustituyas tipos por `any` para hacer pasar un validador.
