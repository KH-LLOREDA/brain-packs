---
name: kh_erp_cargos
description: >-
  Cargos de clientes en KH ERP: qué se ha pactado con cada cliente, cuánto se lleva provisionado, qué queda pendiente de que nos facture y cómo registrar sus facturas de cargo, provisionar los fijos o recalcular.
metadata:
  category: erp
  agent: erp_finance
  display-name: "KH ERP: cargos de clientes"
---

# KH ERP: cargos de clientes

Un cargo es lo que el cliente nos factura por publicidad, gama, rappel fuera de factura, logística… El ERP lo provisiona
(gasto contra una cuenta de cargos pendientes) antes de recibir su factura. No son los descuentos en factura ni las
solicitudes de cargo (DR), que son facturas nuestras.

## Consultar

- **¿Qué tiene pactado un cliente?** `kherp_listChargeConditions` con `customer`: sus condiciones y las de su grupo y su
  cadena. **Se suman todas**, no gana la más específica. `value` se lee según `method`: `percent`, % sobre la base (`base`);
  `per_pallet`, importe por palé; `per_unit`, importe por `priceUnit` unidades; `fixed`, importe anual.
- **¿Cuánto llevamos provisionado?** `kherp_getChargeAccruals`, por cargo (`groupBy=charge`) o por cliente, grupo o cadena
  (`groupBy=partner`), mes a mes. Lo pactado con una cadena sale en la cadena, no en sus clientes.
  `previousSamePeriod` es el año anterior hasta la misma fecha y `previousTotal`, completo.
- **¿Qué nos falta por recibir de un cliente?** `kherp_listOpenCharges` con `partner`: lo provisionado y no facturado, por cargo
  y ejercicio. `open` es el neto; `credits`, la parte que viene de nuestras facturas de abono y resta. `ahead` es lo que un
  cargo fijo aún provisionará este año. De qué facturas viene: `kherp_listOpenChargeItems`, acotado a un `charge` y `fiscalYear`.
- **¿Qué fijos hay y qué falta por provisionar?** `kherp_getChargePlan`. Hasta `lastPeriod` es lo contabilizado; después,
  lo previsto.
- **¿Cuánto pesan en el margen?** Es de controlling (`erp_controlling`).

## Contabilizar

- **Porcentuales, por unidad y por palé**: se provisionan solos al facturar y se deshacen al anular la factura. No hay que
  hacer nada.
- **Fijos** (una vez al mes): `kherp_simulateFixedCharges` del ejercicio y mes y, con el visto bueno del usuario,
  `kherp_postFixedCharges`. Repetir un mes solo contabiliza lo que haya cambiado. Si `lastPeriod` no es el mes anterior, avisa
  de que falta alguno: lo no provisionado se repartiría entre los meses que quedan.
- **Cambio de condiciones con efecto atrás**: `kherp_simulateChargeRecalculation`, enseña las diferencias por cargo y, con el
  visto bueno, `kherp_recalculateCharges`. Contabiliza un asiento por factura con diferencias.

Las condiciones se crean y cambian en la página «Condiciones» del ERP (Cargos de clientes): no hay operación para hacerlo desde el chat.

## Registrar la factura de cargo de un cliente

1. Averigua con quién está pactado lo que factura: el cliente, su grupo o su cadena. `kherp_listChargePartners` los lista con el
   proveedor que emite sus facturas; `kherp_listOpenCharges` con ese `partner` enseña cada cargo y ejercicio con saldo.
2. Reparte la factura por cargo y ejercicio. El ejercicio es el del cargo, no el de la factura: en enero suelen facturar el año
   anterior. Si el concepto no dice claramente qué cargo es, enseña las opciones y pregunta.
3. `kherp_simulateChargeInvoice` y enseña, por cargo, lo facturado, lo que se liquida, la diferencia y lo que queda
   (`remaining`), con el total y el vencimiento. El total tiene que ser el de la factura.
4. Con el visto bueno, `kherp_postChargeInvoice`.

- **Abonos**: si facturan más que el neto pendiente, el cliente no ha descontado nuestros abonos. Se liquidan solo los cargos y
  los abonos quedan pendientes a nuestro favor (`remaining` negativo): avísalo, para reclamarlos.
- **Diferencias**: se admiten hasta la tolerancia de cada cargo. Si se pasa, el ERP lo rechaza: suele ser otro cargo, otro
  ejercicio u otro nivel (cliente o cadena). No la lleves a `glLines` sin que el usuario confirme la cuenta.
- **`close`**: si facturan un poco menos y el usuario confirma que no van a facturar el resto.
- **`credit`**: es un abono del cliente; los importes van en positivo.
- **`taxAmount`**: solo si la cuota de la factura no coincide con la calculada por redondeo.
- **Anular**: `kherp_cancelChargeInvoice`. Si ya está pagada, antes hay que anular el pago.

No la registres como factura de proveedor sin pedido: el gasto ya está provisionado y saldría dos veces.
