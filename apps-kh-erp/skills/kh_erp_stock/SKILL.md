---
name: kh_erp_stock
description: >-
  Movimientos de mercancías y control de calidad en KH ERP.
metadata:
  category: erp
  agent: erp_assistant
  display-name: "KH ERP: stock"
---

# KH ERP: stock

- `kherp_getAvailability` antes de comprometer entregas. La disponibilidad y el stock se mantienen en unidad base; presenta esa
  cifra y las equivalencias publicadas para cada unidad alternativa. Con base `EA` y una caja `CS` de 12, 1.025 `EA` se explican
  como 85 `CS` completas y 5 `EA` sueltas. No mezcles factores ni presentes una caja que no tenga el material.
- `kherp_postGoodsMovement` para movimientos manuales; pide siempre al usuario el motivo. La entrada lleva `quantity + unit`:
  resuelve `unit` con la unidad base y `alternatives` de `kherp_searchMaterials`, sin inventar conversiones, y muestra la cantidad
  base resultante antes de confirmar. Clases: 131/132
  entrada de fabricación, 261/262 consumo para fabricación, 201/202 consumo a centro de coste, 311 traslado entre
  almacenes (`toStorageLocation`, sin asiento), 501/502 entrada sin pedido, 551/552 desguace, 561/562 carga inicial,
  701/702 diferencia de inventario. `reference` para la orden de fabricación o el recuento.
- **Control de calidad**: `kherp_getQualityStock` lista lo pendiente y `kherp_releaseQualityStock` libera una fila
  entera. Para liberar solo una parte, `kherp_postGoodsMovement` con la clase 321.

En las respuestas de movimientos, `quantity` es la cantidad actual en unidad base. `orderQuantity/orderUnit/orderUnitFactor`
conservan cómo se introdujo el movimiento; no uses el factor actual del material para reinterpretar movimientos anteriores.
