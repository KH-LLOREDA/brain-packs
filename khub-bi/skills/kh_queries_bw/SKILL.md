---
name: kh_queries_bw
description: >-
  Cada query de BW replicada: filtros, filas, columnas y la medida de Databricks equivalente. Cargar cuando la pregunta cita una query de BW.
metadata:
  category: data
  agent: null
  display-name: "Queries BW en Databricks"
---

# Queries de BW replicadas

> Generado a partir de la documentación del modelo (descripciones acordadas con KH, metric views y queries de BW validadas). 

Cada query de BW con su metric view, sus filtros y la medida de Databricks de cada fila o columna. Las queries de listado (sin medidas que replicar) se consultan en su vista de cubo (`03_hechos_y_vistas.md`).

Las unidades estimadas (`unidades_estimadas_restringidas`, `unidades_estimadas_restringidas_zmscopa` y `qty_unidades_estimadas`) y la venta neta estimada (`venta_neta_estimada`, `venta_neta_estimada_restringida`, `venta_neta_estimada_abierta`, `venta_neta_estimada_abierta_sin_pedido`, `amt_venta_neta_estimada` y `amt_venta_neta_estimada_abierta`) solo suman materiales cuyo código, sin los ceros de la izquierda, empieza por 5: `TRIM(LEADING '0' FROM material) LIKE '5%'`. Los que empiezan por 3 (como el expositor 305656), por 9 o por cualquier otro dígito quedan fuera: no suman ni unidades ni venta neta. Aunque la medida o la columna Uds. Est. los traiga, hay que quitarlos. El detalle está en la regla 15 de `kh_queries_reglas`.

## mv_cuenta_resultados

### MKT_CUENTA_RES_CP_OPT_DPCT: Marketing Cuenta de Resultados Real y Obj Det PCT

