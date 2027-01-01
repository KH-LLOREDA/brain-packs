---
name: kh_erp_ventas
description: >-
  De la oferta y el pedido de venta a la factura en KH ERP, sus anulaciones y los abonos y cargos sin entrega.
metadata:
  category: erp
  agent: erp_sales
  display-name: "KH ERP: ventas"
---

# KH ERP: ventas

1. **Oferta**: consúltala con `kherp_listQuotations` y `kherp_getQuotation`; simúlala antes de crearla y conviértela con
   `kherp_createOrderFromQuotation`, total o parcialmente, para conservar sus precios. La guía `kh_erp_ofertas` detalla
   las conversiones acumulativas, el rechazo y la confirmación obligatoria de cada grabación.
2. **Pedido**: `kherp_simulateSalesOrder` y, con el visto bueno del usuario, `kherp_createSalesOrder`.
   Necesita organización de ventas, cliente (soldTo) y posiciones (material, `quantity` y, si procede, `unit`). Resuelve `unit`
   con la unidad base y las `alternatives` del material; enseña la conversión a base antes de confirmar. El precio sale de las
   condiciones del ERP; solo indícalo si el usuario quiere fijarlo. `netPrice/priceUnit` se interpretan en `priceUnitOfMeasure`
   (KMEIN), que por defecto es la `unit` de la posición y puede ser la base. No reconstruyas el importe desde un precio base
   redondeado. En la respuesta, el precio de la presentación es `orderNetPrice/orderPriceUnit` y KMEIN se devuelve en `priceUnitOfMeasure`.
3. **Entrega**: `kherp_createDelivery` sobre el pedido (todo lo pendiente o las cantidades indicadas). En una entrega parcial,
   cada posición admite `quantity + unit`; si omites `unit`, continúa en la unidad histórica del pedido y con su factor congelado.
   Indica `unit: "EA"` solo si el usuario quiere entregar unidades sueltas. No cambies de cajas a unidades por tu cuenta.
4. **Salida de mercancías**: `kherp_postGoodsIssue` sobre la entrega. Baja el stock y contabiliza el coste.
   `kherp_reverseGoodsIssue` la anula y deja la entrega abierta; si está facturada, anula antes la factura.
5. **Factura**: `kherp_createBilling` sobre la entrega con salida. Genera la partida abierta del cliente y
   `kherp_cancelBilling` la anula. Si indicas cantidades parciales, aplica la misma regla de `quantity + unit`: omisión igual
   a unidad origen y `EA` solo explícita. Las solicitudes de abono (CR) y de cargo (DR) no llevan entrega: se facturan desde
   el pedido con `kherp_createOrderBilling`, siguiendo esa misma regla de unidad. Si un cliente reclama algo de una factura,
   usa `kherp_postInvoiceClaim`, no una solicitud de abono: queda ligado a la factura.
6. **Cobro**: lo contabiliza finanzas (`erp_finance`). Lo que debe el cliente se ve en `kherp_getCustomerOpenItems`.

En consultas y respuestas, `quantity`, `deliveredQuantity` y `billedQuantity` están en unidad base. Para explicar cómo se pidió,
entregó o facturó, muestra además `orderQuantity`, `orderUnit` y `orderUnitFactor`; no recalcules esa presentación histórica con
las alternativas actuales del material.
