---
name: angular-functions
description: "Funciones TypeScript de Angular."
---

# angular-functions

## Fuente de verdad

Consulta https://docs.erixcel.com/desarrollo/angular/src/functions antes de editar recursos de esta responsabilidad. La guía publicada gobierna las convenciones; no apliques convenciones de React o NestJS a Angular.

## Procedimiento

1. Identifica el recurso, sus imports, consumidores y carpeta de alcance mínimo.
2. Archivos *.function.ts: imports y funciones exportadas, nunca clases, type/interface, enums ni declaraciones const fuera. Las funciones propias de una clase se quedan como métodos. Ubica cada recurso en el ancestro común más cercano; funciones compartidas entre áreas van en src/app/functions/.
3. Si mueves recursos, actualiza imports, proveedores, tests y rutas; no dupliques archivos ni utilices barrels para exponer privados.
4. Ejecuta el Hook pertinente en modo `--check`, el build Angular y las pruebas existentes. No elimines lógica ni sustituyas tipos por `any` para hacer pasar un validador.