Metric view: `mv_cuenta_resultados`.
Uso: Query principal del grupo. Margen simplificado.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VANO): 2025 → `anio = 2025`
- Meses (variable VINTMES): enero a diciembre → sin filtro
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Organización de ventas (variable VVORGGEN): vacía (todas) → sin filtro
- Marca y submarca (variables P_MARCA, P_SUBMARCA): vacías (todas) → sin filtro
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`
- Tipo de registro ZVRGAR (filtro fijo): ≠ H → `coalesce(tipo_registro, '') <> 'H'`
- Versión (filtro fijo): real (#), previsión (0) y objetivo (1) → `version IN ('#', '000', '001')`
- Año ≥ 2021 (filtro fijo): se cumple con 2025 → sin filtro

Filas o columnas de BW → medida:
- Uds. Est. (medida del metric view, en todas las queries del grupo) → `unidades_estimadas_restringidas`
- Unidades totales (en BW la fila apunta a «Unidades totales (facturadas)»: solo tipo F) → `unidades_facturadas`
- VTA FACTURADA → `venta_facturada`
- Rappel + Cargos → `rappel_cargos`
  - Rappel fuera factura → `rappel_ff_calc`
  - Cargo Aniversario → `cargo_aniversario_restringido`
  - Cargo Aperturas → `cargo_aperturas_restringido`
  - Cargos DPP Cadena → `cargos_dpp_cadena_restringido`
  - Cargo Cartelería/ fo → `cargo_carteleria_restringido`
  - Cargo Publicidad → `cargo_publicidad_restringido`
  - Cargo Exposición → `cargo_exposicion_restringido`
  - Cargo Gama → `cargo_gama_restringido`
  - Cargo gest. central → `cargo_gestion_central_restringido`
  - Cargo gest. pagaré → `cargo_gestion_pagare_restringido`
  - Cargo Introducción → `cargo_introduccion_restringido`
  - Cargo Merchandising → `cargo_merchandising_restringido`
  - Cargo Referenciación → `cargo_referenciacion_restringido`
  - Cargo Roturas no dev → `cargo_roturas_no_dev_restringido`
  - Cargo Distribución → `cargo_distribucion_restringido`
  - Cargo Plataforma → `cargo_plataforma_restringido`
  - Cargos Varios → `cargos_varios_restringido`
  - Incidencias aceptada → `incidencias_aceptadas_restringido`
  - C. ejerc. anteriores → `cargo_ejercicios_anteriores_restringido`
- Promoción Ventas → `promocion_ventas`
  - Merchandising/promot → `merchandising_promot_restringido`
  - Cargo Promo cadena → `cargo_promo_cadena_restringido`
  - Promo Ventas I (Cargo Trade Horizont) → `promo_ventas_trade_horizont_restringida`
  - Promo Ventas (Base) → `promo_ventas_base_restringida`
- Venta Neta → `venta_neta`
- Venta Neta estimada → `venta_neta_estimada` (ZVNETAEST, sin restringir)
- Tasas y Canones → `tasas_canones`
  - Punto verde (componente de la fórmula) → `punto_verde`
  - Etiqueta ecológica (componente de la fórmula) → `etiqueta_ecologica`
  - Scrap comercial (componente de la fórmula) → `scrap_comercial`
- Impuestos → `impuestos`
- Coste Venta (simplificado) → `coste_venta_simplificado`
- Coste Venta CR-CPro → `coste_venta_cr`
- Coste Venta CE-CPro → `coste_venta_ce`
- Margen Bruto → `margen_bruto_simplificado`
- Transporte Total → `transporte_total`
  - Transporte → `transporte`
  - Penalizaciones serv. cliente → `penalizaciones_servicio_cliente`
- Margen Distribución → `margen_distribucion_simplificado`
- Promo Trade → `promo_trade`
  - Promocion Cliente → `promocion_cliente`
  - Promo Estadist. Cliente TRD → `promo_estadistica_cliente_trd`
  - Otros Trade → `otros_trade`
  - Promoción mat.varios → `promocion_mat_varios`
  - Trade (Obsequios) → `obsequios`
- MC sin MKT S/VN → `mc_sin_marketing_simplificado`
- Marketing → `marketing`
- TI Acciones Ciales → `ti_acciones_comerciales`
- Margen Comercial → `margen_comercial_simplificado`
- Margen Cial Bot → `margen_comercial_botella_simplificado`
- % Dto. Fra s/ Tarifa → `pct_dto`
- % Dto. Total s/ Tarifa (CC) → `pct_dto_total`
- % Venta tarifa → `pct_venta_tarifa`
- % Descuentos → `pct_descuentos`
- % DDP Financiero → `pct_ddp_financiero`
- % VTA Facturada → `pct_venta_facturada`
- % Rappel + Cargos → `pct_rappel_cargos`
- % Promoción Ventas → `pct_promocion_ventas`
- % VENTA NETA → `pct_venta_neta`

En la comprobación con BW se desglosa por `version`. Stk. Seg. no está: en BW es una fórmula sobre el transporte y el stock de seguridad del material, y esas tablas no están en este modelo.

### MKT_CUENTA_RESULT_C_P_OPT: Marketing Cuenta de Resultados Real y Obj

Metric view: `mv_cuenta_resultados`.
Uso: Margen bruto con el coste de la venta decidido mes a mes (`margen_bruto`).

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VANO): 2025 → `anio = 2025`
- Meses (variable VINTMES): enero a diciembre → sin filtro
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Cliente (variable VCUST): vacía (todos) → sin filtro
- Organización de ventas (variable VVORGGEN): vacía (todas) → sin filtro
- Marca y submarca (variables P_MARCA, P_SUBMARCA): vacías (todas) → sin filtro
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`
- Versión (filtro fijo): real (#), previsión (0) y objetivo (1) → `version IN ('#', '000', '001')`

Filas o columnas de BW → medida:
- Uds. Est. (medida del metric view, en todas las queries del grupo) → `unidades_estimadas_restringidas`
- Botellas → `botellas`
- Unidades totales (facturadas + sin cargo: tipos F y B) → `unidades_totales`
- Venta tarifa → `venta_tarifa_restringida`
- Descuentos → `descuentos`
- DDP Financiero → `ddp_financiero_restringido`
- VTA FACTURADA → `venta_facturada_restringida`
- Rappel + Cargos → `rappel_cargos`
  - Rappel fuera factura → `rappel_fuera_factura`
  - Cargo Aniversario → `cargo_aniversario`
  - Cargo Aperturas → `cargo_aperturas`
  - Cargos DPP Cadena → `cargos_dpp_cadena`
  - Cargo Cartelería/ fo → `cargo_carteleria`
  - Cargo Publicidad → `cargo_publicidad`
  - Cargo Exposición → `cargo_exposicion`
  - Cargo Gama → `cargo_gama`
  - Cargo gest. central → `cargo_gestion_central`
  - Cargo gest. pagaré → `cargo_gestion_pagare`
  - Cargo Introducción → `cargo_introduccion`
  - Cargo Merchandising → `cargo_merchandising`
  - Cargo Referenciación → `cargo_referenciacion`
  - Cargo Roturas no dev → `cargo_roturas_no_dev`
  - Cargo Distribución → `cargo_distribucion`
  - Cargo Plataforma → `cargo_plataforma`
  - Cargos Varios → `cargos_varios`
  - Incidencias aceptada → `incidencias_aceptadas`
  - C. ejerc. anteriores → `cargo_ejercicios_anteriores`
- Promoción Ventas → `promocion_ventas_restringida`
  - Merchandising/promot → `merchandising_promot`
  - Cargo Promo cadena → `cargo_promo_cadena`
  - Promo Ventas I (Cargo Trade Horizont) → `promo_ventas_trade_horizont`
  - Promo Ventas (Base) → `promo_ventas_base`
- Venta Neta → `venta_neta_restringida`
- Tasas y Canones → `tasas_canones`
  - Punto verde (componente de la fórmula) → `punto_verde`
  - Etiqueta ecológica (componente de la fórmula) → `etiqueta_ecologica`
  - Scrap comercial (componente de la fórmula) → `scrap_comercial`
- Coste Venta → `coste_venta`
- Margen Bruto → `margen_bruto`
- Transporte Total → `transporte_total`
  - Transporte → `transporte`
  - Penalizaciones serv. cliente → `penalizaciones_servicio_cliente`
- Margen Distribución → `margen_distribucion`
- Promo Trade → `promo_trade`
  - Promocion Cliente → `promocion_cliente`
  - Promo Estadist. Cliente TRD → `promo_estadistica_cliente_trd`
  - Otros Trade → `otros_trade`
  - Promoción mat.varios → `promocion_mat_varios`
  - Trade (Obsequios) → `obsequios`
- Marketing → `marketing`
  - Promo Estadist.Cliente MKT → `promo_estadistica_cliente_mkt`
  - Otros MKT → `otros_marketing`
- TI Acciones Ciales → `ti_acciones_comerciales`
- MC sin MKT S/VN → `mc_sin_marketing`

En la comprobación con BW se desglosa por `version`.

### MKT_CUENTA_RES_DPCT_UN: Marketing Cuenta de Resultados UN

Metric view: `mv_cuenta_resultados`.
Uso: Como la anterior, con la versión 10 (OBSOLETA). «Descuentos» = solo ZDESC.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VANO): 2025 → `anio = 2025`
- Meses (variable VINTMES): enero a diciembre → sin filtro
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Organización de ventas (variable VVORGGEN): vacía (todas) → sin filtro
- Marca y submarca (variables P_MARCA, P_SUBMARCA): vacías (todas) → sin filtro
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`
- Versión (filtro fijo): real, previsión, objetivo y 10 (OBSOLETA) → `version IN ('#', '000', '001', '010')`

Filas o columnas de BW → medida:
- Uds. Est. (medida del metric view, en todas las queries del grupo) → `unidades_estimadas_restringidas`
- Unidades totales (facturadas + sin cargo: tipos F y B) → `unidades_totales`
- Venta tarifa → `venta_tarifa_restringida`
- Descuentos → `descuentos`
- VTA FACTURADA → `venta_facturada_restringida`
- Rappel + Cargos → `rappel_cargos`
  - Rappel fuera factura → `rappel_fuera_factura`
  - Cargo Aniversario → `cargo_aniversario`
  - Cargo Aperturas → `cargo_aperturas`
  - Cargos DPP Cadena → `cargos_dpp_cadena`
  - Cargo Cartelería/ fo → `cargo_carteleria`
  - Cargo Publicidad → `cargo_publicidad`
  - Cargo Exposición → `cargo_exposicion`
  - Cargo Gama → `cargo_gama`
  - Cargo gest. central → `cargo_gestion_central`
  - Cargo gest. pagaré → `cargo_gestion_pagare`
  - Cargo Introducción → `cargo_introduccion`
  - Cargo Merchandising → `cargo_merchandising`
  - Cargo Referenciación → `cargo_referenciacion`
  - Cargo Roturas no dev → `cargo_roturas_no_dev`
  - Cargo Distribución → `cargo_distribucion`
  - Cargo Plataforma → `cargo_plataforma`
  - Cargos Varios → `cargos_varios`
  - Incidencias aceptada → `incidencias_aceptadas`
  - C. ejerc. anteriores → `cargo_ejercicios_anteriores`
- Promoción Ventas → `promocion_ventas_restringida`
  - Merchandising/promot → `merchandising_promot`
  - Cargo Promo cadena → `cargo_promo_cadena`
  - Promo Ventas I (Cargo Trade Horizont) → `promo_ventas_trade_horizont`
  - Promo Ventas (Base) → `promo_ventas_base`
- Venta Neta → `venta_neta_restringida`
- Tasas y Canones → `tasas_canones`
  - Punto verde (componente de la fórmula) → `punto_verde`
  - Etiqueta ecológica (componente de la fórmula) → `etiqueta_ecologica`
  - Scrap comercial (componente de la fórmula) → `scrap_comercial`
- Coste Venta → `coste_venta`
- Margen Bruto → `margen_bruto`
- Transporte Total → `transporte_total`
  - Transporte → `transporte`
  - Penalizaciones serv. cliente → `penalizaciones_servicio_cliente`
- Margen Distribución → `margen_distribucion`
- Promo Trade → `promo_trade`
  - Promocion Cliente → `promocion_cliente`
  - Promo Estadist. Cliente TRD → `promo_estadistica_cliente_trd`
  - Otros Trade → `otros_trade`
  - Promoción mat.varios → `promocion_mat_varios`
  - Trade (Obsequios) → `obsequios`
- MC sin MKT S/VN → `mc_sin_marketing`

En la comprobación con BW se desglosa por `version`.

### MKT_CUENTA_RES_PBI: PBI Cuenta de Resultados P&L

Metric view: `mv_cuenta_resultados`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VANO): 2025 → `anio = 2025`
- Meses (variable VINTMES): enero a diciembre → sin filtro
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Organización de ventas (variable VVORGGEN): vacía (todas) → sin filtro
- Marca y submarca (variables P_MARCA, P_SUBMARCA): vacías (todas) → sin filtro
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`
- Tipo de material (filtro fijo): FERT, HAWA o sin asignar → `coalesce(tipo_material, '') IN ('FERT', 'HAWA', '')`
- Tipo de registro ZVRGAR (filtro fijo): ≠ H → `coalesce(tipo_registro, '') <> 'H'`
- Versión (filtro fijo): real (#), previsión (0) y objetivo (1) → `version IN ('#', '000', '001')`

Filas o columnas de BW → medida:
- Uds. Est. (medida del metric view, en todas las queries del grupo) → `unidades_estimadas_restringidas`
- Unidades totales (en BW la fila apunta a «Unidades totales (facturadas)»: solo tipo F) → `unidades_facturadas`
- Venta tarifa → `venta_tarifa_restringida`
- Descuentos (ZDESC + DDP financiero) → `descuentos_total`
- VTA FACTURADA → `venta_facturada_restringida`
- Rappel + Cargos → `rappel_cargos`
  - Rappel fuera factura → `rappel_ff_calc`
  - Cargo Aniversario → `cargo_aniversario`
  - Cargo Aperturas → `cargo_aperturas`
  - Cargos DPP Cadena → `cargos_dpp_cadena`
  - Cargo Cartelería/ fo → `cargo_carteleria`
  - Cargo Publicidad → `cargo_publicidad`
  - Cargo Exposición → `cargo_exposicion`
  - Cargo Gama → `cargo_gama`
  - Cargo gest. central → `cargo_gestion_central`
  - Cargo gest. pagaré → `cargo_gestion_pagare`
  - Cargo Introducción → `cargo_introduccion`
  - Cargo Merchandising → `cargo_merchandising`
  - Cargo Referenciación → `cargo_referenciacion`
  - Cargo Roturas no dev → `cargo_roturas_no_dev`
  - Cargo Distribución → `cargo_distribucion`
  - Cargo Plataforma → `cargo_plataforma`
  - Cargos Varios → `cargos_varios`
  - Incidencias aceptada → `incidencias_aceptadas`
  - C. ejerc. anteriores → `cargo_ejercicios_anteriores`
- Promoción Ventas → `promocion_ventas_restringida`
  - Merchandising/promot → `merchandising_promot`
  - Cargo Promo cadena → `cargo_promo_cadena`
  - Promo Ventas I (Cargo Trade Horizont) → `promo_ventas_trade_horizont`
  - Promo Ventas (Base) → `promo_ventas_base`
- Venta Neta → `venta_neta_restringida`
- Tasas y Canones → `tasas_canones`
  - Punto verde (componente de la fórmula) → `punto_verde`
  - Etiqueta ecológica (componente de la fórmula) → `etiqueta_ecologica`
  - Scrap comercial (componente de la fórmula) → `scrap_comercial`
- Coste Venta → `coste_venta`
- Margen Bruto → `margen_bruto`
- Transporte Total → `transporte_total`
  - Transporte → `transporte`
  - Penalizaciones serv. cliente → `penalizaciones_servicio_cliente`
- Margen Distribución → `margen_distribucion`
- Promo Trade → `promo_trade`
  - Promocion Cliente → `promocion_cliente`
  - Promo Estadist. Cliente TRD → `promo_estadistica_cliente_trd`
  - Otros Trade → `otros_trade`
  - Promoción mat.varios → `promocion_mat_varios`
  - Trade (Obsequios) → `obsequios`
- MC sin MKT S/VN → `mc_sin_marketing`

En la comprobación con BW se desglosa por `version`.

### MKT_CUENTA_RES_PBI_AAMC: PBI Cuenta de Resultados P&L AA Mes cerrado

Metric view: `mv_cuenta_resultados`.
Uso: Año y meses del mes cerrado de ZTABMA. Margen simplificado.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VANOTAB = año de ZTABMA): 2026 (al 05-nov-2026) → `anio = 2026`
- Meses (enero al mes cerrado de ZTABMA): enero a octubre (al 05-nov-2026) → `mes <= 10`
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Organización de ventas (variable VVORGGEN): vacía (todas) → sin filtro
- Marca y submarca (variables P_MARCA, P_SUBMARCA): vacías (todas) → sin filtro
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`
- Tipo de material (filtro fijo): FERT, HAWA o sin asignar → `coalesce(tipo_material, '') IN ('FERT', 'HAWA', '')`
- Tipo de registro ZVRGAR (filtro fijo): ≠ H → `coalesce(tipo_registro, '') <> 'H'`
- Versión (filtro fijo): real (#), previsión (0) y objetivo (1) → `version IN ('#', '000', '001')`

Filas o columnas de BW → medida:
- Uds. Est. (medida del metric view, en todas las queries del grupo) → `unidades_estimadas_restringidas`
- Unidades totales (en BW la fila apunta a «Unidades totales (facturadas)»: solo tipo F) → `unidades_facturadas`
- Venta tarifa → `venta_tarifa_restringida`
- Descuentos → `descuentos_total`
- VTA FACTURADA → `venta_facturada_restringida`
- Rappel + Cargos → `rappel_cargos`
  - Rappel fuera factura → `rappel_ff_calc`
  - Cargo Aniversario → `cargo_aniversario`
  - Cargo Aperturas → `cargo_aperturas`
  - Cargos DPP Cadena → `cargos_dpp_cadena`
  - Cargo Cartelería/ fo → `cargo_carteleria`
  - Cargo Publicidad → `cargo_publicidad`
  - Cargo Exposición → `cargo_exposicion`
  - Cargo Gama → `cargo_gama`
  - Cargo gest. central → `cargo_gestion_central`
  - Cargo gest. pagaré → `cargo_gestion_pagare`
  - Cargo Introducción → `cargo_introduccion`
  - Cargo Merchandising → `cargo_merchandising`
  - Cargo Referenciación → `cargo_referenciacion`
  - Cargo Roturas no dev → `cargo_roturas_no_dev`
  - Cargo Distribución → `cargo_distribucion`
  - Cargo Plataforma → `cargo_plataforma`
  - Cargos Varios → `cargos_varios`
  - Incidencias aceptada → `incidencias_aceptadas`
  - C. ejerc. anteriores → `cargo_ejercicios_anteriores`
- Promoción Ventas → `promocion_ventas_restringida`
  - Merchandising/promot → `merchandising_promot_restringido`
  - Promo Ventas I (Cargo Trade Horizont) → `promo_ventas_trade_horizont_restringida`
- Cargo Promo cadena → `cargo_promo_cadena_restringido`
- Promo Ventas (Base) → `promo_ventas_base_restringida`
- Venta Neta → `venta_neta_restringida`
- Tasas y Canones → `tasas_canones`
  - Punto verde (componente de la fórmula) → `punto_verde`
  - Etiqueta ecológica (componente de la fórmula) → `etiqueta_ecologica`
  - Scrap comercial (componente de la fórmula) → `scrap_comercial`
- Coste Venta → `coste_venta`
- Margen Bruto → `margen_bruto_simplificado`
- Transporte Total → `transporte_total`
  - Transporte → `transporte`
  - Penalizaciones serv. cliente → `penalizaciones_servicio_cliente`
- Margen Distribución → `margen_distribucion_simplificado`
- Unidades sin cargo → `unidades_sin_cargo`
- Promo Trade → `promo_trade`
  - Promocion Cliente → `promocion_cliente`
  - Promo Estadist. Cliente TRD → `promo_estadistica_cliente_trd`
  - Otros Trade → `otros_trade`
  - Promoción mat.varios → `promocion_mat_varios`
  - Trade (Obsequios) → `obsequios`
- MC sin MKT S/VN → `mc_sin_marketing_simplificado`

En la comprobación con BW se desglosa por `version`.

Nota: Se fijan año 2026 y mes ≤ 10 (el mes cerrado al 05-nov-2026) para que la comprobación no cambie al cerrar el mes siguiente; en el día a día la query equivale a `anio = anio_cerrado AND mes <= mes_cerrado`. Son datos de 2026: si llegan correcciones de esos meses, BW y Databricks se mueven a la vez y hay que volver a leer BW.

### MKT_CUENTA_RES_PBI_AAMC_TST: PBI Cuenta de Resultados P&L AA Mes cerrado (copia de test)

Metric view: `mv_cuenta_resultados`.
No se valida contra BW: Es la copia de test de MKT_CUENTA_RES_PBI_AAMC, con las mismas medidas y filtros pero **sin filtro de año**: suma toda la historia de BW (desde antes de 2015) de enero al mes cerrado. En Databricks CO-PA empieza en 2015 y el plan en 2022, así que el total no puede cuadrar. Sus medidas quedan comprobadas con MKT_CUENTA_RES_PBI_AAMC.

### POWER_BI_PYG: Carga Power BI PyG

Metric view: `mv_cuenta_resultados`.
Uso: Margen simplificado. En BW añadía Total Estructura y Margen Explotación; por decisión de KH (17-nov-2026) llega solo hasta Margen comercial.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VANO): 2025 → `anio = 2025`
- Meses (variable VINTMES): enero a diciembre → sin filtro
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Organización de ventas (variable VVORGGEN): vacía (todas) → sin filtro
- Marca y submarca (variables P_MARCA, P_SUBMARCA): vacías (todas) → sin filtro
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`
- Tipo de registro ZVRGAR (filtro fijo): ≠ H → `coalesce(tipo_registro, '') <> 'H'`
- Versión (filtro fijo): real (#), previsión (0) y objetivo (1) → `version IN ('#', '000', '001')`

Filas o columnas de BW → medida:
- Uds. Est. (medida del metric view, en todas las queries del grupo) → `unidades_estimadas_restringidas`
- Unidades totales (en BW la fila apunta a «Unidades totales (facturadas)»: solo tipo F) → `unidades_facturadas`
- Venta tarifa → `venta_tarifa_restringida`
- Descuentos → `descuentos_total`
- VTA FACTURADA → `venta_facturada_restringida`
- Rappel + Cargos → `rappel_cargos`
  - Rappel fuera factura → `rappel_ff_calc`
  - Cargo Aniversario → `cargo_aniversario_restringido`
  - Cargo Aperturas → `cargo_aperturas_restringido`
  - Cargos DPP Cadena → `cargos_dpp_cadena_restringido`
  - Cargo Cartelería/ fo → `cargo_carteleria_restringido`
  - Cargo Publicidad → `cargo_publicidad_restringido`
  - Cargo Exposición → `cargo_exposicion_restringido`
  - Cargo Gama → `cargo_gama_restringido`
  - Cargo gest. central → `cargo_gestion_central_restringido`
  - Cargo gest. pagaré → `cargo_gestion_pagare_restringido`
  - Cargo Introducción → `cargo_introduccion_restringido`
  - Cargo Merchandising → `cargo_merchandising_restringido`
  - Cargo Referenciación → `cargo_referenciacion_restringido`
  - Cargo Roturas no dev → `cargo_roturas_no_dev_restringido`
  - Cargo Distribución → `cargo_distribucion_restringido`
  - Cargo Plataforma → `cargo_plataforma_restringido`
  - Cargos Varios → `cargos_varios_restringido`
  - Incidencias aceptada → `incidencias_aceptadas_restringido`
  - C. ejerc. anteriores → `cargo_ejercicios_anteriores_restringido`
- Promoción Ventas → `promocion_ventas_restringida`
  - Merchandising/promot → `merchandising_promot_restringido`
  - Promo Ventas I (Cargo Trade Horizont) → `promo_ventas_trade_horizont_restringida`
- Cargo Promo cadena → `cargo_promo_cadena_restringido`
- Promo Ventas (Base) → `promo_ventas_base_restringida`
- Venta Neta → `venta_neta_restringida`
- Tasas y Canones → `tasas_canones`
  - Punto verde (componente de la fórmula) → `punto_verde`
  - Etiqueta ecológica (componente de la fórmula) → `etiqueta_ecologica`
  - Scrap comercial (componente de la fórmula) → `scrap_comercial`
- Coste Venta → `coste_venta_simplificado`
- Margen Bruto → `margen_bruto_simplificado`
- Transporte Total → `transporte_total`
  - Transporte → `transporte`
  - Penalizaciones serv. cliente → `penalizaciones_servicio_cliente`
- Margen Distribución → `margen_distribucion_simplificado`
- Unidades sin cargo → `unidades_sin_cargo`
- TI Acciones Ciales → `ti_acciones_comerciales`
- Marketing → `marketing`
- Promo Trade → `promo_trade`
  - Promocion Cliente → `promocion_cliente`
  - Promo Estadist. Cliente TRD → `promo_estadistica_cliente_trd`
  - Otros Trade → `otros_trade`
  - Promoción mat.varios → `promocion_mat_varios`
  - Trade (Obsequios) → `obsequios`
- Margen Comercial → `margen_comercial_simplificado`

En la comprobación con BW se desglosa por `version`.

Nota: No se comprueba la fila «Acciones Comerciales» (estructura propia de la query, sin medida global en BW).

### MKT_CUENTA_RES_PBI_ZMSCOPA: PBI Cuenta de Resultados P&L 3 (MC)

Metric view: `mv_cuenta_resultados`.
Uso: Sobre ZMSCOPA (ZBOKCOPA + altas de plan de ZDSBCOPA) y con sus propias fórmulas (medidas `*_zmscopa`).

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VANO): 2026 → `anio = 2026`
- Meses (variable VINTMES): enero a diciembre → sin filtro
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Organización de ventas (variable VVORGGEN): vacía (todas) → sin filtro
- Marca y submarca (variables P_MARCA, P_SUBMARCA): vacías (todas) → sin filtro
- InfoProvider de la query: ZMSCOPA: ZBOKCOPA y ZDSBCOPA → sin filtro
- Tipo de material (filtro fijo): FERT, HAWA o sin asignar → `coalesce(tipo_material, '') IN ('FERT', 'HAWA', '')`
- Versión (filtro fijo: real, previsión, objetivo y 10): objetivo (la que no cambia en 2026) → `version = '001'`

