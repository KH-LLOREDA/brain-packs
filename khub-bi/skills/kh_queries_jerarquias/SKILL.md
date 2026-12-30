---
name: kh_queries_jerarquias
description: >-
  Jerarquías de cliente, producto, organización, tiempo, costes y de la cuenta de resultados. Cargar cuando la pregunta agrupa o navega una jerarquía.
metadata:
  category: data
  agent: null
  display-name: "Jerarquías KH"
---

# Jerarquías

> Generado a partir de la documentación del modelo (descripciones acordadas con KH, metric views y queries de BW validadas). 

## Jerarquías de dimensiones

### Cliente (jerarquía de clientes A de SAP)
Tabla `dim_cliente_area_ventas` (una fila por cliente, organización de ventas, canal y sector). Niveles, de arriba abajo:
nivel 1 → nivel 2 → nivel 3 → cliente. El texto de cada nivel es el nombre del cliente de ese código en `dim_cliente.nam_cliente`.
  - `id_cliente_superior`: Cliente superior Clave. Padre directo en la jerarquía de clientes A vigente. Origen: SAP KNVH.HKUNNR.
  - `id_cliente_nivel_1`: Cliente nivel 1 Clave. Raíz de la jerarquía de clientes A. Origen: jerarquía SAP KNVH, regla de BW (ZCUSTLV1).
  - `id_cliente_nivel_2`: Cliente nivel 2 Clave. Nivel 2 de la jerarquía de clientes A. Origen: jerarquía SAP KNVH, regla de BW (ZCUSTLV2).
  - `id_cliente_nivel_3`: Cliente nivel 3 Clave. Nivel 3 de la jerarquía de clientes A. Origen: jerarquía SAP KNVH, regla de BW (ZCUSTLV3).
  - `ref_titulo`: Central de compras. Según el nivel 1 de la jerarquía de clientes. Origen: regla de BW (ZTITULO).
  - `id_canal_cliente`: Canal de cliente Clave. Del fichero manual de BW; vacío si el cliente no está, como en BW. Origen: fichero bw_pcust_sales.csv (BW ZCANAL).

### Cliente (jerarquía plan)
Agrupación de clientes propia de KH para el plan (jerarquía JERARQUIA PLAN de 0CUST_SALES en BW, manual, la mantiene KH).
Está en la misma tabla `dim_cliente_area_ventas`. Funciona como la jerarquía estándar, con 4 niveles, de arriba abajo:
nivel 1 → nivel 2 → nivel 3 → nivel 4 (cliente).
- El nivel 1 es la agrupación (cadena o grupo: GRUPO EROSKI, EL CORTE INGLES, Internacional…), así que da poca información por sí solo.
- El nivel 4 es el nivel máximo y es el mismo dato que el campo cliente (`id_cliente`, texto en `dim_cliente.nam_cliente`); no tiene columna propia.
- Si la rama es más corta, el cliente ocupa su propio nivel antes (puede aparecer ya en el nivel 2 o 3).
- Vacío si el cliente no está en la jerarquía plan (más o menos la mitad de las filas).
  - `id_cliente_plan_padre`: Padre en la jerarquía plan. Cliente del que cuelga; vacío si cuelga de la raíz o no está en la jerarquía.
  - `id_cliente_plan_nivel_1` / `nam_cliente_plan_nivel_1`: Jerarquía plan nivel 1 Clave / Texto. Agrupación (primer nivel bajo la raíz).
  - `id_cliente_plan_nivel_2` / `nam_cliente_plan_nivel_2`: Jerarquía plan nivel 2 Clave / Texto.
  - `id_cliente_plan_nivel_3` / `nam_cliente_plan_nivel_3`: Jerarquía plan nivel 3 Clave / Texto.
  - Nivel 4: `id_cliente` (el cliente).

### Producto
Tabla `dim_material`. Niveles: marca → submarca → variedad → material.
  - `id_material`: Material Clave. Código de material (18 caracteres, con ceros a la izquierda). Clave de la tabla; cruza con todos los hechos que llevan material. Origen: SAP MARA.MATNR (BW 0MATERIAL).
  - `des_material`: Material Texto. Nombre del material en castellano. Origen: SAP MAKT.MAKTX (idioma S).
  - `id_jerarquia_productos`: Jerarquía de producto Clave. Jerarquía completa: marca (5 primeros caracteres) + submarca (10) + variedad (18). Origen: SAP MARA.PRDHA (BW 0PROD_HIER).
  - `id_marca`: Marca Clave. 5 primeros caracteres de la jerarquía de producto. Texto en des_marca. Origen: SAP MARA.PRDHA, regla de BW (YCOPAPH1).
  - `id_submarca`: Submarca Clave. 10 primeros caracteres de la jerarquía. Si el material solo tiene marca, vale la marca (como en BW). Texto en des_submarca. Origen: SAP MARA.PRDHA, regla de BW (YCOPAPH2).
  - `id_variedad`: Variedad Clave. Jerarquía completa. Si es más corta, vale la submarca o la marca (como en BW). Texto en des_variedad. Origen: SAP MARA.PRDHA, regla de BW (YCOPAPH3).
  - `des_marca`: Marca Texto. Nombre de la marca. Origen: SAP T179T.VTEXT del código id_marca (BW YCOPAPH1).
  - `des_submarca`: Submarca Texto. Nombre de la submarca. Origen: SAP T179T.VTEXT del código id_submarca (BW YCOPAPH2).
  - `des_variedad`: Variedad Texto. Nombre de la variedad. Origen: SAP T179T.VTEXT del código id_variedad (BW YCOPAPH3).
  - `des_submarca_reporting`: Presubmarca Texto. ESSENTIALS o el texto de la variedad. Origen: ZPR_SUBMARCA y SAP T179T.
