---
name: angular-services
description: "Usar al crear o refactorizar servicios Angular que encapsulan endpoints y separan acceso a la API de lógica de presentación."
---

# Servicios Angular

Consulta [Servicios y cliente API en Angular](https://docs.erixcel.com/desarrollo/angular/src/services).

- Agrupa los servicios que usan el cliente generado en `src/services/api-public`, `api-pyme`, `api-consultant` o `api-backoffice`. Alinea el archivo `.service.ts` con el nombre del módulo del backend. Los servicios generales quedan en `src/services/`.
- Inyecta el cliente con `inject` en la clase `@Injectable`. Declara un método explícito por operación consumida.
- Usa `ApiQuery`, `ApiBody` y `Promise<ApiResponse<…>>` según la firma del cliente. Devuelve el cuerpo de la respuesta y conserva el tratamiento de errores. Para descargas, devuelve `Blob`.
- Deja la coordinación de varias peticiones, el estado y el armado de datos para una vista en su funcionalidad. Mantén en el adaptador únicamente las conversiones propias del contrato HTTP.
