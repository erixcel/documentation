---
name: angular-components
description: "Usar al crear o editar componentes standalone y plantillas Angular con signals, control de flujo moderno y Tailwind."
---

# Componentes Angular

Consulta [Componentes y plantillas de Angular](https://docs.erixcel.com/desarrollo/angular/src/components).

- Mantén junto a la pantalla sus componentes privados. Usa `src/pages/components/` para piezas compartidas entre áreas y `src/components/` para piezas globales.
- Usa componentes standalone, `input` y `output` para contratos nuevos, `signal` para estado mutable y `computed` para derivaciones. Reserva `effect` para efectos que reaccionan a cambios.
- Usa `@if`, `@for` y una clave `track` estable. Tipifica los datos con los contratos generados, tipos propios o `unknown` con validación.
- Escribe los estilos nuevos con Tailwind y los tokens de `src/styles.css`. Separa los labels de sus inputs con `mb-2 block` o su equivalente según el layout existente.
