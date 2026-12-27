---
name: kh_erp_cargos
description: >-
  Cargos de clientes en KH ERP: qué se ha pactado con cada cliente, cuánto se lleva provisionado y cómo provisionar los fijos o recalcular facturas.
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
Las facturas de cargo que envía el cliente todavía no se asignan a su provisión en el ERP.
