---
name: angular-guards
description: "Guards funcionales o de clase."
---

# angular-guards

## Fuente de verdad

Consulta https://docs.erixcel.com/desarrollo/angular/src/guards antes de editar recursos de esta responsabilidad. La guía publicada gobierna las convenciones; no apliques convenciones de React o NestJS a Angular.

## Procedimiento

1. Identifica el recurso, sus imports, consumidores y carpeta de alcance mínimo.
2. Mantén *.guard.ts, permite CanActivateFn o clase Injectable si corresponde. Los types/interfaces/enums declarados dentro del guard deben extraerse a sus carpetas. Preserva la autorización del backend, returnUrl y configuración por rol.
3. Si mueves recursos, actualiza imports, proveedores, tests y rutas; no dupliques archivos ni utilices barrels para exponer privados.
4. Ejecuta el Hook pertinente en modo `--check`, el build Angular y las pruebas existentes. No elimines lógica ni sustituyas tipos por `any` para hacer pasar un validador.
