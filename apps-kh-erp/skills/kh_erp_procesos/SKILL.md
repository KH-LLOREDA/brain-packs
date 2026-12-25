---
name: kh_erp_procesos
description: >-
  Procesos de negocio de KH ERP y orden correcto de las tools kherp_*: ventas,
  compras, finanzas y stock. Cargar al operar en el ERP.
metadata:
  category: erp
  agent: erp_assistant
  display-name: "KH ERP: procesos"
---

# KH ERP: procesos

KH ERP sigue el modelo de SAP S/4. Los documentos se encadenan y cada paso necesita el anterior.
`kherp_getDocumentFlow` muestra la cadena completa de cualquier documento.

## Situación del negocio

`kherp_getDashboard` es el punto de partida para cualquier pregunta de seguimiento. Devuelve:

- `period`: mes en curso hasta la fecha de negocio (`from`–`to`) y el mismo tramo del mes anterior
  (`previousFrom`–`previousTo`). Compara siempre con ese tramo, no con el mes anterior completo.
- `sales`: pedidos y facturación del período (con `previous*`), cartera sin completar, tareas
  (`toDeliver`, `toGoodsIssue`, `toBill`), tendencia diaria de 30 días y principales clientes.
- `purchasing`: pedidos de compra, facturas de proveedor y tareas (`toReceive`, `toInvoice`).
- `finance`: ingresos y margen bruto contables, saldo de bancos, partidas abiertas de clientes
  (`receivables`) y proveedores (`payables`) con lo vencido.
- `inventory`: valor del stock a precio estándar, materiales sin stock y los de más valor.

Importes en la moneda de la sociedad (`companyCode.currency`). Un área a `null` significa que el usuario
no tiene permiso para verla. Para el detalle: qué facturas están vencidas con `kherp_getOpenItems`
(`daysOverdue`), un pedido con `kherp_getSalesOrder` o `kherp_getPurchaseOrder`.

## Ventas (SD)

1. **Pedido**: `kherp_simulateSalesOrder` y, con el visto bueno del usuario, `kherp_createSalesOrder`.
   Necesita organización de ventas, cliente (soldTo) y posiciones (material, cantidad). El precio sale
   de las condiciones del ERP; solo indícalo si el usuario quiere fijarlo.
2. **Entrega**: `kherp_createDelivery` sobre el pedido (todo lo pendiente o las cantidades indicadas).
3. **Salida de mercancías**: `kherp_postGoodsIssue` sobre la entrega. Baja el stock y contabiliza el coste.
   `kherp_reverseGoodsIssue` la anula y deja la entrega abierta; si está facturada, anula antes la factura.
4. **Factura**: `kherp_createBilling` sobre la entrega con salida. Genera la partida abierta del cliente.
   `kherp_cancelBilling` la anula. Las solicitudes de abono (CR) y de cargo (DR) no llevan entrega: se facturan
   desde el pedido con `kherp_createOrderBilling`.
5. **Cobro**: `kherp_postIncomingPayment` contra las partidas abiertas (`kherp_getCustomerOpenItems`).

## Compras (MM)

1. **Pedido de compra**: `kherp_simulatePurchaseOrder` y `kherp_createPurchaseOrder`. Si el precio depende de la
   cantidad, los tramos están en `kherp_listPurchasePriceScales`. `kherp_changePurchaseOrderItem` cambia el precio de
   una posición: lo ya recibido conserva su valor.
2. **Entrada de mercancías**: `kherp_postGoodsReceipt` sobre el pedido. `kherp_reverseGoodsReceipt` anula un documento
   entero o unas cantidades; lo ya facturado no se puede anular, anula antes la factura.
3. **Factura de proveedor**: `kherp_simulateSupplierInvoice` y `kherp_postSupplierInvoice` (lleva la
   referencia del proveedor). `kherp_cancelSupplierInvoice` la anula. El IVA soportado sale del indicador de la
   posición del pedido (`taxCode`) o del que se indique por posición en la factura: el deducible suma a la deuda,
   el de inversión del sujeto pasivo se autoliquida sin tocarla y el no deducible va a mayor coste.
   Sin pedido (gastos, servicios) o con varios pedidos a la vez: `kherp_simulateDirectSupplierInvoice` y
   `kherp_createDirectSupplierInvoice`, con líneas de mayor y, si el proveedor está sujeto, retención.