- En los hechos de CO-PA la jerarquía es la de la línea (`ref_marca`, `ref_submarca`, `ref_variedad`), que puede no
  coincidir con la actual del maestro. Sus textos están en las vistas de cubo (`des_marca`, `des_submarca`,
  `des_variedad`) y en las metric views (`marca_texto`, `submarca_texto`, `variedad_texto`). No existen
  `ref_jerarquia_1`, `des_jerarquia_1` ni `jerarquia_1_texto`.
- Agrupaciones del material: `typ_material` / `des_tipo_material`, `gru_articulos` / `des_grupo_articulos`,
  `gru_articulos_externo` (familia comercial). Grupos de materiales 1 a 5 en `dim_material_area_ventas`; grupos de
  logística 1 a 3 en `dim_material_logistica`.

### Organización comercial
`dim_org_ventas` (clave organización de ventas + canal + sector), con `des_organizacion_ventas`, `des_canal_distribucion` y `des_sector`.
Organización de ventas → canal de distribución → sector. Por debajo, en `dim_cliente_area_ventas`: oficina de ventas
(`id_oficina_ventas` / `des_oficina_ventas`) y grupo de vendedores (`id_grupo_vendedores` / `des_grupo_vendedores`).
El grupo de vendedores mezcla vendedores nacionales y países de exportación: el texto es el vendedor en nacional y el
país en exportación. Para quedarse solo con los países, filtra el segmento a exportación. Las unidades estimadas y la
venta neta estimada no usan ese segmento: su segmento es la columna **Segmento estimado** (`ref_segmento_estimado`) de «Cuenta de resultados» (ver `kh_queries_reglas`).
Las unidades estimadas y la venta neta estimada solo suman materiales cuyo código, sin los ceros de la izquierda, empieza por 5. Los que empiezan por 3 (como el expositor 305656), por 9 o por cualquier otro dígito quedan fuera: no suman ni unidades ni venta neta. El detalle está en la regla 15 de `kh_queries_reglas`.

