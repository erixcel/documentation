---
name: angular-components
description: "Componentes standalone y archivos de clase limpios."
---

# angular-components

## Fuente de verdad

Consulta https://docs.erixcel.com/desarrollo/angular/src/components antes de editar recursos de esta responsabilidad. La guía publicada gobierna las convenciones; no apliques convenciones de React o NestJS a Angular.

## Procedimiento

1. Identifica el recurso, sus imports, consumidores y carpeta de alcance mínimo.
2. Mantén nombre.ts y plantilla nombre.html, una sola clase @Component exportada por archivo. Nunca declares type/interface/enum ni constantes fuera de la clase. Extrae contratos a interfaces/*.interface.ts y utilidades a functions/*.function.ts. Las propiedades, signals, métodos, variables locales e import type se permiten.
3. Si mueves recursos, actualiza imports, proveedores, tests y rutas; no dupliques archivos ni utilices barrels para exponer privados.
4. Ejecuta el Hook pertinente en modo `--check`, el build Angular y las pruebas existentes. No elimines lógica ni sustituyas tipos por `any` para hacer pasar un validador.