Filas o columnas de BW → medida:
- Uds. Est. (medida del metric view; en ZMSCOPA, sin los 6 expositores) → `unidades_estimadas_restringidas_zmscopa`
- Unidades totales (en BW la fila apunta a «Unidades totales (facturadas)»: solo tipo F) → `unidades_facturadas`
- Venta tarifa → `venta_tarifa_restringida_zmscopa`
- Descuentos → `descuentos_total`
- VTA FACTURADA → `venta_facturada`
- Rappel + Cargos → `rappel_cargos_zmscopa`
  - Rappel fuera factura → `rappel_fuera_factura`
  - Cargo Aniversario → `cargo_aniversario`
  - Cargo Aperturas → `cargo_aperturas`
  - Cargos DPP Cadena → `cargos_dpp_cadena`
  - Cargo Cartelería/ fo → `cargo_carteleria`
  - Cargo Publicidad → `cargo_publicidad`
  - Cargo Exposición → `cargo_exposicion`
  - Cargo Gama → `cargo_gama`
  - Cargo gest. central → `cargo_gestion_central`
  - Cargo gest. pagaré → `cargo_gestion_pagare`
  - Cargo Introducción → `cargo_introduccion`
  - Cargo Merchandising → `cargo_merchandising`
  - Cargo Referenciación → `cargo_referenciacion`
  - Cargo Roturas no dev → `cargo_roturas_no_dev`
  - Cargo Distribución → `cargo_distribucion`
  - Cargo Plataforma → `cargo_plataforma`
  - Cargos Varios → `cargos_varios`
  - Incidencias aceptada → `incidencias_aceptadas`
  - C. ejerc. anteriores → `cargo_ejercicios_anteriores`
