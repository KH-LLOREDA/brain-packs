---
name: kh_erp_margenes
description: >-
  Cuenta de resultados y márgenes por cliente, cadena, canal, marca y material en KH ERP: qué operación usar y cómo leerla.
metadata:
  category: erp
  agent: erp_controlling
  display-name: "KH ERP: márgenes y resultado"
---

# KH ERP: márgenes y resultado

El resultado sale del diario contable, así que su total es el de contabilidad. El detalle de precios de las facturas separa
los descuentos, que en el diario van netos en la cuenta de ventas. Ingresos en positivo y gastos en negativo.

## Qué operación

- **¿Cómo va el año, qué línea ha cambiado?** `kherp_getResultStatement`: una fila por línea y una columna por mes. Con
  filtros, el resultado de un cliente, cadena, marca o material.
- **¿Qué clientes, cadenas o productos dejan más margen?** `kherp_getMargin` con `groupBy` y un rango `from`–`to`. Usa
  `limit` (p. ej. 15) si no hacen falta todas las filas: `meta.total` es siempre el total de todo.
- **¿De qué se compone una línea?** `kherp_getMarginLineDetail` con el código de la línea: cuentas y descuentos de factura.
- **¿Qué código tiene una cadena, un canal o una marca?** `kherp_getMarginValues`. Los clientes y materiales, con sus búsquedas.

Para combinar, filtra por una característica y agrupa por otra: las marcas de una cadena son `chain=<código>` con `groupBy=brand`. El
`filter` de cada fila de `kherp_getMargin` son los filtros que la aíslan.

## Cómo leerlo

- Los códigos y nombres de las líneas llegan en `meta.lines` y son configurables: no los des por sabidos. En `values` están
  los importes y en `percents` el porcentaje sobre la venta neta. Los subtotales (`kind: subtotal`) acumulan lo anterior.
- **Sin asignar** (`-` en los filtros) es lo que contabilidad no lleva a esa característica: muchos cargos van a la cadena y
  no a un cliente, y casi ninguno a un material. Marketing y estructura no van a ninguno. Si es relevante, dilo.
- El coste de la venta es el **coste estándar** del material, no el real de fabricación.
- La jerarquía, el canal y la marca son los de hoy en los maestros, también para períodos pasados.
- Un 403 (`authz.denied`) significa que el usuario no puede ver márgenes: dilo y no busques otra vía.
