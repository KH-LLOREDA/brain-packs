---
name: kh_erp_ofertas
description: >-
  Consultar, simular y crear ofertas de venta en KH ERP, convertirlas total o parcialmente en pedidos conservando sus precios y rechazarlas con motivo.
metadata:
  category: erp
  agent: erp_sales
  display-name: "KH ERP: ofertas de venta"
---

# KH ERP: ofertas de venta

## Consultar una oferta

- `kherp_listQuotations` busca ofertas y resume su situación. Para trabajar sobre una, consulta después
  `kherp_getQuotation` con su clave: cabecera, posiciones, cantidades ya pedidas y pendientes, y documentos creados.
- Antes de convertir o rechazar, vuelve a leer la oferta: otra conversión puede haber cambiado lo pendiente.
- Interpreta el estado antes de proponer el siguiente paso:

| Estado | Qué significa |
|---|---|
| `open` | No se ha convertido ninguna cantidad |
| `partially_ordered` | Hay cantidades convertidas y otras aún pendientes |
| `ordered` | Ya no queda nada pendiente de convertir |
| `rejected` | La oferta se ha rechazado |
| `expired` | Ha llegado a su fecha límite de validez |

No conviertas una oferta `ordered`, `rejected` o `expired`; enseña su estado y detente. La consulta requiere `sd.display`.

## Crear una oferta

1. **Sin `validTo` no se simula ni se propone una oferta.** Si el usuario no ha dado una fecha fin de validez, pregúntale
   «¿Hasta qué fecha debe ser válida la oferta?» y detente hasta que responda. Nunca inventes ni deduzcas esa fecha, no uses
   30 días ni cualquier otro valor por defecto y no la sustituyas por `quotationDate`.
2. Con la validez confirmada, resuelve cliente y materiales como en un pedido `OR`: la alta lleva la misma cabecera y posiciones,
   más `validTo`, obligatorio, y opcionalmente `quotationDate` (por defecto, la fecha de negocio). Cada posición lleva `quantity`
   y, cuando se ofertan cajas u otra presentación, `unit`, elegida entre la base y `alternatives` del value-help de materiales.
   `netPrice/priceUnit` se interpretan en `priceUnitOfMeasure` (KMEIN), por defecto la unidad de la posición y opcionalmente la base,
   sin pasar por un precio base redondeado. La oferta conserva KMEIN al convertirse en pedido y factura.
   Usa los valores organizativos del contexto si el usuario no indica otros.
3. `kherp_simulateQuotation` con exactamente los datos que quieres grabar. La simulación no crea la oferta. Enseña
   posiciones, cantidades de pedido y su equivalencia base, precios, totales y avisos; si el usuario corrige algo, vuelve a simular.
4. Solo con su confirmación explícita, `kherp_createQuotation` con los mismos datos. Devuelve el número de oferta y su
   validez. Tanto simular como crear requieren `sd.quotation.create`; la grabación además pasa por aprobación.

## Convertir una oferta en pedido

1. Lee la oferta con `kherp_getQuotation` y comprueba estado, validez y cantidades pendientes. La conversión es
   **acumulativa**: cada pedido descuenta lo convertido de lo que queda, nunca vuelve a tomar las cantidades originales.
2. Prepara el pedido con `orderDate`, `requestedDeliveryDate` y `customerReference` solo si proceden. `orderDate` no puede ser posterior a `validTo`; el último día de validez sí está permitido:
   - **Total**: omite `items` para convertir todo lo pendiente.
   - **Parcial**: indica `items` con las posiciones a convertir, cada una por su `itemNumber`. Pon `quantity` para una
     cantidad parcial; omítela para llevar todo lo pendiente de esa posición. `unit` es opcional: al omitirla se conserva la unidad
     de la oferta; indica `EA` solo para convertir explícitamente unidades sueltas. No superes lo pendiente en unidad base.
3. Simula antes el pedido resultante con `kherp_simulateSalesOrder`, usando los datos de la oferta y las posiciones y
   cantidades seleccionadas, con sus precios. Si sigues en la unidad de la oferta, utiliza su `orderUnitFactor` histórico, no el
   factor actual del material, y muestra la equivalencia base. Enseña el resultado y pide confirmación explícita para esa conversión.
4. Con el visto bueno, `kherp_createOrderFromQuotation` sobre la clave de la oferta. No uses `kherp_createSalesOrder`
   para convertirla: esta operación mantiene el vínculo y **preserva el precio unitario y el desglose (porcentajes y origen) de la oferta**; no añadas precios al body.
5. Devuelve el número de pedido y lo que queda pendiente. Mientras queden cantidades, la oferta seguirá
   `partially_ordered` y podrá tener conversiones posteriores; cada una necesita una nueva simulación y confirmación.
   La conversión requiere `sd.order.create` y aprobación.

Las cantidades actuales y pendientes que devuelve el ERP están en unidad base. `orderQuantity/orderUnit/orderUnitFactor` conservan
la presentación de la oferta y del pedido, de modo que un cambio posterior del factor en el maestro no altera lo ya documentado.

## Rechazar una oferta

1. Lee la oferta y enseña su número, cliente y estado. Pide o confirma el motivo: `reason` es obligatorio.
2. No existe una simulación de rechazo. Resume la consecuencia y pide confirmación explícita antes de grabar.
3. Con el visto bueno, `kherp_rejectQuotation` con `{reason}`. Requiere `sd.quotation.create` y aprobación.

**Ninguna grabación se hace sin confirmación previa**: alta, cada conversión y rechazo. Una petición genérica de
«tramitar ofertas» no confirma operaciones distintas ni conversiones futuras.

Una respuesta verbal o una delegación no sustituye a la tool de escritura. Sin una respuesta de éxito de
`kherp_createQuotation`, `kherp_createOrderFromQuotation` o `kherp_rejectQuotation`, no afirmes que el documento existe
ni inventes su número o estado. Si la llamada no se hizo, hazla; si fue rechazada o falló, comunica el error real.