- Promoción Ventas → `promocion_ventas_restringida`
  - Merchandising/promot → `merchandising_promot_restringido`
  - Cargo Promo cadena → `cargo_promo_cadena_restringido`
  - Promo Ventas I (Cargo Trade Horizont) → `promo_ventas_trade_horizont_restringida`
- Promo Ventas (Base) → `promo_ventas_base_restringida`
- Venta Neta → `venta_neta_restringida_zmscopa`
- Tasas y Canones → `tasas_canones`
  - Punto verde (componente de la fórmula) → `punto_verde`
  - Etiqueta ecológica (componente de la fórmula) → `etiqueta_ecologica`
  - Scrap comercial (componente de la fórmula) → `scrap_comercial`
- Coste Venta (simplificado de ZMSCOPA) → `coste_venta_simplificado_zmscopa`
- Margen Bruto → `margen_bruto_old_zmscopa`
- Transporte Total → `transporte_total`
  - Transporte → `transporte`
  - Penalizaciones serv. cliente → `penalizaciones_servicio_cliente`
- Margen Distribución → `margen_distribucion_old_zmscopa`
- Promo Trade → `promo_trade`
  - Promocion Cliente → `promocion_cliente`
  - Promo Estadist. Cliente TRD → `promo_estadistica_cliente_trd`
  - Otros Trade → `otros_trade`
  - Promoción mat.varios → `promocion_mat_varios`
  - Trade (Obsequios) → `obsequios`
- MC sin MKT S/VN → `mc_sin_marketing_old_zmscopa`

En la comprobación con BW se desglosa por `version`.

Nota: Se comprueba el objetivo de 2026, que ya no cambia (real y previsión de 2026 se siguen moviendo).

## mv_ingreso_comercial

### VT_COEF_VNN_OPT2: Ventas Ingreso Cial Bot

Metric view: `mv_ingreso_comercial`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VINTANO): 2026 → `anio = 2026`
- Meses (enero al mes de MESOBLI): enero a septiembre → `mes <= 9`
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Grupo y oficina de vendedores (autorización): vacías (todas) → sin filtro
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`
- Versión (filtro fijo): real (#) → `version = '#'`

Filas o columnas de BW → medida:
- Botellas → `botellas`
- Unid totales → `unidades_totales`
- Unid Bonif → `unidades_bonificadas`
- Venta tarifa → `venta_tarifa`
- Descuentos → `descuentos`
- DDP Financiero → `ddp_financiero`
- VTA FACTURADA → `venta_facturada`
- Cargos → `cargos`
- Promoción Ventas → `promocion_ventas`
- Venta Neta → `venta_neta`
- Car+Rap+PrVtas → `cargos_rappel_promo_ventas`
- Promo Trade → `promo_trade`
- Ingreso Cial → `ingreso_comercial`
- % Dto. → `pct_dto`
- % T. Cargos → `pct_total_cargos`
- % Car+Rap+PrVtas → `pct_car_rap_prvtas`
- Coef Cial → `coef_comercial`
- Ingreso Cial Bot → `ingreso_comercial_botella`
- Venta Neta Ud → `venta_neta_unidad`

Nota: Los porcentajes y precios unitarios se calculan después de sumar, como en BW (no se suman porcentajes).

### VT_COEF_VNN_2: Ventas Ingreso Cial Bot (Detalle)

Metric view: `mv_ingreso_comercial`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VINTANO): 2025 → `anio = 2025`
- Meses (enero al mes de MESOBLI): enero a diciembre → sin filtro
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Grupo y oficina de vendedores (autorización): vacías (todas) → sin filtro
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`
- Versión (filtro fijo): real (#) → `version = '#'`

Filas o columnas de BW → medida:
- Botellas → `botellas`
- Unid totales → `unidades_totales`
- Unid Bonif → `unidades_bonificadas`
- Venta tarifa → `venta_tarifa`
- Descuentos → `descuentos`
- DDP Financiero → `ddp_financiero`
- VTA FACTURADA → `venta_facturada`
- Cargos → `cargos`
- Promoción Ventas → `promocion_ventas`
- Venta Neta → `venta_neta`
- Car+Rap+PrVtas → `cargos_rappel_promo_ventas`
- Promo Trade → `promo_trade`
- Ingreso Cial → `ingreso_comercial`

### VT_COEF_VNN_3: Ventas Ingreso Cial Bot (Detalle unitario)

Metric view: `mv_ingreso_comercial`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VINTANO): 2026 → `anio = 2026`
- Meses (enero al mes de MESOBLI): enero a septiembre → `mes <= 9`
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Grupo y oficina de vendedores (autorización): vacías (todas) → sin filtro
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`
- Versión (filtro fijo): real (#) → `version = '#'`

Filas o columnas de BW → medida:
- Vta Tarifa unit → `venta_tarifa_unidad`
- Vta Fra unitaria → `venta_facturada_unidad`
- Vta Neta s/TRPU → `venta_neta_sin_promo_unidad`
- Vta Neta Total → `venta_neta_unidad`
- % Margen Distribución sobre VN → `pct_margen_distribucion_old`
- % Margen Comercial sin MK sobre VN → `pct_mc_sin_marketing_old`

Nota: Los márgenes usan el coste de la venta decidido mes a mes: se suman los meses y después se divide.

## mv_seguimiento_clientes_pbi

### PBI_SEG_CLI_VNE_Q004: Power BI Cierres (años de la variable «Año actual»)

Metric view: `mv_seguimiento_clientes_pbi`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Organización de ventas (filtro fijo): ES10 → `organizacion_ventas = 'ES10'`
- Año (variable VANOACT «Año actual», exit): 2022 a 2025 (lo que devolvió BW el 05-nov-2026) → `anio BETWEEN 2022 AND 2025`
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`
- Cliente (filtro fijo): sin el 1727 (KH Lloreda Portugal) → `coalesce(cliente, '') <> '0000001727'`
- Grupo de clientes (filtro fijo): sin el 20 (empleados) → `coalesce(grupo_clientes, '') <> '20'`
- Grupo de vendedores (filtro fijo): sin el 413 (Méjico) ni el 419 (Panamá) → `coalesce(grupo_vendedores, '') NOT IN ('413', '419')`

