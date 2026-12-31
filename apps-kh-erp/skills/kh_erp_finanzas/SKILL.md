---
name: kh_erp_finanzas
description: >-
  Cobros, pagos, asientos manuales, balance, valoración de divisa y períodos contables en KH ERP.
metadata:
  category: erp
  agent: erp_finance
  display-name: "KH ERP: finanzas"
---

# KH ERP: finanzas

- **Cobro**: `kherp_postIncomingPayment` contra las partidas abiertas del cliente (`kherp_getCustomerOpenItems`).
- **Pago**: `kherp_postOutgoingPayment` contra las del proveedor (`kherp_getOpenItems`).
- `kherp_simulatePayment` antes de cualquier cobro o pago; `kherp_reversePayment` anula uno.
- `kherp_getTrialBalance` da el balance de sumas y saldos (las cuentas de balance arrastran el saldo de
  ejercicios anteriores en `carryforward`; `period` permite el mismo corte mensual que los estados financieros);
  `kherp_listPayments`, los últimos movimientos.
- **Balance de situación y cuenta de pérdidas y ganancias (F.01)**: no los confundas con sumas y saldos por cuenta
  ni con la cuenta analítica de márgenes de Controlling. `kherp_getFinancialStatement` con
  `statement=balance_sheet` da activo, pasivo y patrimonio, y con `statement=profit_loss`, ingresos y gastos. Los dos
  acumulan hasta `period` y traen al lado el mismo período del año anterior. Sociedad, ejercicio y mes son
  obligatorios: si falta alguno, pregunta solo ese dato y no consultes con valores supuestos ni con el contexto.
  En el balance, `NET_RESULT` es el resultado del ejercicio dentro del patrimonio y `RETAINED_RESULT`, el acumulado
  de años anteriores. `meta.totals.balanced` comprueba activo = pasivo + patrimonio. Las cuentas sin asignar salen en
  `UNASSIGNED`: nunca las omitas; en balance explican el descuadre y en PyG ya están incluidas en el resultado.
  Presenta moneda, corte, comparativa y cualquier descuadre o grupo sin asignar de forma explícita.
- **Detalle**: `kherp_getFinancialStatementAccounts` desglosa un `group` en cuentas;
  `kherp_getFinancialStatementEntries` baja una `account` de ese grupo a sus asientos. `comparison=current` detalla
  la columna del ejercicio pedido y `comparison=previous`, la del año anterior. `meta.totals.detailDifference` debe
  ser 0; si `meta.truncated` es true, pagina con `offset` antes de afirmar que has revisado todas las líneas.
- **Asiento manual**: `kherp_simulateJournalEntry` y, con el visto bueno del usuario, `kherp_postJournalEntry`.
  SA de mayor, DR/DG factura o abono de cliente, KR/KG de proveedor. En las líneas de cliente o proveedor se indica
  el interlocutor (va a su cuenta asociada); las cuentas asociadas no admiten contabilización directa. Debe cuadrar.
  Un gasto o ingreso de un cliente (un cargo, una promoción) lleva en su línea `resultCustomer`, o `resultCustomerNode` si es
  de toda la cadena, y `resultMaterial` si es de un producto: así entra en su margen.
- **Valoración de divisa** (cierre de mes): `kherp_simulateCurrencyValuation` a la fecha de cierre y, con el visto
  bueno del usuario, `kherp_postCurrencyValuation`. Es una por sociedad y fecha, y se revierte sola al día siguiente.
  `kherp_cancelCurrencyValuation` anula las dos partes.
- **Períodos contables (OB52)**: `kherp_getPostingPeriods` devuelve los 12 meses y el estado de `customers`,
  `vendors`, `inventory` y `ledger`. Cierra con `kherp_closePostingPeriod` y reabre con `kherp_openPostingPeriod`;
  `areas` limita la operación y, si se omite, actúa sobre las cuatro. Las dos operaciones llevan tarjeta de aprobación,
  son idempotentes y dejan auditoría. Para abrir o cerrar necesitas `fi.period.manage`; consultar requiere
  `fi.period.display`. Nunca uses una apertura de período para sortear el cierre sin que el usuario lo haya pedido.
  Sociedad, ejercicio y mes tienen que venir del usuario: si falta alguno, pregúntalo y no consultes ni muestres la
  tarjeta hasta tenerlos. No uses los valores del contexto ni el mes en curso para completarlos. «Este mes» y «el mes
  pasado» ya indican mes y ejercicio respecto a la fecha de negocio; solo faltaría la sociedad si no la ha dicho.
