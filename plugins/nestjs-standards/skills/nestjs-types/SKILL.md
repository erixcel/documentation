---
name: nestjs-types
description: "Organiza types e interfaces internos en types/*.type.ts dentro de módulos NestJS; diferencia contratos internos de DTO HTTP."
---

# nestjs-types

## Fuente de verdad

- Documentación: https://docs.erixcel.com/desarrollo/nestjs/src/types/index
- Documento fuente: https://raw.githubusercontent.com/erixcel/documentation/main/desarrollo/nestjs/src/types/index.mdx

## Procedimiento obligatorio

1. Inspecciona el módulo y sus consumidores. Si el contrato representa la entrada, respuesta o validación HTTP, usa `dto/` y no `types/`.
2. Para contratos internos que usan Service, Query o Functions, crea `types/<dominio>.type.ts`, con imports y declaraciones `type` o `interface` únicamente.
3. Colócalo en el módulo consumidor más pequeño o en el ancestro común si lo comparten varios módulos; no dupliques el contrato ni lo reexportes por `index.ts`.
4. No declares funciones, `const`, clases, `enum` ni código ejecutable en estos archivos. Los bloques de negocio pertenecen a `functions/*.function.ts`, en métodos estáticos decorados.
5. Actualiza imports, compila TypeScript y ejecuta Type Validator y las pruebas del backend. No alteres las APIs ni elimines tipos para satisfacer el Hook.