Filas o columnas de BW → medida:
- Venta Neta Real / Prev / Objetivo (fila de cada versión) → `venta_neta`
- Importe Facturado (fila de versión real) → `venta_facturada`

En la comprobación con BW se desglosa por `version`.

### PBI_SEG_CLI_VNE_Q004 (año menor): Power BI Cierres: columnas «Año Ant» hasta el mes actual

Metric view: `mv_seguimiento_clientes_pbi`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Organización de ventas (filtro fijo): ES10 → `organizacion_ventas = 'ES10'`
- Año (variable VANOMENO «Año menor»): 2025 → `anio = 2025`
- Meses (enero al mes actual, VMESACT2B): enero a noviembre (al 05-nov-2026) → `mes <= 11`
- Versión (en la columna): real → `version = '#'`
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`
- Cliente (filtro fijo): sin el 1727 (KH Lloreda Portugal) → `coalesce(cliente, '') <> '0000001727'`
- Grupo de clientes (filtro fijo): sin el 20 (empleados) → `coalesce(grupo_clientes, '') <> '20'`
- Grupo de vendedores (filtro fijo): sin el 413 (Méjico) ni el 419 (Panamá) → `coalesce(grupo_vendedores, '') NOT IN ('413', '419')`

Filas o columnas de BW → medida:
- Importe Facturado Acum Año Ant (venta neta real) → `venta_neta`
- Importe Facturado Acum (venta facturada real) → `venta_facturada`

### PBI_SEG_CLI_VNE_Q005: Power BI Año cerrado

Metric view: `mv_seguimiento_clientes_pbi`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Organización de ventas (filtro fijo): ES10 → `organizacion_ventas = 'ES10'`
- Año (filtro fijo): 2018 a 2021 → `anio BETWEEN 2018 AND 2021`
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`

Filas o columnas de BW → medida:
- Importe Facturado Año ant (año 2020) → `venta_neta_real`
- Importe Facturado (año 2021) → `venta_neta_real`

En la comprobación con BW se desglosa por `anio`.

Nota: Pese al nombre, las columnas «Importe Facturado» de esta query son venta neta real (Venta Neta Real). No se comprueban PREV. ACUM y OBJ. ACUM: dependen de variables de fecha relativas al día de hoy.

### PBI_SEG_CLI_VNE_Q005 (acumulado): Power BI Año cerrado: venta neta acumulada de los meses cerrados

Metric view: `mv_seguimiento_clientes_pbi`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Organización de ventas (filtro fijo): ES10 → `organizacion_ventas = 'ES10'`
- Año (filtro fijo): 2018 a 2021 → `anio BETWEEN 2018 AND 2021`
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`

Filas o columnas de BW → medida:
- Venta Neta acumulada meses cerrados / EST. ACUM → `venta_neta_real`

### PBI_SEG_CLI_VNE_Q002: Power BI Seguimiento Clientes VNE: columnas del año anterior

Metric view: `mv_seguimiento_clientes_pbi`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Organización de ventas (filtro fijo): ES10 → `organizacion_ventas = 'ES10'`
- Mes (filtro fijo): desde enero de 2022 → sin filtro
- Material (filtro fijo): del 500000 al 599999 → `material BETWEEN '000000000000500000' AND '000000000000599999'`
- Año (variable VANOMENO «Año anterior»): 2025 → `anio = 2025`
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`

Filas o columnas de BW → medida:
- Unidades Facturadas. Año Anterior (fila de versión real) → `unidades_facturadas`
- Unidades Prev Año Anterior → `unidades_prevision`
- Unidades Objei Año Anterior → `unidades_objetivo`

En la comprobación con BW se desglosa por `version`.

Nota: Solo se comprueban las columnas del año anterior: las de 2026 (estimado, mes actual, meses abiertos) dependen del día en que se ejecuta la query en BW.

### PBI_SEG_CLI_VNE_Q002 (venta neta): Power BI Seguimiento Clientes VNE: venta neta real del año anterior

Metric view: `mv_seguimiento_clientes_pbi`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Organización de ventas (filtro fijo): ES10 → `organizacion_ventas = 'ES10'`
- Material (filtro fijo): del 500000 al 599999 → `material BETWEEN '000000000000500000' AND '000000000000599999'`
- Año (variable VANOMENO «Año anterior»): 2025 → `anio = 2025`
- Meses (enero al mes actual): enero a noviembre (al 05-nov-2026) → `mes <= 11`
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`

Filas o columnas de BW → medida:
- Importe Facturado Acum Año Ant (venta neta real) → `venta_neta_real`

## mv_seguimiento_clientes_mensual

### VT_SEGUIMIENTO_CLIE_MOPT_VNE: Seguimiento Clientes Mensual VNEst

Metric view: `mv_seguimiento_clientes_mensual`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Año menor y mayor (variables VANOMEN0, VANOMAY0): 2025 y 2026 → `anio IN (2025, 2026)`
- Meses (enero al mes de MESOBLI): enero a septiembre → `mes BETWEEN 1 AND 9`
- Jerarquía de clientes A (variable ZCLI_HIER): raíz (todos los clientes) → sin filtro
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`

Filas o columnas de BW → medida:
- UN FACT. (2025) → `unidades_reales`
- FACT (2025) → `venta_real`
- VTA NETA (2025) → `venta_neta_real`
- OBJ UNIT (2026) → `unidades_objetivo`
- OBJ VENTAS (2026) → `venta_objetivo`
- OBJ VTA NETA (2026) → `venta_neta_objetivo`

En la comprobación con BW se desglosa por `anio`.

Nota: **Diferencia conocida en las columnas de estimado de 2026** (UN EST, FACT EST, VTA NETA EST: 552 unidades, 1.418,71 € y 799,37 €): dos devoluciones ZRE sin entrega (pedidos 1300003970 y 1300003974) que Databricks pone en julio y mayo (fecha VDATU, como el extractor) y BW en el mes de creación. Es de `fct_pedidos_sd`; por eso esas columnas no se comprueban aquí. El resto de meses, igual al céntimo.

### VT_SEGUIMIENTO_CLIENTES_MOPT: Ventas Seguimiento Clientes Mensual

Metric view: `mv_seguimiento_clientes_mensual`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Sociedad (variable V_SOCIEDAD): ES10 → `sociedad = 'ES10'`
- Año menor y mayor (variables VANOMEN0, VANOMAY0): 2025 y 2026 → `anio IN (2025, 2026)`
- Meses (enero al mes de MESOBLI): enero a septiembre → `mes BETWEEN 1 AND 9`
- Jerarquía de clientes A (variable ZCLI_HIER): raíz (todos los clientes) → sin filtro
- InfoProvider de la query: ZBOKCOPA (sin las altas de plan de ZDSBCOPA) → `infoprovider = 'ZBOKCOPA'`

Filas o columnas de BW → medida:
- UN FACT. (2025) → `unidades_reales`
- FACT (2025) → `venta_real`
- OBJ UNIT (2026) → `unidades_objetivo`
- OBJ VENTAS (2026) → `venta_objetivo`

En la comprobación con BW se desglosa por `anio`.

Nota: UN EST y FACT EST (estimado de 2026) no se comprueban, por la misma diferencia conocida de la query anterior.

## mv_transporte

### TRANS04: KPI-Distribución directa

Metric view: `mv_transporte`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VAR001): 2025 (pasado como intervalo 2025-2025) → `anio = 2025`
- Clase de entrega (filtro fijo): sin ZLR ni YNL → `coalesce(clase_entrega, '') NOT IN ('ZLR', 'YNL')`
- Tipo de posición de coste (filtro fijo): Y000, Y001, Y002, Y003, Y200, Y300 o sin asignar → `coalesce(tipo_posicion_coste, '') IN ('Y000', 'Y001', 'Y200', '', 'Y300', 'Y003', 'Y002')`
- Ruta (filtro fijo): sin OI0000 → `coalesce(ruta, '') <> 'OI0000'`
- Punto de expedición (filtro fijo): sin PT10 → `coalesce(punto_expedicion, '') <> 'PT10'`
- Destinatario (filtro fijo): sin los internos (AL_*, 1726, 1727, 3143, 3365) → `destinatario_interno = 'Entregas'`
- Clase de transporte (filtro fijo): sin Y001 ni Y003 → `coalesce(clase_transporte, '') NOT IN ('Y003', 'Y001')`

