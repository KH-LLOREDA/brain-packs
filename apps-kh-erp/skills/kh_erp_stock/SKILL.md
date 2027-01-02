---
name: kh_erp_stock
description: >-
  Movimientos de mercancías, control de calidad y recuento físico en KH ERP.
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
- **Recuento físico**:
  - Consulta con `kherp_listPhysicalInventoryCounts` y `kherp_getPhysicalInventoryCount`, siempre por `documentId` al actuar: el número se repite cada ejercicio.
  - Antes de `kherp_createPhysicalInventoryCount`, pregunta cualquier dato que falte: centro, almacén, fecha prevista y si quiere todo el almacén o materiales concretos con su tipo de stock. No des por supuesto todo el almacén ni completes materiales por tu cuenta.
  - En `kherp_enterPhysicalInventoryCount`, una posición que el usuario no menciona no se envía y queda sin contar: nunca la conviertas en cero. El cero es un dato válido solo cuando el usuario lo ha contado expresamente.
  - Si todavía no había nada anotado, `mode` vacío o `add` suma la primera anotación. Si ya había una cantidad, pregunta si la nueva suma (`add`), sustituye una anotación errónea conservando la foto (`correct`), es un conteo nuevo completo que toma el stock actual (`recount`) o debe quedar sin contar (`clear`). No elijas el modo por intuición.
  - Para un material que no estaba en la lista, indica material, tipo de stock, cantidad y unidad en vez de `itemNumber`. Convierte a unidad base con las alternativas publicadas; no inventes factores.
  - Antes de `kherp_postPhysicalInventoryCount`, ejecuta `kherp_simulatePhysicalInventoryCount`, muestra diferencia en cantidad e importe por posición, los totales, los avisos de stock cambiado y todas las posiciones que quedan sin contar. Explica que esas posiciones no se modifican y pide confirmación.
  - Tras contabilizar o anular con `kherp_postPhysicalInventoryCount` / `kherp_cancelPhysicalInventoryCount`, muestra el documento de material y el asiento. Si la API avisa de stock cambiado, detente y revisa con el usuario si corresponde `recount`.

En las respuestas de movimientos, `quantity` es la cantidad actual en unidad base. `orderQuantity/orderUnit/orderUnitFactor`
conservan cómo se introdujo el movimiento; no uses el factor actual del material para reinterpretar movimientos anteriores.