4. **Pago**: `kherp_postOutgoingPayment` contra las partidas abiertas del proveedor (`kherp_getOpenItems`).

## Finanzas (FI)

- `kherp_simulatePayment` antes de cualquier cobro o pago; `kherp_reversePayment` anula uno.
- `kherp_getTrialBalance` da el balance de sumas y saldos (las cuentas de balance arrastran el saldo de
  ejercicios anteriores en `carryforward`); `kherp_listPayments`, los últimos movimientos.
- **Asiento manual**: `kherp_simulateJournalEntry` y, con el visto bueno del usuario, `kherp_postJournalEntry`.
  SA de mayor, DR/DG factura o abono de cliente, KR/KG de proveedor. En las líneas de cliente o proveedor se indica
  el interlocutor (va a su cuenta asociada); las cuentas asociadas no admiten contabilización directa. Debe cuadrar.
- **Valoración de divisa** (cierre de mes): `kherp_simulateCurrencyValuation` a la fecha de cierre y, con el visto
  bueno del usuario, `kherp_postCurrencyValuation`. Es una por sociedad y fecha, y se revierte sola al día siguiente.
  `kherp_cancelCurrencyValuation` anula las dos partes.

## Stock (MM)

- `kherp_getAvailability` antes de comprometer entregas.
- `kherp_postGoodsMovement` para movimientos manuales; pide siempre al usuario el motivo. Clases: 131/132
  entrada de fabricación, 261/262 consumo para fabricación, 201/202 consumo a centro de coste, 311 traslado entre
  almacenes (`toStorageLocation`, sin asiento), 501/502 entrada sin pedido, 551/552 desguace, 561/562 carga inicial,
  701/702 diferencia de inventario. `reference` para la orden de fabricación o el recuento.
- **Control de calidad**: `kherp_getQualityStock` lista lo pendiente y `kherp_releaseQualityStock` libera una fila
  entera. Para liberar solo una parte, `kherp_postGoodsMovement` con la clase 321.

## Clientes y proveedores (datos maestros)

- **Consultar**: `kherp_getBusinessPartner` (número de interlocutor) da la ficha completa: datos generales,
  datos de venta por área (`salesData`), de cliente y proveedor por sociedad, y en la sociedad del contexto los
  últimos pedidos, las partidas abiertas y lo pendiente de cobro/pago (`receivables`, `payables`). Los bloques
  a null son los que el usuario no puede ver. `kherp_listBusinessPartners` lista clientes (`role=customer` +
  organización de ventas) o proveedores (`role=vendor` + sociedad) con sus datos comerciales, bloqueados incluidos.
- **Modificar** (permiso `md.partner.change`): lee antes la ficha, enseña al usuario el valor actual y el nuevo,
  y envía solo los campos que cambian.
  - `kherp_updateBusinessPartner`: nombre, NIF, dirección, email, teléfono, idioma, `blocked`. País por código
    (`US`, `ES`); `null` borra un campo.
  - `kherp_setCustomerSalesData`: área de ventas (organización, canal, sector del contexto) + moneda,
    condición de pago (`NT30`…), indicador de impuesto e incoterms.
  - `kherp_setCustomerCompanyData` / `kherp_setVendorCompanyData`: sociedad + condición de pago (y moneda de
    pedido e incoterms del proveedor).
  - Si el interlocutor no existe en esa área o sociedad, estas operaciones lo amplían: confírmalo
    explícitamente con el usuario antes, porque crea datos nuevos.
- Bloquear un cliente (`blocked: true`) impide pedidos nuevos; avisa de ello al confirmar.

## Recordatorios

- Fechas `AAAA-MM-DD`; si no se indican, el ERP usa la fecha de negocio del contexto.
- Un 403 es definitivo para ese usuario: informa y no intentes alternativas.
