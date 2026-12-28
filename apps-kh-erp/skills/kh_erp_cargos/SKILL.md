---
name: kh_erp_cargos
description: >-
  Cargos de clientes en KH ERP: qué se ha pactado con cada cliente, cuánto se lleva provisionado, qué queda pendiente de que nos facture y desde cuándo, y cómo registrar sus facturas de cargo, cerrar lo que ya no facturarán, provisionar los fijos o recalcular.
metadata:
  category: erp
  agent: erp_finance
  display-name: "KH ERP: cargos de clientes"
---

# KH ERP: cargos de clientes

Un cargo es lo que el cliente nos factura por publicidad, gama, rappel fuera de factura, logística… El ERP lo provisiona
(gasto contra una cuenta de cargos pendientes) antes de recibir su factura. No son los descuentos en factura ni las
solicitudes de cargo (DR), que son facturas nuestras. Tampoco las notas de cargo por mercancía no recibida o precios de una
factura: son reclamaciones y se abonan contra ella (`erp_sales`, `kherp_postInvoiceClaim`).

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
- **¿Qué hay antiguo por cerrar o reclamar?** `kherp_getChargeAging`: lo pendiente por ejercicio del cargo (`current`, `previous`,
  `before`, `older`) y la última vez que cada uno facturó (`lastInvoice`).
- **¿Cuadra con contabilidad?** `kherp_getChargeReconciliation`: partidas contra saldo por cuenta. `openingDifference` ya venía del
  sistema anterior; lo que haya que investigar es `entriesDifference`, con sus asientos en `entries`.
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
   `dueDate`, `taxCode` y `taxAmount` se envían solo si están en la factura o los da el usuario; si no, los pone el ERP.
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

## Cerrar lo que ya no van a facturar

Cerrar pasa lo pendiente a resultados, contra la cuenta de años anteriores del cargo. **Un cargo cerrado es un ingreso; un abono
cerrado, un gasto**: dejamos de reclamar lo que el cliente no nos ha descontado.

1. `kherp_getChargeAging` y `kherp_listOpenCharges` con `throughYear`, para ver qué hay y de quién. Si hay abonos (`credits`)
   importantes, dilo antes de seguir: quizá convenga reclamarlos.
2. Acuerda el alcance con el usuario: hasta qué ejercicio (`throughYear`), un cliente (`partner`), un cargo (`charge`) o unos grupos
   concretos (`groups`, con el `id` de `kherp_listOpenCharges`). No lo decidas tú, y no incluyas el ejercicio en curso si no lo pide.
3. `kherp_simulateChargeClosing` y enseña cuántas partidas son, cargos, abonos y el efecto en resultados (`result`: positivo, a
   favor), con los clientes que más pesan. No vuelques todos los grupos.
4. Con el visto bueno y un motivo (`reason`, va al texto del asiento), `kherp_closeCharges` con los mismos parámetros.

- **`side`**: `debits` cierra solo los cargos y deja los abonos pendientes de reclamar; `credits`, solo los abonos. Cuando cargos y
  abonos de un cliente casi se anulan, cerrar un solo lado da un resultado enorme que no es real: usa `all`.
- **Anular**: `kherp_cancelChargeClosing`; todo vuelve a quedar pendiente.
- Si el cliente factura más tarde algo ya cerrado, no habrá pendiente contra el que liquidarlo: se anula el cierre o va a `glLines`.
