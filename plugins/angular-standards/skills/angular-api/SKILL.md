---
name: angular-api
description: "Usar al sincronizar los contratos generados de una API con Angular o al conectar el cliente con la configuración de la aplicación."
---

# Cliente API de Angular

Consulta [Servicios y cliente API en Angular](https://docs.erixcel.com/desarrollo/angular/src/services#regenerar-el-cliente).

- Trata `src/api/backend.api.ts` como salida del generador. Si cambia el contrato, modifica el origen en el backend y usa su generación de tipos. En Hubsme el comando es `npm run generate:types` desde el backend NestJS.
- Mantén los providers y la configuración de transporte en `src/app/` o junto a los adaptadores del área. Conserva el aislamiento entre la sesión de Backoffice y las de Pyme o Consultor.
- Usa los tipos generados para entradas, consultas y respuestas. Consume las operaciones mediante servicios `api-*`.
- Después de regenerar, revisa el diff, actualiza los consumidores y compila el frontend.
