---
name: angular-pages
description: "Usar al crear o reorganizar pantallas, layouts de área y el menú compartido según la estructura Angular de Erixcel."
---

# Páginas Angular

Consulta [Estructura de Angular](https://docs.erixcel.com/desarrollo/angular/estructura) y [Páginas y layouts](https://docs.erixcel.com/desarrollo/angular/src/pages).

- Distingue `src/main.ts`, que arranca Angular, de `src/pages/main.ts` y `main.html`, que definen el componente raíz.
- Organiza cada área en `src/pages/pages/<área>/` con `<área>.ts`, `<área>.html` y `pages/`. El layout contiene el `router-outlet` y su propia configuración de menú.
- Mantén la UI de cada rol en su área, incluso cuando otra área ofrezca una pantalla parecida. Usa `src/pages/components/` para el menú lateral, la navegación y piezas generales compartidas.
- Pon landing, autenticación y pantallas legales directamente por funcionalidad en `src/pages/root/`.
- Al mover una pantalla, actualiza sus imports y su ruta en `src/app/app.routes.ts`. Comprueba la navegación directa y el acceso desde el menú.