Filas o columnas de BW → medida:
- Total coste → `coste`
- Coste OL → `coste_operador_logistico`

Nota: En BW la columna «Coste Directo» de esta query no tiene restricción y es igual al total (descuido de BW); aquí `coste_directo` es solo el directo. Kilos y número de entregas tienen diferencias pequeñas explicadas (BW conserva entregas cuyo transporte hoy no está finalizado en SAP): no se comprueban.

### TRANS07: Gastos de transporte en general (gastos y kilos)

Metric view: `mv_transporte`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VAR001): 2025 (pasado como intervalo 2025-2025) → `anio = 2025`
- Meses (variable 0SPL_CYM): vacía (todo el año) → sin filtro

Filas o columnas de BW → medida:
- Val.neto gst.porte (fila Entregas / fila Interno) → `coste`

En la comprobación con BW se desglosa por `destinatario_interno`.

### TRANS07_BO: Gastos de transporte en general (gastos y kilos) BO

Metric view: `mv_transporte`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Meses (variable 0CML12LM: últimos 12 meses sin el actual): nov-2025 a oct-2026 (al 05-nov-2026); se comprueban los meses sin diferencias conocidas → `anio_mes IN ('202511', '202512', '202603', '202606', '202607', '202609', '202610')`

Filas o columnas de BW → medida:
- Coste Total → `coste`
- Coste entregado propio → `coste_directo`
- Coste entregado ajeno → `coste_operador_logistico`
- Total kilos → `kilos`
- Total kilos propios → `kilos_directos`
- Total kilos ajenos → `kilos_operador_logistico`

En la comprobación con BW se desglosa por `anio_mes`.

Nota: Meses que no se comprueban: enero y febrero de 2026 (un coste de 872 € que BW pone en enero y SAP en febrero: error del delta de BW), abril, mayo y agosto (kilos de entregas que BW conserva con el transporte reabierto; mayo además 42 € de una entrega borrada en SAP que BW no anula). En octubre solo el coste.

### TRANS08: Detalle de gastos por agente/transportista/concepto

Metric view: `mv_transporte`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VAR001): 2025 (pasado como intervalo 2025-2025) → `anio = 2025`
- Meses (variable 0SPL_CYM): vacía (todo el año) → sin filtro

Filas o columnas de BW → medida:
- Val.neto gst.porte (fila Entregas / fila Interno, sin el 3365 en internos) → `coste`

En la comprobación con BW se desglosa por `destinatario_interno_trans08`.

### TRANS05: KPI Movimientos (distribución)

Metric view: `mv_transporte`.
No se valida contra BW: Lee el DSO ODS_TRAN con medidas que no están en `fct_transporte` (palets, unidades de picking y unidades completas): sale de `fct_entregas_sd` y se comprueba en su propio metric view, `mv_entregas`.

## mv_costes_co

### ZCO_OM_CCA_Q0001: Costes por Centro de Coste

Metric view: `mv_costes_co`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Ejercicio (variable 0P_FYEAR): 2025 → `ejercicio = 2025`
- Sociedad CO (variable 0P_COAR): ES10 → `sociedad_co = 'ES10'`
- InfoProvider de la query: 0CCA_C11 (solo centros de coste) → `en_0cca_c11 = true`
- Tipo de moneda (filtro fijo): 20: sin plan ni compromisos de órdenes → `solo_moneda_sociedad = false`
- Versión del plan: 0 (previsión) → sin filtro

Filas o columnas de BW → medida:
- Cst.reales (12 meses) → `costes_reales`
- Cst.plan (12 meses) → `costes_plan_prevision`

En la comprobación con BW se desglosa por `periodo`.

### ZCO_OM_CCA_Q0001_1: Costes por Centro de Coste (Plan/Objetivo)

Metric view: `mv_costes_co`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Ejercicio (variable 0P_FYEAR): 2025 → `ejercicio = 2025`
- Sociedad CO (variable 0P_COAR): ES10 → `sociedad_co = 'ES10'`
- Tipo de moneda (filtro fijo): 20: sin plan ni compromisos de órdenes → `solo_moneda_sociedad = false`
- Versión del plan (variable VERSION): 1 (objetivo) → sin filtro

Filas o columnas de BW → medida:
- Cst.reales (12 meses) → `costes_reales`
- Cst.plan (12 meses) → `costes_plan_objetivo`

### PBI_OM_CCA_Q0001: PBI Costes por Centro de Coste

Metric view: `mv_costes_co`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Ejercicio (variable 0P_FYEAR): 2025 → `ejercicio = 2025`
- Periodo (en la columna): enero → `periodo = 1`
- Tipo de moneda (filtro fijo): 20: sin plan ni compromisos de órdenes → `solo_moneda_sociedad = false`
- Versión del plan (variable VERSION): 0 (previsión) → sin filtro

Filas o columnas de BW → medida:
- Costes reales → `costes_reales`
- Costes plan → `costes_plan_prevision`

### ZMKT_COSTES2: Costes Marketing x Orden

Metric view: `mv_costes_co`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Ejercicio (variable 0P_FYEAR): 2025 → `ejercicio = 2025`
- Órdenes (filtro fijo): jerarquía MARKETING → `jerarquia_orden = 'MARKETING'`
- Clase de coste (filtro fijo): sin 640000 a 649999 → `clase_coste NOT BETWEEN '0000640000' AND '0000649999'`
- Tipo de moneda (filtro fijo): 10 (todas las filas) → sin filtro
- Versión del plan (variable VERSION): 0 (previsión) → sin filtro

Filas o columnas de BW → medida:
- Cst.reales (12 meses) → `costes_reales`
- Cst.plan (12 meses) → `costes_plan_prevision`

### ZMKT_COSTES3: Costes Marketing x CECO

Metric view: `mv_costes_co`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Ejercicio (variable 0P_FYEAR): 2025 → `ejercicio = 2025`
- Centros de coste (filtro fijo, nodos de la jerarquía ES10JE_KH_ES10): 40301 Consumer Marketing, 70008 Comunicación, 70004 Prospección Internac. → `centro_coste IN ('0000040301', '0000070008', '0000070004')`
- Clase de coste (filtro fijo): sin 640000 a 649999 → `clase_coste NOT BETWEEN '0000640000' AND '0000649999'`
- Tipo de moneda (filtro fijo): 10 (todas las filas) → sin filtro
- Versión del plan (variable VERSION): 0 (previsión) → sin filtro

Filas o columnas de BW → medida:
- Cst.reales (12 meses) → `costes_reales`
- Cst.plan (12 meses) → `costes_plan_prevision`

Nota: Cada nodo de la jerarquía de BW tiene un solo centro de coste, con el mismo número.

### ZTRD_COSTES2: Costes Trade x Orden (Jerarquía)

Metric view: `mv_costes_co`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Ejercicio (variable 0P_FYEAR): 2025 → `ejercicio = 2025`
- Órdenes (filtro fijo): nodo TRADE de la jerarquía MKT-TRD → `jerarquia_orden = 'TRADE'`
- Clase de coste (filtro fijo): sin 640000 a 649999 → `clase_coste NOT BETWEEN '0000640000' AND '0000649999'`
- Tipo de moneda (filtro fijo): 10 (todas las filas) → sin filtro
- Versión del plan (variable VERSION): 0 (previsión) → sin filtro

Filas o columnas de BW → medida:
- Cst.reales (12 meses) → `costes_reales`
- Cst.plan (12 meses) → `costes_plan_prevision`

### ZTRD_COSTES3: Costes Trade x Orden (multicubo ZCOOMPA2 = 0COOM_C02)

Metric view: `mv_costes_co`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Ejercicio (variable 0P_FYEAR): 2025 → `ejercicio = 2025`
- Órdenes (filtro fijo): nodo TRADE de la jerarquía MKT-TRD → `jerarquia_orden = 'TRADE'`
- Clase de coste (filtro fijo): sin 640000 a 649999 → `clase_coste NOT BETWEEN '0000640000' AND '0000649999'`
- Tipo de moneda (filtro fijo): 10 (todas las filas) → sin filtro
- Tipo de objeto interlocutor (filtro fijo): sin 0COR (órdenes) → `coalesce(tipo_objeto_interlocutor, '') <> '0COR'`
- Versión del plan (variable VERSION): 0 (previsión) → sin filtro

Filas o columnas de BW → medida:
- Cst.reales (12 meses; sin exigir documento CO) → `costes_reales_sin_documento`
- Cst.plan (12 meses) → `costes_plan_prevision`

Nota: ZCOOMPA2 es 0COOM_C02 más una parte (ZCOIMOR) que no aporta medidas: se lee el mismo origen que las demás.

## mv_precios_material

### BO_EP_MAT: EVOLUCION PRECIOS. MAT y Peso Std