### Tiempo
Tabla `dim_tiempo` (clave `dte_fecha`):
  - `dte_fecha`: Fecha. Clave de la tabla (BW 0CALDAY).
  - `num_anio`: Año. Año natural de la fecha.
  - `num_trimestre`: Trimestre. 1 a 4.
  - `num_mes`: Mes. 1 a 12.
  - `num_dia`: Día del mes. Día del mes de la fecha (1 a 31).
  - `ref_anio_mes`: Año mes. AAAAMM (BW 0CALMONTH).
  - `ref_anio_trimestre`: Año trimestre. AAAAT (BW 0CALQUARTER).
  - `num_semana_iso`: Semana ISO. Número de semana del año según la norma ISO (la semana empieza en lunes).
  - `num_anio_iso`: Año ISO. Año de la semana ISO (el del jueves de esa semana).
  - `ref_anio_semana`: Año semana. Año ISO y semana, AAAASS (BW 0CALWEEK).
  - `des_semana_anio`: Semana año Texto. SS.AAAA (por ejemplo, 01.2025), como el texto de 0CALWEEK en BW.
  - `num_dia_semana`: Día de la semana. 1 = lunes … 7 = domingo.
  - `num_dia_anio`: Día del año. 1 a 366.
  - `des_mes`: Mes Texto. Nombre del mes.
  - `des_mes_corto`: Mes Texto corto. Nombre abreviado del mes.
  - `des_dia_semana`: Día de la semana Texto. Nombre del día.
  - `num_ejercicio`: Ejercicio fiscal. Variante K2 = año natural (BW 0FISCYEAR).
  - `num_periodo_fiscal`: Periodo fiscal. 1 a 12, variante K2 (BW 0FISCPER3).
  - `ref_periodo_fiscal`: Ejercicio y periodo. AAAAPPP (BW 0FISCPER).
  - `ref_fin_semana`: Fin de semana. true = sábado o domingo.
  - `num_meses_desde_hoy`: Meses desde hoy. 0 = mes actual, -1 = mes anterior… Se recalcula cada día.
  - `num_anios_desde_hoy`: Años desde hoy. 0 = año actual, -1 = año anterior… Se recalcula cada día.
  - `ref_mes_actual`: Mes actual. true = mes en curso.
  - `ref_mes_anterior`: Mes anterior. true = mes anterior al actual.
  - `ref_anio_actual`: Año actual. true = año en curso.
  - `ref_anio_anterior`: Año anterior. true = año anterior al actual.
  - `ref_mes_cerrado`: Mes cerrado. true = mes anterior al actual o más antiguo. No usa el mes de cierre de SAP (ZTABMA).
  - `ref_acum_anio_actual`: Acumulado del año actual. true = del 1 de enero a hoy.
  - `ref_acum_anio_anterior`: Acumulado del año anterior. true = del 1 de enero al mismo día del año anterior.
  - `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

### Costes (controlling)
Sociedad CO (`dim_sociedad_co`) → centro de beneficio (`dim_centro_beneficio`) → centro de coste (`dim_centro_coste`).
Clase de coste en `dim_clase_coste` (clave sociedad CO + clase de coste).
Órdenes (`dim_orden`):
  - `gru_jerarquia_mkt_trd`: Jerarquía MKT-TRD Clave. Nodo de la jerarquía de BW (MARKETING o TRADE), asignado por rango de número de orden. Origen: jerarquía MKT-TRD de BW.
  - `des_jerarquia_mkt_trd`: Jerarquía MKT-TRD Texto. Nombre del nodo de la jerarquía MKT-TRD. Origen: jerarquía MKT-TRD de BW.
  - `gru_jerarquia_ord_plan`: Jerarquía ORD_PLAN Clave. Nodo de la jerarquía de BW (ORD_ZCOM, ORD_ZEXP, ORD_ZID, ORD_ZTRD, ORD_ZGEN, ORD_ZMKT, ORD_ZPMP), asignado por rango de número de orden. Origen: jerarquía ORD_PLAN de BW.
  - `des_jerarquia_ord_plan`: Jerarquía ORD_PLAN Texto. Nombre del nodo de la jerarquía ORD_PLAN. Origen: jerarquía ORD_PLAN de BW.

### Balance
Tabla `dim_posicion_balance`: posición del balance de cada cuenta, con sus niveles.
  - `des_posicion_balance`: Posición de balance Texto. Nombre de la posición del balance o de la cuenta de resultados. Origen: SAP FAGL_011QT.TXT45.
  - `des_posicion_nivel_2`: Posición balance nivel 2 Texto. Nombre de la posición de nivel 2. Origen: SAP FAGL_011QT.
  - `des_posicion_nivel_3`: Posición balance nivel 3 Texto. Nombre de la posición de nivel 3. Origen: SAP FAGL_011QT.
  - `des_posicion_nivel_4`: Posición balance nivel 4 Texto. Nombre de la posición de nivel 4. Origen: SAP FAGL_011QT.
  - `des_posicion_nivel_5`: Posición balance nivel 5 Texto. Nombre de la posición de nivel 5. Origen: SAP FAGL_011QT.
  - `des_posicion_nivel_6`: Posición balance nivel 6 Texto. Nombre de la posición de nivel 6. Origen: SAP FAGL_011QT.
  - `des_posicion_nivel_7`: Posición balance nivel 7 Texto. Nombre de la posición de nivel 7. Origen: SAP FAGL_011QT.

## Jerarquías de métricas

### Cuenta de resultados (query principal MKT_CUENTA_RES_CP_OPT_DPCT)
Cada fila de BW y la medida de la metric view `mv_cuenta_resultados`. Las subfilas (indentadas) son el desglose de la
fila de encima; el total de la fila de encima NO siempre es la suma de las subfilas que enseña la query (BW solo
enseñaba algunas), pero sí la suma de todas las de su grupo.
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
- Tasas y Canones → `tasas_canones`
  - Punto verde (componente de la fórmula) → `punto_verde`
  - Etiqueta ecológica (componente de la fórmula) → `etiqueta_ecologica`
  - Scrap comercial (componente de la fórmula) → `scrap_comercial`
- Coste Venta (simplificado) → `coste_venta_simplificado`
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

### Cuenta de resultados para Power BI (POWER_BI_PYG), hasta Margen comercial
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

### Por debajo de Margen comercial (KE30 de SAP, informe ZKHPA0000111; solo `vw_fct_copa_bai`)
- Margen comercial
  - Total gastos departamento → `amt_total_gastos_departamento` (VVX00 a VVX09 + Salarios VV001 + Amortizaciones VV002 + Resto estructura VV003)
- Margen explotación = Margen comercial − Total gastos departamento
  - Resultado financiero → `amt_gastos_financieros` (VVY00)
  - Resultado extraordinario → `amt_gtos_ing_extraordina` (VVY01)
  - Tributos → `amt_tributos` (VVY02)
- BAI = Margen comercial − `amt_total_bajo_margen_comercial` (gastos de departamento + financiero + extraordinario + tributos)

Las jerarquías de métricas de las demás queries están en `05_queries_bw.md`.
