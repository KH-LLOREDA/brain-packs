---
name: kh_erp_finanzas
description: >-
  Gastos pagados, depósitos bancarios, cobros, pagos, asientos manuales, balance, valoración de divisa y períodos contables en KH ERP.
metadata:
  category: erp
  agent: erp_finance
  display-name: "KH ERP: finanzas"
---

# KH ERP: finanzas

## Gastos ya pagados por banco o tarjeta

Usa este circuito para recibos y facturas cuyo cobro o pago ya se ha producido. No lo uses para una factura pendiente ni para un depósito bancario.

1. Resuelve sociedad, fecha, moneda y referencia. Consulta `kherp_getExpenseMasterData` para obtener las opciones reales de cuentas, bancos/tarjetas, proveedores, impuestos, centros de coste y órdenes.
2. Si falta la cuenta de gasto y solo una de las reales encaja claramente por su nombre, propónla: la tarjeta la enseña con su nombre, y tu respuesta dice que la has elegido tú. Si encajan varias o ninguna (un seguro, un transporte o una cuota sin cuenta propia), pregunta mostrando las cuentas reales; no uses una genérica ni inventes el número. Si falta banco y hay varios, pregunta con sus códigos y nombres. Si solo hay uno, úsalo.
3. Con proveedor, el ERP crea factura sin pedido y pago compensado, aplicando sus retenciones. Sin proveedor, crea un asiento directo; no admitirá retención. La tarjeta es un banco propio de tipo `card` y aumenta un pasivo; su liquidación posterior se hace con un asiento manual, no con otro gasto.
4. Cada línea necesita cuenta e importe distinto de cero, y puede llevar impuesto, texto y centro de coste u orden (no ambos). Se admiten líneas negativas. Un total negativo es una devolución: entra en el banco o reduce el pasivo de tarjeta.
5. Simula siempre con `kherp_simulateExpense`. Presenta una tarjeta de confirmación legible con proveedor o «sin proveedor», banco/tarjeta, fecha, referencia, todas las líneas, impuestos, retención y total. Si devuelve un aviso de posible duplicado, muéstralo y pide confirmación expresa para continuar.
6. Solo tras la confirmación llama a `kherp_createExpense` con exactamente lo simulado y una Idempotency-Key nueva. Devuelve los números de factura, pago o asiento enlazados.
7. Para anular, localiza primero el gasto y verifica referencia, fecha e importe. Pide confirmación y llama a `kherp_cancelExpense` con la fecha acordada. No anules por separado sus documentos: la operación deshace el conjunto y, si el pago ya estaba anulado, completa la factura.

Si el usuario pide un ingreso de efectivo sin gasto ni cobros pendientes, no uses el circuito de gastos: un ingreso directo puede ser una línea positiva de un depósito.

## Depósitos bancarios

1. Consulta `kherp_listPendingDeposits` para ver los cobros contabilizados en el banco de tránsito que aún no están depositados. Si el usuario no identifica los cobros que entran, muestra cliente, fecha, referencia, documento e importe de los pendientes y pregunta. No los selecciones por antigüedad ni por coincidencia aproximada.
2. Resuelve sociedad, banco de destino de tipo `bank`, fecha y referencia del extracto. `receipts` contiene los `lineId` de los cobros elegidos, no números de documento. Cada cobro entra completo y solo una vez.
3. `lines` admite comisiones descontadas con importe negativo e ingresos directos con importe positivo, cada uno con cuenta y texto. Si el importe del extracto no cuadra con los cobros seleccionados, calcula y muestra la diferencia y pregunta si es una comisión. No inventes la diferencia, la cuenta ni el concepto.
4. Simula siempre con `kherp_simulateDeposit`. Presenta banco, fecha, referencia, cobros, líneas, total de cobros, total de líneas y neto bancario. El neto debe ser positivo. Tras confirmación expresa, graba con `kherp_createDeposit` exactamente lo simulado y una Idempotency-Key nueva.
5. Consulta depósitos con `kherp_listDeposits` y su detalle con `kherp_getDeposit`. Para anular, actúa siempre por `documentId` (el número de documento se repite cada ejercicio), verifica referencia, fecha y neto y pide confirmación antes de `kherp_cancelDeposit`. La anulación devuelve sus cobros a pendientes.
6. Cuando el cliente ha pagado pero el dinero aún no está en el banco, el cobro se contabiliza contra el banco de tránsito; después se incluye en un depósito. En cobros se ofrecen bancos y tránsito, nunca tarjetas; en pagos a proveedores, bancos y tarjetas, nunca tránsito.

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