Metric view: `mv_precios_material`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Mes (variable 0PCALMON, formato MMAAAA): 092025 → `ejercicio = 2025 AND periodo = 9`
- Sociedad (filtro fijo): ES10 → `sociedad = 'ES10'`
- Tipo de moneda (filtro fijo): 10 → sin filtro
- Material (variable de la query; vacía = todos): 6 materiales de prueba → `material IN ('000000000000100123', '000000000000100182', '000000000000305505', '000000000000503371', '000000000000503449', '000000000000503453')`

Filas o columnas de BW → medida:
- STD PLAN Base 100 (precio real / precio estándar) → `std_plan_base_100`

En la comprobación con BW se desglosa por `material`.

Nota: Comprobados con SQL los 151 materiales con valor de septiembre de 2025 (los 7 restantes salen 0 en BW: sin entradas ZU); aquí se repiten 6.

### BO_LEX_MAT: Costes MAT y Peso Std

Metric view: `mv_precios_material`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Mes (variable 0PCALMON, formato MMAAAA): 092025 → `ejercicio = 2025 AND periodo = 9`
- Sociedad (filtro fijo): ES10 → `sociedad = 'ES10'`
- Tipo de moneda (filtro fijo): 10 → sin filtro
- Material (variable de la query; vacía = todos): 6 materiales de prueba → `material IN ('000000000000100123', '000000000000100182', '000000000000305505', '000000000000503371', '000000000000503449', '000000000000503453')`

Filas o columnas de BW → medida:
- STD PLAN Base 100 (precio real / precio estándar) → `std_plan_base_100`

En la comprobación con BW se desglosa por `material`.

Nota: Comprobados con SQL los 151 materiales con valor de septiembre de 2025 (los 7 restantes salen 0 en BW: sin entradas ZU); aquí se repiten 6. BO_LEX_MAT devuelve exactamente lo mismo que BO_EP_MAT.

### ZMM_PIP_Q001: Materiales: PIP por meses (ZMMPREC)

Metric view: `mv_precios_material`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Mes (variable 0PCALMON; la query enseña los 12 meses hasta él): 092025 (columna SEP 2025) → `ejercicio = 2025 AND periodo = 9`
- Material (variable ZMATXMAT, exit; vacía = todos): 6 materiales de prueba → `material IN ('000000000000100087', '000000000000100088', '000000000000300926', '000000000000300927', '000000000000800082', '000000000000800086')`

Filas o columnas de BW → medida:
- Precio de material → `precio_material`

En la comprobación con BW se desglosa por `material`.

Nota: Precio por 1.000 unidades (base del precio de KH). BW devuelve 9.154 materiales con precio en septiembre de 2025.

## mv_pedidos

### VT_MOTIVO_RECHAZO: Ventas Motivo de Rechazo

Metric view: `mv_pedidos`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VINTANO): 2025 → `anio = 2025`
- Meses (variable VINTMES): vacía (todo el año) → sin filtro
- Organización de ventas (variable 0SALEORG): ES10 → `organizacion_ventas = 'ES10'`
- Cliente (filtro fijo, jerarquía A): sin el 1727 de ES10/10/10 (KH Portugal) → `NOT (organizacion_ventas = 'ES10' AND canal_distribucion = '10' AND sector = '10' AND cliente_area_ventas = '0000001727')`

Filas o columnas de BW → medida:
- Unidades de reparto anulado → `unidades_rechazadas`
- Importe de reparto anulado → `importe_rechazado`

En la comprobación con BW se desglosa por `mes`.

### MK_CIERRE_UNIDAD_PRESU: Cierre de unidades frente a presupuesto

Metric view: `mv_pedidos`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Años (variables VANOMAY0 y VANOMEN0): 2025 (año mayor) y 2024 (año menor) → `anio IN (2024, 2025)`
- Mes (variable VMES): 12 (la query enseña todos los meses) → sin filtro

Filas o columnas de BW → medida:
- UN (año menor) / UN FACT (año mayor) → `unidades_facturadas`
- UN PPTO (año mayor, versión 0): no se compara, ver nota → `unidades_presupuesto`

En la comprobación con BW se desglosa por `anio_mes`.

Nota: Se usan años cerrados (2025 frente a 2024) para que la cifra no se mueva. **Septiembre de 2024 no se compara:** BW tiene 23.400 unidades más, la factura 3100233996 del pedido 1000253905, cuya entrega (2000285456) se borró en SAP después de facturarla; `fct_pedidos_sd` llega a las facturas a través de la entrega y la pierde (es el único caso desde 2018; pendiente de decidir si se corrige).

**«UN PPTO» no se compara:** BW lo lee del cubo ZKCOPA02, que tiene el mismo plan cargado varias veces sin borrar las peticiones anteriores (enero de 2026: 4 veces 2.568.672 y 2 veces 2.404.366 = 14.754.808, unas 6 veces el plan real). Error de BW: aquí `unidades_presupuesto` es el plan de la versión 000 de ZBOKCOPA una sola vez.

### PED_DIA_Q002: Pedidos diarios último mes

Metric view: `mv_pedidos`.
No se valida contra BW: Lee el cubo ZISDCOMD (foto diaria de ISDCOMERC) con la fecha de creación = hoy (exit de SAP): la cifra cambia cada día y no hay una foto fija con la que comparar. Sus medidas (unidades e importes de pedido, entrega, factura y anulación) son las de este metric view, que ya se comprueban con las otras dos queries.

## mv_produccion

### ZQRY_ZBWRESPBI: Query órdenes de producción PBI

Metric view: `mv_produccion`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Año (variable VANO): 2025 → `anio = 2025`
- Meses (variable VINTMES): vacía (todo el año) → sin filtro
- Orden (variable V_ORDPROD): vacía (todas) → sin filtro
- Responsable de producción (filtro fijo): DP → `responsable_produccion = 'DP'`
- Órdenes con error de BW (no es un filtro de la query): sin 1049167 ni 1049323 → `orden NOT IN ('000001049167', '000001049323')`

Filas o columnas de BW → medida:
- Cantidad necesaria → `cantidad_necesaria`
- Cantidad de toma → `cantidad_tomada`
- Ctd. en UME → `cantidad_entrada`
- Cantidad de entrega → `cantidad_entregada`
- Cantidad Base → `cantidad_base`

Nota: Totales de BW (2025, DP): necesaria 40.563.622,392; toma 32.585.445,545; UME 24.483.935,544; entrega 23.829.650,445; base 21.397.965,049. Las cifras de la celda son esas menos las dos órdenes excluidas, en las que BW tiene posiciones de reserva repetidas (la imagen anterior de la posición tras un cambio en SAP, que el delta no anuló): en la 1049167 el componente 100111 dos veces (726,32) y en la 1049323 los componentes 100195, 100251 y 100419 dos veces. Databricks tiene lo que hay hoy en SAP (RESB). Con todas las órdenes, toma, entrega y base cuadran igual; necesaria y UME salen 171.787,21 y 1.598,57 por debajo de BW.

## mv_precios_componente

### ZQRY_COSTES_MATERIAL_2: Precios material por conceptos (todos los materiales)

Metric view: `mv_precios_componente`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Periodo (variable 0I_FPER, intervalo): 009.2025 → `ejercicio = 2025 AND periodo = 9`
- Material (variable 0S_MAT): vacía (todos) → sin filtro
- Material con error de BW (no es un filtro de la query): sin el 503031 → `material <> '000000000000503031'`

Filas o columnas de BW → medida:
- Precio estándar → `precio_estandar`
- Pip → `pip`
- Real (suma de los componentes) → `precio_real`

Nota: Se compara la suma de todas las celdas material × componente (16.611 en BW, 791 materiales). **El 503031 no se compara:** en SAP no tiene periodos del ledger de materiales de agosto a diciembre de 2025 (CKMLPP / CKMLPRKEPH) y BW enseña en septiembre el precio de julio (729,57 estándar, 785,08 Pip); aquí sale vacío. Es el único material con esa diferencia; pendiente de decidir si se replica ese arrastre del último precio.

### ZQRY_COSTES_MATERIAL_2: Precios material por conceptos (4 materiales, suma de sus componentes)

Metric view: `mv_precios_componente`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Periodo (variable 0I_FPER, intervalo): 009.2025 → `ejercicio = 2025 AND periodo = 9`
- Material (variable 0S_MAT): 4 materiales de prueba → `material IN ('000000000000503241', '000000000000503389', '000000000000503409', '000000000000503418')`

Filas o columnas de BW → medida:
- Precio estándar → `precio_estandar`
- Pip → `pip`
- Real (suma de los componentes) → `precio_real`

En la comprobación con BW se desglosa por `material`.

## mv_entregas

### TRANS05: KPI Movimientos (distribución)

