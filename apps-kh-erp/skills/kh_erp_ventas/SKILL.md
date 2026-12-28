---
name: kh_erp_ventas
description: >-
  Del pedido de venta a la factura en KH ERP, sus anulaciones y los abonos y cargos sin entrega.
metadata:
  category: erp
  agent: erp_sales
  display-name: "KH ERP: ventas"
---

# KH ERP: ventas

1. **Pedido**: `kherp_simulateSalesOrder` y, con el visto bueno del usuario, `kherp_createSalesOrder`.
   Necesita organización de ventas, cliente (soldTo) y posiciones (material, cantidad). El precio sale
   de las condiciones del ERP; solo indícalo si el usuario quiere fijarlo.
2. **Entrega**: `kherp_createDelivery` sobre el pedido (todo lo pendiente o las cantidades indicadas).
3. **Salida de mercancías**: `kherp_postGoodsIssue` sobre la entrega. Baja el stock y contabiliza el coste.
   `kherp_reverseGoodsIssue` la anula y deja la entrega abierta; si está facturada, anula antes la factura.
4. **Factura**: `kherp_createBilling` sobre la entrega con salida. Genera la partida abierta del cliente.
   `kherp_cancelBilling` la anula. Las solicitudes de abono (CR) y de cargo (DR) no llevan entrega: se facturan
   desde el pedido con `kherp_createOrderBilling`. Si un cliente reclama algo de una factura, usa `kherp_postInvoiceClaim`, no
   una solicitud de abono: queda ligado a la factura.
5. **Cobro**: lo contabiliza finanzas (`erp_finance`). Lo que debe el cliente se ve en `kherp_getCustomerOpenItems`.
