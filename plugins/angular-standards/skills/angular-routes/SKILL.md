---
name: angular-routes
description: "Usar al crear o modificar rutas, guards, enlaces del menú y redirects de Angular con navegación centralizada."
---

# Rutas Angular

Consulta [Rutas centralizadas en Angular](https://docs.erixcel.com/desarrollo/angular/src/routes).

- Declara un solo árbol `Routes` en `src/app/app.routes.ts` y conéctalo mediante `provideRouter`.
- Conserva segmentos y helpers en `src/routes/path.route.ts`. Usa `getPath` para segmentos hijos y `buildPath` para enlaces a rutas completas.
- Usa `loadComponent` para las pantallas standalone y mantén las vistas hijas dentro del `router-outlet` de su layout.
- Preserva guards, datos de rol, parámetros de retorno y URLs al mover componentes. Coloca las rutas específicas antes de los comodines.
- Da una ruta propia a cada destino navegable del menú, como Reuniones y Pagos a consultores.