Metric view: `mv_entregas`.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Fecha de fin de transporte (variable VAR300): 01.01.2025 - 31.12.2025 → `anio_fin_transporte = 2025`
- Clase de transporte (filtro fijo): sin # (sin transporte), Y001 ni Y003 → `coalesce(clase_transporte, '') NOT IN ('', 'Y001', 'Y003')`
- Clase de entrega (filtro fijo): sin ZLR ni LB → `coalesce(clase_entrega, '') NOT IN ('ZLR', 'LB')`
- Status de salida de mercancías (filtro fijo): C → `status_salida_mercancia = 'C'`
- Ruta (filtro fijo): sin OI0000 → `coalesce(ruta, '') <> 'OI0000'`
- Punto de expedición (filtro fijo): sin ES13 → `coalesce(punto_expedicion, '') <> 'ES13'`
- Destinatario (filtro fijo): sin AL_WM01, AL_ES10, AL_ES19, AL_ES00, AL_ES13, AL_ES15, 1726, 1727, 3143 → `destinatario_interno = 'Entregas'`
- Meses comprobados (no es un filtro de la query): julio, agosto y noviembre → `mes IN (7, 8, 11)`

Filas o columnas de BW → medida:
- Kgs Directos → `kilos_directos`
- Kgs Oper.Log. → `kilos_operador_logistico`
- Total Kgs distribución → `kilos`
- Total unidades → `unidades`

En la comprobación con BW se desglosa por `mes`.

Nota: Kilos y unidades cuadran exactos en julio, agosto y noviembre. En los otros meses hay diferencias pequeñas (menos del 0,1 %; el año: kilos −2.859, unidades −2.397) sin analizar todavía. **No se comprueban unidades p/picking, p/completo ni palets:** se calculan con la función de KH Z_PICKING_SI_NO y los datos de paletización de hoy, y BW guarda lo que salía el día de la carga; la suma picking + completo cuadra en julio (2.236.097), el reparto no.

## mv_evolucion_stock

### DS_EVSTOCK_001: Evolución Stocks PBI, por semana

Metric view: `mv_evolucion_stock`.
Uso: Vista por defecto de la query: semanas en columnas (de la actual a +26) y las 23 columnas visibles en filas.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Semana (V_SEMACT .. V_SEMACT + 26, filtro de la query): 46.2026 a 19.2027 → `semanas_desde_hoy BETWEEN 0 AND 26`
- Tipo de material (filtro fijo): FERT, HAWA → `tipo_material IN ('FERT', 'HAWA')`
- Marca (filtro fijo): sin Ex-KH-Vitro, KH-Detergente, KH Hornos, Packs, Históricos, Resto, KH-Insecticida ni Nuevos productos → `marca NOT IN ('00004', '00005', '00007', '00008', '00009', '00010', '00011', '00012')`
- Material (filtro fijo): distinto de # → `coalesce(material, '') <> ''`
- Marca, submarca, grupo de artículos, material peligroso y material (variables de autorización): vacías (todas) → sin filtro

Filas o columnas de BW → medida:
- Limite → `limite`
- Previsiones → `previsiones`
- Previsiones (PAL) → `previsiones_pal`
- Ventas → `ventas`
- Ventas (PAL) → `ventas_pal`
- Fabricación → `fabricacion`
- Fabricación (PAL) → `fabricacion_pal`
- Stock → `stock`
- Stock (PAL) → `stock_wm01_pal`
- Stock Seg → `stock_seguridad`
- Stock Inicial → `stock_inicial`
- Stock Inicial (PAL) → `stock_inicial_pal`
- Stock Disp → `stock_disp`
- Movimientos → `movimientos`
- Stock Disp (PAL) → `stock_disp_pal`
- Stock Disp (PAL) → `stock_disp_sem_act_pal`
- Stock Act → `stock_act`
- Stock (PAL) → `stock_pal`
- Stock Seg (PAL) → `stock_seguridad_pal`

En la comprobación con BW se desglosa por `semana`.

Nota: **Comparación informativa (no cuenta como fallo).** La foto de BW es del 12-nov-2026 a las 13:54 (ZMD04 cargada a las 13:35) y la nuestra es la de la carga nocturna; además, la MD04 cambia cada día. Por eso las cifras no pueden cuadrar exactas y la celda enseña la diferencia y su % en la columna `estado`, sin marcarla como error.

**La lógica sí está comprobada exacta:** el 12-nov se leyó por RFC la propia foto de ZMD04 de BW (/BIC/AZMD042, carga de las 13:35) y, aplicándole las fórmulas de este metric view, salieron EXACTAS las 27 semanas de previsiones, ventas, fabricación, stock de seguridad, stock inicial y stock disponible de la query.

**Diferencias que no son de hora:**
- **Descuido de BW en el aDSO ZMD04:** su clave es solo material + centro + fecha + elemento de referencia (Z_MRPELM); si varias líneas de la MD04 coinciden, BW guarda la última y pierde el resto (p. ej. varias necesidades secundarias del mismo padre el mismo día). Aquí están todas, como en la MD04 de SAP. Afecta sobre todo a componentes, que esta query no enseña.
- **Stock Act:** BW da 0,63 M unidades más por un error de su cubo 0IC_C03 (los puntos de referencia de stock quedaron mal al rehacer el cubo en 2021: materiales antiguos con stock en BW y 0 en SAP, y stocks negativos). Aquí es el stock valorado de SAP; se comprueba exacto contra MBEW en la sección final. Las columnas que BW enseña con el signo cambiado (stock inicial, de seguridad y disponible) se comparan con el signo de SAP. «Stock» y «Stock (PAL)» salen 0, como en BW: son el stock de la semana anterior, que el filtro de semanas deja fuera.

### DS_EVSTOCK_001: Evolución Stocks PBI, resultado total

Metric view: `mv_evolucion_stock`.
Uso: Fila de totales de la query. Las cuatro columnas acumuladas (Stock Material, Stock Total y sus versiones en palets) se comparan aquí: el total de BW es el acumulado de la última semana, que es igual a la suma de todas las semanas.

Filtros de la query (valor de la prueba → cómo se escribe en Databricks):
- Semana (V_SEMACT .. V_SEMACT + 26, filtro de la query): 46.2026 a 19.2027 → `semanas_desde_hoy BETWEEN 0 AND 26`
- Tipo de material (filtro fijo): FERT, HAWA → `tipo_material IN ('FERT', 'HAWA')`
- Marca (filtro fijo): sin Ex-KH-Vitro, KH-Detergente, KH Hornos, Packs, Históricos, Resto, KH-Insecticida ni Nuevos productos → `marca NOT IN ('00004', '00005', '00007', '00008', '00009', '00010', '00011', '00012')`
- Material (filtro fijo): distinto de # → `coalesce(material, '') <> ''`
- Marca, submarca, grupo de artículos, material peligroso y material (variables de autorización): vacías (todas) → sin filtro

Filas o columnas de BW → medida:
- Previsiones → `previsiones`
- Previsiones (PAL) → `previsiones_pal`
- Ventas → `ventas`
- Ventas (PAL) → `ventas_pal`
- Fabricación → `fabricacion`
- Fabricación (PAL) → `fabricacion_pal`
- Stock → `stock`
- Stock (PAL) → `stock_wm01_pal`
- Stock Seg → `stock_seguridad`
- Stock Inicial → `stock_inicial`
- Stock Inicial (PAL) → `stock_inicial_pal`
- Stock Disp → `stock_disp`
- Movimientos → `movimientos`
- Stock Disp (PAL) → `stock_disp_pal`
- Stock Disp (PAL) → `stock_disp_sem_act_pal`
- Stock Act → `stock_act`
- Stock (PAL) → `stock_pal`
- Stock Seg (PAL) → `stock_seguridad_pal`
- Stock Material → `stock_material`
- Stock Total → `stock_total`
- Stock Material Total (PAL) → `stock_material_total_pal`
- Stock Total (PAL) → `stock_total_pal`

Nota: **Comparación informativa (no cuenta como fallo).** La foto de BW es del 12-nov-2026 a las 13:54 (ZMD04 cargada a las 13:35) y la nuestra es la de la carga nocturna; además, la MD04 cambia cada día. Por eso las cifras no pueden cuadrar exactas y la celda enseña la diferencia y su % en la columna `estado`, sin marcarla como error.

**La lógica sí está comprobada exacta:** el 12-nov se leyó por RFC la propia foto de ZMD04 de BW (/BIC/AZMD042, carga de las 13:35) y, aplicándole las fórmulas de este metric view, salieron EXACTAS las 27 semanas de previsiones, ventas, fabricación, stock de seguridad, stock inicial y stock disponible de la query.

**Diferencias que no son de hora:**
- **Descuido de BW en el aDSO ZMD04:** su clave es solo material + centro + fecha + elemento de referencia (Z_MRPELM); si varias líneas de la MD04 coinciden, BW guarda la última y pierde el resto (p. ej. varias necesidades secundarias del mismo padre el mismo día). Aquí están todas, como en la MD04 de SAP. Afecta sobre todo a componentes, que esta query no enseña.
- **Stock Act:** BW da 0,63 M unidades más por un error de su cubo 0IC_C03 (los puntos de referencia de stock quedaron mal al rehacer el cubo en 2021: materiales antiguos con stock en BW y 0 en SAP, y stocks negativos). Aquí es el stock valorado de SAP; se comprueba exacto contra MBEW en la sección final.
