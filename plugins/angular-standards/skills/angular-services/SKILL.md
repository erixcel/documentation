---
name: angular-services
description: "Servicios Injectable, APIs y separación de contratos."
---

# angular-services

## Fuente de verdad

Consulta https://docs.erixcel.com/desarrollo/angular/src/services antes de editar recursos de esta responsabilidad. La guía publicada gobierna las convenciones; no apliques convenciones de React o NestJS a Angular.

## Procedimiento

1. Identifica el recurso, sus imports, consumidores y carpeta de alcance mínimo.
2. Cada *.service.ts contiene una clase exportada @Injectable y sus imports. No coloques type/interface/enum/const externos o funciones al nivel superior. Usa interfaces/ para contratos, functions/ para utilidades sin DI, services/api-*/ para clientes y *.provider.ts para providers de API.
3. Si mueves recursos, actualiza imports, proveedores, tests y rutas; no dupliques archivos ni utilices barrels para exponer privados.
4. Ejecuta el Hook pertinente en modo `--check`, el build Angular y las pruebas existentes. No elimines lógica ni sustituyas tipos por `any` para hacer pasar un validador.
