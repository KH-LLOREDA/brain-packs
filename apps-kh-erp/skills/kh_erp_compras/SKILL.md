---
name: kh_erp_compras
description: >-
  Del pedido de compra a la factura de proveedor en KH ERP, con anulaciones, precios por escala y facturas sin pedido.
metadata:
  category: erp
  agent: erp_purchasing
  display-name: "KH ERP: compras"
---

# KH ERP: compras

1. **Pedido de compra**: `kherp_simulatePurchaseOrder` y `kherp_createPurchaseOrder`. Si el precio depende de la
   cantidad, los tramos están en `kherp_listPurchasePriceScales`. `kherp_changePurchaseOrderItem` cambia el precio de
   una posición: lo ya recibido conserva su valor. Las posiciones llevan `quantity` y, si se pide una presentación alternativa,
   `unit`; selecciona solo una unidad publicada en `kherp_searchMaterials` y muestra su equivalencia base antes de confirmar.
   Si el usuario fija un precio por unidad de pedido, envía `netPrice/priceUnit` en esa `unit`; el ERP calcula el importe con su cantidad de pedido directamente;
   no lo derives de un precio base redondeado. En subcontratación, aplica las mismas reglas de `quantity + unit` y conversión
   a los componentes: sus cantidades actuales y consumos de stock son siempre en unidad base.
2. **Entrada de mercancías**: `kherp_postGoodsReceipt` sobre el pedido. En recepciones parciales, las posiciones admiten
   `quantity + unit`; si omites `unit`, conservas la unidad y el factor histórico del pedido, y con `unit: "EA"` recibes suelto.
   `kherp_reverseGoodsReceipt` anula un documento entero o unas cantidades con la misma regla de unidad; lo ya facturado no se
   puede anular, anula antes la factura.
3. **Factura de proveedor**: `kherp_simulateSupplierInvoice` y `kherp_postSupplierInvoice` (lleva la
   referencia del proveedor). Al indicar cantidades parciales, `unit` es opcional y sigue la misma regla de seguimiento:
   omisión igual a unidad origen y `EA` solo si se pide explícitamente. `kherp_cancelSupplierInvoice` la anula. El IVA
   soportado sale del indicador de la posición del pedido (`taxCode`) o del que se indique por posición en la factura: el deducible suma a la deuda,
   el de inversión del sujeto pasivo se autoliquida sin tocarla y el no deducible va a mayor coste.
   Sin pedido (gastos, servicios) o con varios pedidos a la vez: `kherp_simulateDirectSupplierInvoice` y
   `kherp_createDirectSupplierInvoice`, con líneas de mayor y, si el proveedor está sujeto, retención.
4. **Pago**: lo contabiliza finanzas (`erp_finance`). Lo que se debe al proveedor se ve en `kherp_getOpenItems`.

`quantity`, `receivedQuantity` e `invoicedQuantity` son cantidades base al consultar pedidos, entradas y facturas. La cantidad y
unidad que vio el proveedor se conservan en `orderQuantity/orderUnit/orderUnitFactor`; usa ese factor histórico al continuar en
la misma unidad, aunque el maestro del material cambie después.
