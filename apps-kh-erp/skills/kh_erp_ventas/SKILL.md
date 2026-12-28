---
name: kh_erp_ventas
description: >-
  De la oferta o el pedido de venta a la factura en KH ERP, sus anulaciones y los abonos y cargos sin entrega.
metadata:
  category: erp
  agent: erp_sales
  display-name: "KH ERP: ventas"
---

# KH ERP: ventas

## Ofertas

Una oferta mantiene precios y condiciones hasta `validTo`, incluido ese día. No reserva stock ni contabiliza: no es un pedido.

- **Crear**: `kherp_simulateQuotation` y, con el visto bueno, `kherp_createQuotation`. Lleva los mismos datos que un pedido y,
  además, `validTo`, que es obligatorio: si el usuario no lo dice, pregúntaselo; no lo supongas. El precio sale de las condiciones
  del cliente; solo indícalo si el usuario lo fija.
- **Buscar**: `kherp_listQuotations` por cliente, texto o estado; `kherp_getQuotation` da los precios, lo que queda de cada
  posición (`openQuantity`) y los pedidos que han salido de ella.
- **El cliente acepta**: `kherp_createOrderFromQuotation`. Sin `items`, todo lo que queda; si acepta una parte, sus posiciones y
  cantidades, en la unidad de la oferta (`unit`). El resto sigue abierto para otro pedido. El pedido lleva el precio ofertado aunque
  la tarifa haya cambiado: no crees uno con `kherp_createSalesOrder`. Mira antes la oferta para decir qué se pide, a qué precio y qué queda.
- **El cliente no compra**: `kherp_rejectQuotation` con el motivo que dé el usuario. Cierra lo que quede y no se puede deshacer; los
  pedidos hechos siguen igual.
- **Caducada** (`expired`): ya no se puede pedir, tampoco con otra fecha. Dilo con la fecha en que venció y propón una oferta nueva
  con los precios de hoy, simulada, para que el usuario vea si cambian.

## Del pedido a la factura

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
