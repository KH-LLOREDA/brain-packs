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
   una posición: lo ya recibido conserva su valor.
2. **Entrada de mercancías**: `kherp_postGoodsReceipt` sobre el pedido. `kherp_reverseGoodsReceipt` anula un documento
   entero o unas cantidades; lo ya facturado no se puede anular, anula antes la factura.
3. **Factura de proveedor**: `kherp_simulateSupplierInvoice` y `kherp_postSupplierInvoice` (lleva la
   referencia del proveedor). `kherp_cancelSupplierInvoice` la anula. El IVA soportado sale del indicador de la
   posición del pedido (`taxCode`) o del que se indique por posición en la factura: el deducible suma a la deuda,
   el de inversión del sujeto pasivo se autoliquida sin tocarla y el no deducible va a mayor coste.
   Sin pedido (gastos, servicios) o con varios pedidos a la vez: `kherp_simulateDirectSupplierInvoice` y
   `kherp_createDirectSupplierInvoice`, con líneas de mayor y, si el proveedor está sujeto, retención.
4. **Pago**: lo contabiliza finanzas (`erp_finance`). Lo que se debe al proveedor se ve en `kherp_getOpenItems`.
