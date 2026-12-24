---
name: kh_queries_metric_views
description: >-
  Cada metric view con sus dimensiones y medidas. Cargar para nombrar una medida o una dimensión de una metric view.
metadata:
  category: data
  agent: null
  display-name: "Metric views KH"
---

# Metric views

> Generado a partir de la documentación del modelo (descripciones acordadas con KH, metric views y queries de BW validadas). 

Una metric view por grupo de queries de BW que comparten medidas. Las medidas están definidas una sola vez, con la fórmula de BW, y validadas contra BW. Consultar con `MEASURE(medida)` y `GROUP BY`.

Una dimensión `<código>_texto` es el texto de ese código, no otro campo. En la query publicada van juntos: la clave en `name` y el texto en `text_column`.

## mv_cuenta_resultados (Cuenta de resultados)

Grupo «Cuenta de resultados» de la pestaña Agrupaciones (validacion kh/queries_bw_ultimo_ano.xlsx): la cuenta de resultados de marketing (P&L) por versión, desde la venta tarifa hasta el margen comercial.

Queries de BW que replica: `MKT_CUENTA_RES_CP_OPT_DPCT`, `MKT_CUENTA_RESULT_C_P_OPT`, `MKT_CUENTA_RES_DPCT_UN`, `MKT_CUENTA_RES_PBI`, `MKT_CUENTA_RES_PBI_AAMC`, `MKT_CUENTA_RES_PBI_AAMC_TST`, `POWER_BI_PYG`, `MKT_CUENTA_RES_PBI_ZMSCOPA`.

Dimensiones:
- `infoprovider`: Parte del multicubo. Cubo de BW de la fila: ZBOKCOPA (CO-PA y ventas estimadas) o ZDSBCOPA (altas de plan). Las queries de ZBOKCOPA filtran ZBOKCOPA; las de ZMSCOPA cogen los dos.
- `anio`: Año. Año natural (BW 0CALYEAR).
- `mes`: Mes. Mes natural (BW 0CALMONTH2). Agrupar por mes para replicar el coste de la venta de BW.
- `anio_mes`: Año y mes. AAAAMM (BW 0CALMONTH).
- `version`: Versión. # = real, 000 = previsión, 001 = objetivo, 010 = OBSOLETA (BW 0VERSION).
- `tipo_registro`: Tipo de registro. BW ZVRGAR: F facturación, B finanzas, C/D otros, H; # en las ventas estimadas.
- `tipo_fila`: Tipo de fila. COPA o PACK_BOTELLAS (filas de botellas de los packs).
- `sociedad`: Sociedad. BW 0COMP_CODE.
- `sociedad_texto`: Sociedad Texto. Origen: sap_proxy_dim_sociedad.nam_sociedad.
- `organizacion_ventas`: Organización de ventas. BW 0SALESORG.
- `organizacion_ventas_texto`: Organización de ventas Texto. Origen: sap_proxy_dim_org_ventas.des_organizacion_ventas.
- `canal`: Canal de distribución. BW 0DISTR_CHAN.
- `canal_texto`: Canal de distribución Texto. Origen: sap_proxy_dim_org_ventas.des_canal_distribucion.
- `cliente`: Cliente. BW 0CUSTOMER (10 dígitos con ceros, p. ej. '0000001727').
- `cliente_texto`: Cliente Texto. Origen: sap_proxy_dim_cliente.nam_cliente.
- `cliente_area_ventas`: Cliente del área de ventas. BW 0CUST_SALES.
- `cliente_area_ventas_texto`: Cliente del área de ventas Texto. Origen: sap_proxy_dim_cliente.nam_cliente.
- `grupo_vendedores`: Grupo de vendedores. BW 0CUST_SALES__0SALES_GRP.
- `grupo_vendedores_texto`: Grupo de vendedores Texto. Origen: sap_proxy_dim_cliente_area_ventas.des_grupo_vendedores, solo si el código del cliente en el área de ventas coincide con el de la fila.
- `oficina_ventas`: Oficina de ventas. BW 0CUST_SALES__0SALES_OFF.
- `oficina_ventas_texto`: Oficina de ventas Texto. Origen: sap_proxy_dim_cliente_area_ventas.des_oficina_ventas, solo si el código del cliente en el área de ventas coincide con el de la fila.
- `material`: Material. BW 0MATERIAL (18 dígitos con ceros).
- `material_texto`: Material Texto. Origen: sap_proxy_dim_material.des_material.
- `tipo_material`: Tipo de material. BW 0MATERIAL__0MATL_TYPE (FERT, HAWA…); vacío = sin material o sin tipo («Sin asignar» en BW).
- `tipo_material_texto`: Tipo de material Texto. Origen: sap_proxy_dim_material.des_tipo_material.
- `grupo_articulos`: Grupo de artículos. BW 0MATL_GROUP.
- `grupo_articulos_texto`: Grupo de artículos Texto. Origen: sap_proxy_dim_material.des_grupo_articulos, solo si el código del maestro coincide con el de la fila.
- `segmento`: Segmento. BW ZSEGMEN.
- `segmento_texto`: Segmento Texto. Origen: columna des_segmento de la fuente.
- `marca`: Marca. Marca de la línea de CO-PA (BW YCOPAPH1). En el cubo es `ref_marca`.
- `marca_texto`: Marca Texto. Origen: columna des_marca de la fuente. DOMESTOS, CIF y KH-7 salen aquí.
- `submarca`: Submarca. Submarca (BW YCOPAPH2). En el cubo es `ref_submarca`.
- `submarca_texto`: Submarca Texto. Origen: columna des_submarca de la fuente.
- `variedad`: Variedad. BW YCOPAPH3. En el cubo es `ref_variedad`.
- `variedad_texto`: Variedad Texto. Origen: columna des_variedad de la fuente.
- `tipo_cargo`: Tipo de cargo. BW ZTPCARGO.
- `restringido`: Material restringido. X = material del 300000 al 599999 o sin material, sin las cajas 304646 y 305057.
- `restringido_portes`: Material restringido con portes. Como restringido, más FLETE (900070) y FOB+Insurance (900068).
- `anio_cerrado`: Año del mes cerrado. Año del mes cerrado de ZTABMA (el mismo en todas las filas).
- `mes_cerrado`: Mes cerrado. Mes cerrado de ZTABMA (variable «Mes cerrado ZTABMA» de BW; el mismo en todas las filas). Para las queries de mes cerrado: WHERE mes <= mes_cerrado.

Medidas (con `MEASURE()`):
- `litros`: Litros. BW ZVOL_L (volumen en litros).
- `unidades_totales`: Unidades totales. Unidades totales (facturadas + sin cargo). Tipos de registro F y B. BW YCOVVQ00 (ZRKF_UNIDAD_TOTALES, RCUNFAC_1); en las queries de cuenta de resultados, solo MKT_CUENTA_RESULT_C_P_OPT y MKT_CUENTA_RES_DPCT_UN la enseñan como fila «Unidades totales»; las demás enseñan unidades_facturadas.
- `unidades_facturadas`: Unidades facturadas. Unidades totales. Solo facturadas (tipo de registro F). BW ZRKF_ZBOKCOPA_041 (YCOVVQ00 con ZVRGAR F); es la fila «Unidades totales» de MKT_CUENTA_RES_CP_OPT_DPCT, _PBI, _PBI_AAMC, _PBI_ZMSCOPA y POWER_BI_PYG (BW mantiene el nombre «Unidades totales»).
- `unidades_sin_cargo`: Unidades sin cargo. BW ZRKF_ZBOKCOPA_042 (unidades totales con ZVRGAR B).
- `unidades_bonificadas`: Unidades bonificadas. BW YCOVVQ02.
- `botellas`: Botellas. BW BOTELLAS_OPT (unidades × botellas por unidad del material).
- `unidades_estimadas_restringidas`: Unidades estimadas restringidas. BW ZRKF_UNIDAD_ESTIMADAS (Uds. Est.): YSDUDEST con material restringido y sin 18 expositores, cajas y bandejas (lista de BW a 01-oct-2026). Al sumar, solo entran los materiales cuyo código, sin los ceros de la izquierda, empieza por 5 (`TRIM(LEADING '0' FROM material) LIKE '5%'`). Los que empiezan por 3 (como el expositor 305656), por 9 o por cualquier otro dígito quedan fuera: no suman ni unidades ni venta neta. La medida todavía los trae: filtra el material.
- `unidades_estimadas_restringidas_zmscopa`: Unidades estimadas restringidas ZMSCOPA. BW ZRKF_ZMSOCOPA_003 (Uds. Est. de ZMSCOPA): como la anterior pero solo sin 6 expositores. Mismo filtro de material: solo códigos que empiezan por 5. Si no empieza por 5, no se suman ni las unidades ni la venta neta.
- `venta_neta_estimada_restringida`: Venta neta estimada restringida. BW ZRKF_ZBOKCOPA_010. Al sumar, solo materiales cuyo código sin ceros empieza por 5 (`TRIM(LEADING '0' FROM material) LIKE '5%'`). Si empieza por 3, por 9 o por cualquier otro dígito, queda fuera: no suma ni venta neta ni unidades.
- `venta_neta_estimada_abierta`: Venta neta estimada meses abiertos. BW ZVNETESTA (venta neta estimada de los meses abiertos). Mismo filtro de material: solo códigos que empiezan por 5. Si no empieza por 5, no se suma ni la venta neta ni las unidades.
- `venta_neta_estimada_abierta_sin_pedido`: Venta neta estimada sin pedido. BW «Venta Neta Estimada» de las queries PBI: ZVNETESTA con 0DOC_NUMBER = #. Mismo filtro de material: solo códigos que empiezan por 5. Si no empieza por 5, no se suma ni la venta neta ni las unidades.
- `venta_tarifa`: Venta tarifa. BW YCOVVC00.
- `venta_tarifa_restringida`: Venta tarifa restringida. BW ZRKF_ZBOKCOPA_011 (fila «Venta tarifa» de la cuenta de resultados).
- `venta_tarifa_restringida_zmscopa`: Venta tarifa restringida ZMSCOPA. BW ZRKF_ZMSCCOPA_004 (sin FLETE/FOB).
- `descuentos`: Descuentos. BW ZDESC.
- `descuento_restringido`: Descuento restringido. BW ZRKF_ZBOKCOPA_012.
- `ddp_financiero`: DDP financiero. BW YCOVVC27.
- `ddp_financiero_restringido`: DDP financiero restringido. BW ZRKF_ZBOKCOPA_040 (fila «DDP Financiero» de la cuenta de resultados).
- `descuentos_total`: Descuentos total. Fila «Descuentos» de MKT_CUENTA_RES_PBI*, AAMC y ZMSCOPA: ZDESC + DDP financiero restringido.
- `venta_facturada`: Venta facturada. BW RCVTACOPA_OPT (ZVENTFACT).
- `venta_facturada_restringida`: Venta facturada restringida. BW ZRKF_ZBOKCOPA_013 (fila «VTA FACTURADA» de la cuenta de resultados).
- `rappel_fuera_factura`: Rappel fuera de factura. BW YCOVVC24.
- `rappel_ff_restringido`: Rappel fuera de factura restringido. BW ZRKF_ZBOKCOPA_019 (tipo de registro F, con FLETE/FOB).
- `rappel_ff_restringido_zmscopa`: Rappel fuera de factura restringido ZMSCOPA. BW ZRKF_ZMSCOPA_019: sin filtro de tipo de registro y sin FLETE/FOB.
- `rappel_finanzas`: Rappel finanzas. BW ZRKF_ZBOKCOPA_019_FI (tipo de registro B).
- `rappel_ff_calc`: Rappel fuera de factura calculado. BW ZCKF_ZBOCKOPA_019 = restringido − finanzas.
- `cargos`: Cargos. BW ZCARG.
- `cargos_restringido`: Cargos restringido. BW ZRKF_ZBOKCOPA_020 (sin FLETE/FOB).
- `cargo_aniversario_restringido`: Cargo aniversario restringido. BW ZRKF_ZBOKCOPA_021.
- `cargo_aperturas_restringido`: Cargo aperturas restringido. BW ZRKF_ZBOKCOPA_022.
- `cargos_dpp_cadena_restringido`: Cargos DPP cadena restringido. BW ZRKF_ZBOKCOPA_023.
- `cargo_carteleria_restringido`: Cargo cartelería restringido. BW ZRKF_ZBOKCOPA_024.
- `cargo_publicidad_restringido`: Cargo publicidad restringido. BW ZRKF_ZBOKCOPA_026.
- `cargo_exposicion_restringido`: Cargo exposición restringido. BW ZRKF_ZBOKCOPA_027.
- `cargo_gama_restringido`: Cargo gama restringido. BW ZRKF_ZBOKCOPA_028.
- `cargo_gestion_central_restringido`: Cargo gestión central restringido. BW ZRKF_ZBOKCOPA_029.
- `cargo_gestion_pagare_restringido`: Cargo gestión pagaré restringido. BW ZRKF_ZBOKCOPA_030 (sin FLETE/FOB, a diferencia de los demás).
- `cargo_introduccion_restringido`: Cargo introducción restringido. BW ZRKF_ZBOKCOPA_031.
- `cargo_merchandising_restringido`: Cargo merchandising restringido. BW ZRKF_ZBOKCOPA_032.
- `cargo_referenciacion_restringido`: Cargo referenciación restringido. BW ZRKF_ZBOKCOPA_033.
- `cargo_roturas_no_dev_restringido`: Cargo roturas no devueltas restringido. BW ZRKF_ZBOKCOPA_034.
- `cargo_distribucion_restringido`: Cargo distribución restringido. BW ZRKF_ZBOKCOPA_035.
- `cargo_plataforma_restringido`: Cargo plataforma restringido. BW ZRKF_ZBOKCOPA_036.
- `cargos_varios_restringido`: Cargos varios restringido. BW ZRKF_ZBOKCOPA_037.
- `incidencias_aceptadas_restringido`: Incidencias aceptadas restringido. BW ZRKF_ZBOKCOPA_038.
- `cargo_ejercicios_anteriores_restringido`: Cargo ejercicios anteriores restringido. BW ZRKF_ZBOKCOPA_039.
- `cargo_aniversario`: Cargo aniversario. BW YCOVVK00 (sin restricción de material).
- `cargo_aperturas`: Cargo aperturas. BW YCOVVK01 (sin restricción de material).
- `cargos_dpp_cadena`: Cargos DPP cadena. BW YCOVVK02 (sin restricción de material).
- `cargo_carteleria`: Cargo cartelería. BW YCOVVK06 (sin restricción de material).
- `cargo_publicidad`: Cargo publicidad. BW YCOVVK07 (sin restricción de material).
- `cargo_exposicion`: Cargo exposición. BW YCOVVK08 (sin restricción de material).
- `cargo_gama`: Cargo gama. BW YCOVVK09 (sin restricción de material).
- `cargo_gestion_central`: Cargo gestión central. BW YCOVVK10 (sin restricción de material).
- `cargo_gestion_pagare`: Cargo gestión pagaré. BW YCOVVK11 (sin restricción de material).
- `cargo_introduccion`: Cargo introducción. BW YCOVVK12 (sin restricción de material).
- `cargo_merchandising`: Cargo merchandising. BW YCOVVK13 (sin restricción de material).
- `cargo_referenciacion`: Cargo referenciación. BW YCOVVK14 (sin restricción de material).
- `cargo_roturas_no_dev`: Cargo roturas no devueltas. BW YCOVVK15 (sin restricción de material).
- `cargo_distribucion`: Cargo distribución. BW YCOVVK18 (sin restricción de material).
- `cargo_plataforma`: Cargo plataforma. BW YCOVVK19 (sin restricción de material).
- `cargos_varios`: Cargos varios. BW YCOVVK03 (sin restricción de material).
- `incidencias_aceptadas`: Incidencias aceptadas. BW YCOVVKIA (sin restricción de material).
- `cargo_ejercicios_anteriores`: Cargo ejercicios anteriores. BW YCOVVKEA (sin restricción de material).
- `merchandising_promot`: Merchandising promot. BW YCOVVP08 (Merchandising/promot, subfila de Promoción Ventas).
- `cargo_promo_cadena`: Cargo promo cadena. BW YCOVVK17 (Cargo Promo cadena, subfila de Promoción Ventas).
- `promocion_cliente`: Promoción cliente. BW YCOVVP32 (Promocion Cliente, subfila de Promo Trade).
- `otros_trade`: Otros trade. BW YCOVVC13 (Otros Trade, subfila de Promo Trade).
- `promocion_mat_varios`: Promoción mat varios. BW YCOVVP31 (Promoción mat.varios, subfila de Promo Trade).
- `punto_verde`: Punto verde. BW YCOVVC23 (punto verde): componente de Tasas y Canones (TASAS_Y_CANONES_OPT).
- `etiqueta_ecologica`: Etiqueta ecológica. BW YCOVVC25 (etiqueta ecológica; en el ERP de KH siempre 0): componente de Tasas y Canones.
- `scrap_comercial`: Scrap comercial. BW ZCOVVC28 (scrap comercial): componente de Tasas y Canones.
- `rappel_cargos`: Rappel y cargos. BW RAPMASCARGO_OPT = cargos restringido − rappel calc.
- `rappel_cargos_zmscopa`: Rappel y cargos ZMSCOPA. BW RAPMASCARGO_OPT_ZMSCOPA (con el rappel restringido de ZMSCOPA).
- `promocion_ventas`: Promoción ventas. BW ZPVENTAS.
- `promocion_ventas_restringida`: Promoción ventas restringida. BW ZRKF_ZBOKCOPA_014 (en ZMSCOPA, ZRF_ZMSCOPA_014 sin FLETE/FOB: mismo importe, FLETE/FOB no tienen promoción).
- `promo_venta_real`: Promoción ventas real. BW SEL_PROMO_VTA_REAL.
- `promo_ventas_base`: Promo ventas base. BW YCOVVP73 (Promo Ventas II (Base) de VT_COEF).
- `promo_ventas_base_restringida`: Promo ventas base restringida. BW ZRKF_ZBOKCOPA_015.
- `promo_ventas_trade_horizont`: Promo ventas trade horizont. BW YCOVVK16 (Promo Ventas I (Cargo Trade Horizont)).
- `promo_ventas_trade_horizont_restringida`: Promo ventas trade horizont restringida. BW ZRKF_ZBOKCOPA_016.
- `cargo_promo_cadena_restringido`: Cargo promo cadena restringido. BW ZRKF_ZBOKCOPA_017.
- `merchandising_promot_restringido`: Merchandising promot restringido. BW ZRKF_ZBOKCOPA_018.
- `venta_neta`: Venta neta. BW VENTANETA_OPT = venta facturada + rappel calc − cargos − promoción de ventas.
- `venta_neta_restringida`: Venta neta restringida. BW ZRKF_ZBOKCOPA_009 (fila «Venta Neta» de la cuenta de resultados).
- `venta_neta_real`: Venta neta real. BW SEL_VENTA_NETA_REAL.
- `venta_neta_prevision`: Venta neta previsión. BW SEL_VTA_NT_OBJ_TABMA / SEL_VTA_NT_PRE (Venta Neta Prevista).
- `venta_neta_objetivo`: Venta neta objetivo. BW SEL_VTA_NT_OBJ.
- `venta_neta_zmscopa`: Venta neta ZMSCOPA. BW ZRKF_ZMS_VENTANETA_OPT: como venta_neta pero con el rappel fuera de factura sin restringir.
- `venta_neta_restringida_zmscopa`: Venta neta restringida ZMSCOPA. BW ZRKF_ZMSCOPA_009 (fila «Venta Neta» de MKT_CUENTA_RES_PBI_ZMSCOPA).
- `promo_trade`: Promo trade. BW ZPTRADE.
- `promo_estadistica_cliente_trd`: Promoción estadística cliente trade. BW PROM_EST_CTE (YCOVVP60 a 63).
- `promo_estadistica_cliente_mkt`: Promoción estadística cliente marketing. BW PROM_EST_CTE_MKT (YCOVVP70 a 72).
- `obsequios`: Trade obsequios. BW YCOVVP04 (Trade (Obsequios)).
- `tasas_canones`: Tasas y cánones. BW TASAS_Y_CANONES_OPT (punto verde + etiqueta ecológica + scrap).
- `tasas_canones_ztascan`: Tasas y cánones ZTASCAN. BW ZTASCAN, la que restan los márgenes OLD y el margen bruto de DPCT_UN.
- `transporte`: Transporte. BW ZGAS_TRNS.
- `penalizaciones_servicio_cliente`: Penalizaciones servicio cliente. BW YCOVVC17.
- `transporte_total`: Transporte total. Fila «Transporte Total».
- `ti_acciones_comerciales`: TI acciones comerciales. BW ZTI_ACCOM.
- `marketing`: Marketing. BW ZMARKET.
- `otros_marketing`: Otros marketing. BW ZMKT_OTROS.
- `coste_venta_cr`: Coste venta CR. BW ZCOS_CR.
- `coste_venta_ce`: Coste venta CE. BW ZCOS_CE.
- `coste_venta`: Coste de la venta. BW COSTVENT_OPT: CR si es mayor que 0, si no CE. BW lo decide MES A MES (agregación de excepción SUM por 0CALMONTH2): agrupar por mes y sumar fuera.
- `coste_venta_simplificado`: Coste de la venta simplificado. BW COSTVENT_OPT3 (ZBOKCOPA): real CR, objetivo CE, previsión CR de enero a mayo y CE de junio a diciembre. Sumable.
- `coste_venta_simplificado_zmscopa`: Coste de la venta simplificado ZMSCOPA. BW ZCK_ZMSCOPA_COSTEVENT_OPT3: real CR; previsión CR hasta el mes cerrado de ZTABMA y CE desde el mes siguiente; objetivo CE. Sumable.
- `coste_venta_cr_real`: Coste venta CR real. BW COSTVENTCR (CR, real).
- `coste_venta_ce_plan`: Coste venta CE plan. BW COSTVENTCEPLAN (CE, previsión y objetivo).
- `coste_venta_cr_portugal`: Coste venta CR Portugal. BW COSTVENTCR_PT (CR de PT10).
- `coste_venta_plan_portugal_cr`: Coste venta plan Portugal CR. BW COSTVENTCRPLAN.
- `coste_venta_vo`: Coste venta VO. BW COSTVENT_OPT2 (Coste Venta (V.O.)) = CR + CE + CR de Portugal, tal cual BW.
- `coste_venta_real`: Coste venta real. BW SEL_COSTVENT_REAL (V.O., real).
- `coste_venta_prevision`: Coste venta previsión. BW SEL_COSTVENT_PREV (V.O., previsión).
- `coste_venta_objetivo`: Coste venta objetivo. BW SEL_COSTVENT_OBJ (V.O., objetivo).
- `impuestos`: Impuestos. BW IMP_PV: punto verde de 2023 (año fijo en BW) en previsión y objetivo.
- `impuesto_plasticos`: Impuesto de plásticos. BW C_IMP_PV: 85 % de Impuestos, solo en objetivo (en 2024 y después da 0).
- `margen_bruto_old`: Margen bruto OLD. BW MGBRUT_OPT. Agrupar por mes.
- `margen_distribucion_old`: Margen distribución OLD. BW MGDISTR_OPT. Agrupar por mes.
- `margen_comercial_old`: Margen comercial OLD. BW MGCIAL_OPT. Agrupar por mes.
- `mc_sin_marketing_old`: MC sin marketing OLD. BW MC_S_MKT_TOT. Agrupar por mes.
- `margen_comercial_botella_old`: Margen comercial por botella OLD. BW RTMARGCIALCE_OPT.
- `margen_bruto`: Margen bruto. BW MGBRUT_OPT2 (Margen Bruto de MKT_CUENTA_RES_DPCT_UN y C_P_OPT). Agrupar por mes.
- `margen_distribucion`: Margen distribución. BW MGDISTR_OPT2. Agrupar por mes.
- `margen_comercial`: Margen comercial. BW MGCIAL_OPT2. Agrupar por mes.
- `mc_sin_marketing`: MC sin marketing. Fila «MC sin MKT S/VN» de DPCT_UN. Agrupar por mes.
- `margen_comercial_botella`: Margen comercial por botella. BW RTMARGENCIALCE_OPT2.
- `margen_bruto_simplificado`: Margen bruto simplificado. BW MGBRUTO_OPT3 (Margen Bruto de CP_OPT_DPCT, PBI, AAMC y PYG). Sumable.
- `margen_distribucion_simplificado`: Margen distribución simplificado. BW MGDISTR_OPT3.
- `margen_comercial_simplificado`: Margen comercial simplificado. BW MGCIAL_OPT3.
- `mc_sin_marketing_simplificado`: MC sin marketing simplificado. Fila «MC sin MKT S/VN» de CP_OPT_DPCT y AAMC.
- `margen_bruto_old_zmscopa`: Margen bruto OLD ZMSCOPA. BW MGBRUT_OPT_ZMSCOPA (Margen Bruto de MKT_CUENTA_RES_PBI_ZMSCOPA). Agrupar por mes.
- `margen_distribucion_old_zmscopa`: Margen distribución OLD ZMSCOPA. BW MGDISTR_OPT_ZMSCOPA. Agrupar por mes.
- `margen_comercial_old_zmscopa`: Margen comercial OLD ZMSCOPA. BW MGCIAL_OPT_ZMSCOPA_1. Agrupar por mes.
- `mc_sin_marketing_old_zmscopa`: MC sin marketing OLD ZMSCOPA. Fila «MC sin MKT S/VN» de ZMSCOPA. Agrupar por mes.
- `margen_comercial_botella_old_zmscopa`: Margen comercial por botella OLD ZMSCOPA. BW RTMARGCIALCE_OPT_ZMSCOPA_1.
- `pct_dto`: % Descuento factura sobre tarifa. BW P_DTO / % Dto. Fra s/ Tarifa.
- `pct_dto_total`: % Descuento total sobre tarifa. % Dto. Total s/ Tarifa (CC) = −(Venta neta % Venta tarifa).
- `pct_ddp_financiero`: % DDP financiero.
- `pct_rappel_cargos`: % Rappel y cargos. % Rappel + Cargos.
- `pct_promocion_ventas`: % Promoción ventas.
- `pct_tasas_canones`: % Tasas y cánones. % Tasas y canones.
- `pct_transporte`: % Transporte.
- `pct_promo_trade`: % Promo trade.
- `pct_marketing`: % Marketing.
- `pct_ti_acciones_comerciales`: % TI acciones comerciales. % TI Acciones Ciales.
- `pct_coste_venta`: % Coste de la venta. % Coste Venta (agrupar por mes el numerador: mejor calcularlo fuera).
- `pct_coste_venta_simplificado`: % Coste de la venta simplificado. % Coste Venta (simplificado).
- `pct_margen_bruto_simplificado`: % Margen bruto simplificado. % Margen Bruto.
- `pct_margen_distribucion_simplificado`: % Margen distribución simplificado. % Margen Distribución.
- `pct_margen_comercial_simplificado`: % Margen comercial simplificado. % Margen Comercial.
- `pct_mc_sin_marketing_simplificado`: % MC sin marketing simplificado. % MC sin MKT S/VN.

Ejemplo:

```sql
-- MKT_CUENTA_RES_PBI_AAMC: año de ZTABMA, enero al mes cerrado, FERT/HAWA/sin asignar, sin tipo de registro H
SELECT version, mes, MEASURE(venta_neta_restringida), MEASURE(coste_venta), MEASURE(margen_bruto_simplificado)
FROM gold.mv_cuenta_resultados
WHERE infoprovider = 'ZBOKCOPA' AND sociedad = 'ES10' AND anio = anio_cerrado AND mes <= mes_cerrado
  AND coalesce(tipo_material, '') IN ('FERT', 'HAWA', '') AND coalesce(tipo_registro, '') <> 'H'
GROUP BY ALL   -- y sumar los meses fuera
```

## mv_ingreso_comercial (Ingreso comercial y coeficiente de venta neta)

Grupo «Ingreso comercial y coeficiente de venta neta» de la pestaña Agrupaciones: ingreso comercial, coeficiente comercial y precios unitarios (por unidad y por botella) de las ventas reales.

Queries de BW que replica: `VT_COEF_VNN_OPT2`, `VT_COEF_VNN_2`, `VT_COEF_VNN_3`.

Dimensiones:
- `infoprovider`: Parte del multicubo. Cubo de BW de la fila: ZBOKCOPA (CO-PA y ventas estimadas) o ZDSBCOPA (altas de plan). Las queries de ZBOKCOPA filtran ZBOKCOPA; las de ZMSCOPA cogen los dos.
- `anio`: Año. Año natural (BW 0CALYEAR).
- `mes`: Mes. Mes natural (BW 0CALMONTH2). Agrupar por mes para replicar el coste de la venta de BW.
- `anio_mes`: Año y mes. AAAAMM (BW 0CALMONTH).
- `version`: Versión. # = real, 000 = previsión, 001 = objetivo, 010 = OBSOLETA (BW 0VERSION).
- `tipo_registro`: Tipo de registro. BW ZVRGAR: F facturación, B finanzas, C/D otros, H; # en las ventas estimadas.
- `sociedad`: Sociedad. BW 0COMP_CODE.
- `sociedad_texto`: Sociedad Texto. Origen: sap_proxy_dim_sociedad.nam_sociedad.
- `organizacion_ventas`: Organización de ventas. BW 0SALESORG.
- `organizacion_ventas_texto`: Organización de ventas Texto. Origen: sap_proxy_dim_org_ventas.des_organizacion_ventas.
- `canal`: Canal de distribución. BW 0DISTR_CHAN.
- `canal_texto`: Canal de distribución Texto. Origen: sap_proxy_dim_org_ventas.des_canal_distribucion.
- `cliente`: Cliente. BW 0CUSTOMER (10 dígitos con ceros, p. ej. '0000001727').
- `cliente_texto`: Cliente Texto. Origen: sap_proxy_dim_cliente.nam_cliente.
- `cliente_area_ventas`: Cliente del área de ventas. BW 0CUST_SALES.
- `cliente_area_ventas_texto`: Cliente del área de ventas Texto. Origen: sap_proxy_dim_cliente.nam_cliente.
- `grupo_vendedores`: Grupo de vendedores. BW 0CUST_SALES__0SALES_GRP.
- `grupo_vendedores_texto`: Grupo de vendedores Texto. Origen: sap_proxy_dim_cliente_area_ventas.des_grupo_vendedores, solo si el código del cliente en el área de ventas coincide con el de la fila.
- `oficina_ventas`: Oficina de ventas. BW 0CUST_SALES__0SALES_OFF.
- `oficina_ventas_texto`: Oficina de ventas Texto. Origen: sap_proxy_dim_cliente_area_ventas.des_oficina_ventas, solo si el código del cliente en el área de ventas coincide con el de la fila.
- `material`: Material. BW 0MATERIAL (18 dígitos con ceros).
- `material_texto`: Material Texto. Origen: sap_proxy_dim_material.des_material.
- `tipo_material`: Tipo de material. BW 0MATERIAL__0MATL_TYPE (FERT, HAWA…); vacío = sin material o sin tipo («Sin asignar» en BW).
- `tipo_material_texto`: Tipo de material Texto. Origen: sap_proxy_dim_material.des_tipo_material.
- `segmento`: Segmento. BW ZSEGMEN.
- `segmento_texto`: Segmento Texto. Origen: columna des_segmento de la fuente.
- `marca`: Marca. Marca de la línea de CO-PA (BW YCOPAPH1). En el cubo es `ref_marca`.
- `marca_texto`: Marca Texto. Origen: columna des_marca de la fuente. DOMESTOS, CIF y KH-7 salen aquí.
- `submarca`: Submarca. Submarca (BW YCOPAPH2). En el cubo es `ref_submarca`.
- `submarca_texto`: Submarca Texto. Origen: columna des_submarca de la fuente.
- `variedad`: Variedad. BW YCOPAPH3. En el cubo es `ref_variedad`.
- `variedad_texto`: Variedad Texto. Origen: columna des_variedad de la fuente.
- `clase_pedido`: Clase de pedido. BW 0DOC_TYPE (solo filas de ventas estimadas).
- `clase_pedido_texto`: Clase de pedido Texto. Origen: columna des_clase_pedido de la fuente.
- `restringido`: Material restringido. X = material del 300000 al 599999 o sin material, sin las cajas 304646 y 305057.
- `restringido_portes`: Material restringido con portes. Como restringido, más FLETE (900070) y FOB+Insurance (900068).

Medidas (con `MEASURE()`):
- `litros`: Litros. BW ZVOL_L (volumen en litros).
- `unidades_totales`: Unidades totales. Unidades totales (facturadas + sin cargo). Tipos de registro F y B. BW YCOVVQ00 (ZRKF_UNIDAD_TOTALES, RCUNFAC_1); en las queries de cuenta de resultados, solo MKT_CUENTA_RESULT_C_P_OPT y MKT_CUENTA_RES_DPCT_UN la enseñan como fila «Unidades totales»; las demás enseñan unidades_facturadas.
- `unidades_bonificadas`: Unidades bonificadas. BW YCOVVQ02.
- `botellas`: Botellas. BW BOTELLAS_OPT (unidades × botellas por unidad del material).
- `cantidad_estimada`: Cantidad estimada. BW RCUNEST_1 = YSDUDPED + 0CML_OR_QTY (0CML_OR_QTY no llega a ZBOKCOPA: 0).
- `venta_tarifa`: Venta tarifa. BW YCOVVC00.
- `descuentos`: Descuentos. BW ZDESC.
- `ddp_financiero`: DDP financiero. BW YCOVVC27.
- `ddp_comercial`: DDP comercial. BW YCOVVC26 (Dto Supl Promo de VT_COEF_VNN_2).
- `ajuste_manual_ab_car`: Ajuste manual AB CAR. BW YCOVVC21.
- `venta_facturada`: Venta facturada. BW RCVTACOPA_OPT (ZVENTFACT).
- `rappel_fuera_factura`: Rappel fuera de factura. BW YCOVVC24.
- `rappel_ff_restringido`: Rappel fuera de factura restringido. BW ZRKF_ZBOKCOPA_019 (tipo de registro F, con FLETE/FOB).
- `rappel_finanzas`: Rappel finanzas. BW ZRKF_ZBOKCOPA_019_FI (tipo de registro B).
- `rappel_ff_calc`: Rappel fuera de factura calculado. BW ZCKF_ZBOCKOPA_019 = restringido − finanzas.
- `cargos`: Cargos. BW ZCARG.
- `promocion_ventas`: Promoción ventas. BW ZPVENTAS.
- `promo_ventas_base`: Promo ventas base. BW YCOVVP73 (Promo Ventas II (Base) de VT_COEF).
- `promo_ventas_trade_horizont`: Promo ventas trade horizont. BW YCOVVK16 (Promo Ventas I (Cargo Trade Horizont)).
- `venta_neta`: Venta neta. BW VENTANETA_OPT = venta facturada + rappel calc − cargos − promoción de ventas.
- `promo_trade`: Promo trade. BW ZPTRADE.
- `ingreso_comercial`: Ingreso comercial. BW INCIAL_OPT = venta neta − promo trade.
- `cargos_rappel_promo_ventas`: Cargos rappel y promoción ventas. BW CARMASPROMOV_OPT (Car+Rap+PrVtas).
- `promo_estadistica_cliente_trd`: Promoción estadística cliente trade. BW PROM_EST_CTE (YCOVVP60 a 63).
- `tasas_canones_ztascan`: Tasas y cánones ZTASCAN. BW ZTASCAN, la que restan los márgenes OLD y el margen bruto de DPCT_UN.
- `transporte`: Transporte. BW ZGAS_TRNS.
- `penalizaciones_servicio_cliente`: Penalizaciones servicio cliente. BW YCOVVC17.
- `transporte_total`: Transporte total. Fila «Transporte Total».
- `coste_venta`: Coste de la venta. BW COSTVENT_OPT: CR si es mayor que 0, si no CE. BW lo decide MES A MES (agregación de excepción SUM por 0CALMONTH2): agrupar por mes y sumar fuera.
- `impuestos`: Impuestos. BW IMP_PV: punto verde de 2023 (año fijo en BW) en previsión y objetivo.
- `impuesto_plasticos`: Impuesto de plásticos. BW C_IMP_PV: 85 % de Impuestos, solo en objetivo (en 2024 y después da 0).
- `margen_bruto_old`: Margen bruto OLD. BW MGBRUT_OPT. Agrupar por mes.
- `margen_distribucion_old`: Margen distribución OLD. BW MGDISTR_OPT. Agrupar por mes.
- `mc_sin_marketing_old`: MC sin marketing OLD. BW MC_S_MKT_TOT. Agrupar por mes.
- `pct_dto`: % Descuento factura sobre tarifa. BW P_DTO / % Dto. Fra s/ Tarifa.
- `pct_margen_distribucion_old`: % Margen distribución OLD. % Margen Distribución sobre VN de VT_COEF_VNN_3 (agrupar por mes el numerador).
- `pct_mc_sin_marketing_old`: % MC sin marketing OLD. BW P_MC_S_MKT (agrupar por mes el numerador).
- `pct_car_rap_prvtas`: % Cargos rappel y promoción ventas. BW PCARGOPROMOV_OPT.
- `pct_total_cargos`: % Total cargos. BW TLCARGOSPCT_OPT (% T. Cargos).
- `coef_comercial`: Coeficiente comercial. BW COEFCIAL_OPT.
- `ingreso_comercial_botella`: Ingreso comercial por botella. BW INGCIALUNIT_OPT.
- `venta_tarifa_unidad`: Venta tarifa por unidad. Vta Tarifa unit (VT_COEF_VNN_3).
- `venta_facturada_unidad`: Venta facturada por unidad. Vta Fra unitaria.
- `venta_neta_unidad`: Venta neta por unidad. VN Total Unit / Venta Neta Ud.
- `venta_neta_sin_promo_unidad`: Venta neta sin promoción por unidad. VN Unit 1 (Vta Neta s/TRPU).

Ejemplo:

```sql
-- VT_COEF_VNN_OPT2: real, enero a septiembre de 2026
SELECT MEASURE(venta_neta), MEASURE(ingreso_comercial), MEASURE(coef_comercial), MEASURE(ingreso_comercial_botella)
FROM gold.mv_ingreso_comercial
WHERE infoprovider = 'ZBOKCOPA' AND sociedad = 'ES10' AND version = '#' AND anio = 2026 AND mes BETWEEN 1 AND 9
```

## mv_seguimiento_clientes_pbi (Seguimiento y cierre de clientes en Power BI)

Grupo «Seguimiento y cierre de clientes en Power BI» de la pestaña Agrupaciones: venta neta real, prevista, objetivo y estimada (meses cerrados con real y meses abiertos con estimado), e importe facturado, por cliente.

Queries de BW que replica: `PBI_SEG_CLI_VNE_Q004`, `PBI_SEG_CLI_VNE_Q004 (año menor)`, `PBI_SEG_CLI_VNE_Q005`, `PBI_SEG_CLI_VNE_Q005 (acumulado)`, `PBI_SEG_CLI_VNE_Q002`, `PBI_SEG_CLI_VNE_Q002 (venta neta)`.

Dimensiones:
- `infoprovider`: Parte del multicubo. Cubo de BW de la fila: ZBOKCOPA (CO-PA y ventas estimadas) o ZDSBCOPA (altas de plan). Las queries de ZBOKCOPA filtran ZBOKCOPA; las de ZMSCOPA cogen los dos.
- `anio`: Año. Año natural (BW 0CALYEAR).
- `mes`: Mes. Mes natural (BW 0CALMONTH2). Agrupar por mes para replicar el coste de la venta de BW.
- `anio_mes`: Año y mes. AAAAMM (BW 0CALMONTH).
- `version`: Versión. # = real, 000 = previsión, 001 = objetivo, 010 = OBSOLETA (BW 0VERSION).
- `tipo_registro`: Tipo de registro. BW ZVRGAR: F facturación, B finanzas, C/D otros, H; # en las ventas estimadas.
- `sociedad`: Sociedad. BW 0COMP_CODE.
- `sociedad_texto`: Sociedad Texto. Origen: sap_proxy_dim_sociedad.nam_sociedad.
- `organizacion_ventas`: Organización de ventas. BW 0SALESORG.
- `organizacion_ventas_texto`: Organización de ventas Texto. Origen: sap_proxy_dim_org_ventas.des_organizacion_ventas.
- `canal`: Canal de distribución. BW 0DISTR_CHAN.
- `canal_texto`: Canal de distribución Texto. Origen: sap_proxy_dim_org_ventas.des_canal_distribucion.
- `cliente`: Cliente. BW 0CUSTOMER (10 dígitos con ceros, p. ej. '0000001727').
- `cliente_texto`: Cliente Texto. Origen: sap_proxy_dim_cliente.nam_cliente.
- `cliente_area_ventas`: Cliente del área de ventas. BW 0CUST_SALES.
- `cliente_area_ventas_texto`: Cliente del área de ventas Texto. Origen: sap_proxy_dim_cliente.nam_cliente.
- `grupo_clientes`: Grupo de clientes. BW 0CUST_SALES__0CUST_GROUP (KNVV.KDGRP; 20 = empleados).
- `grupo_clientes_texto`: Grupo de clientes Texto. Origen: sap_proxy_dim_cliente_area_ventas.des_grupo_clientes.
- `grupo_vendedores`: Grupo de vendedores. BW 0CUST_SALES__0SALES_GRP.
- `grupo_vendedores_texto`: Grupo de vendedores Texto. Origen: sap_proxy_dim_cliente_area_ventas.des_grupo_vendedores, solo si el código del cliente en el área de ventas coincide con el de la fila.
- `oficina_ventas`: Oficina de ventas. BW 0CUST_SALES__0SALES_OFF.
- `oficina_ventas_texto`: Oficina de ventas Texto. Origen: sap_proxy_dim_cliente_area_ventas.des_oficina_ventas, solo si el código del cliente en el área de ventas coincide con el de la fila.
- `material`: Material. BW 0MATERIAL (18 dígitos con ceros).
- `material_texto`: Material Texto. Origen: sap_proxy_dim_material.des_material.
- `tipo_material`: Tipo de material. BW 0MATERIAL__0MATL_TYPE (FERT, HAWA…); vacío = sin material o sin tipo («Sin asignar» en BW).
- `tipo_material_texto`: Tipo de material Texto. Origen: sap_proxy_dim_material.des_tipo_material.
- `grupo_articulos`: Grupo de artículos. BW 0MATL_GROUP.
- `grupo_articulos_texto`: Grupo de artículos Texto. Origen: sap_proxy_dim_material.des_grupo_articulos, solo si el código del maestro coincide con el de la fila.
- `segmento`: Segmento. BW ZSEGMEN.
- `segmento_texto`: Segmento Texto. Origen: columna des_segmento de la fuente.
- `marca`: Marca. Marca de la línea de CO-PA (BW YCOPAPH1). En el cubo es `ref_marca`.
- `marca_texto`: Marca Texto. Origen: columna des_marca de la fuente. DOMESTOS, CIF y KH-7 salen aquí.
- `submarca`: Submarca. Submarca (BW YCOPAPH2). En el cubo es `ref_submarca`.
- `submarca_texto`: Submarca Texto. Origen: columna des_submarca de la fuente.
- `variedad`: Variedad. BW YCOPAPH3. En el cubo es `ref_variedad`.
- `variedad_texto`: Variedad Texto. Origen: columna des_variedad de la fuente.
- `pedido`: Pedido. BW 0DOC_NUMBER (solo filas de ventas estimadas).
- `clase_pedido`: Clase de pedido. BW 0DOC_TYPE (solo filas de ventas estimadas).
- `clase_pedido_texto`: Clase de pedido Texto. Origen: columna des_clase_pedido de la fuente.
- `restringido`: Material restringido. X = material del 300000 al 599999 o sin material, sin las cajas 304646 y 305057.
- `restringido_portes`: Material restringido con portes. Como restringido, más FLETE (900070) y FOB+Insurance (900068).
- `anio_cerrado`: Año del mes cerrado. Año del mes cerrado de ZTABMA (el mismo en todas las filas).
- `mes_cerrado`: Mes cerrado. Mes cerrado de ZTABMA (variable «Mes cerrado ZTABMA» de BW; el mismo en todas las filas). Para las queries de mes cerrado: WHERE mes <= mes_cerrado.

Medidas (con `MEASURE()`):
- `unidades_totales`: Unidades totales. Unidades totales (facturadas + sin cargo). Tipos de registro F y B. BW YCOVVQ00 (ZRKF_UNIDAD_TOTALES, RCUNFAC_1); en las queries de cuenta de resultados, solo MKT_CUENTA_RESULT_C_P_OPT y MKT_CUENTA_RES_DPCT_UN la enseñan como fila «Unidades totales»; las demás enseñan unidades_facturadas.
- `unidades_facturadas`: Unidades facturadas. Unidades totales. Solo facturadas (tipo de registro F). BW ZRKF_ZBOKCOPA_041 (YCOVVQ00 con ZVRGAR F); es la fila «Unidades totales» de MKT_CUENTA_RES_CP_OPT_DPCT, _PBI, _PBI_AAMC, _PBI_ZMSCOPA y POWER_BI_PYG (BW mantiene el nombre «Unidades totales»).
- `unidades_reales`: Unidades reales. BW SEL_UNID_REAL (unidades totales, versión real).
- `unidades_prevision`: Unidades previsión. Unidades totales, versión previsión (Unidades Prev de PBI_SEG_CLI_VNE_Q002).
- `unidades_objetivo`: Unidades objetivo. BW SEL_UN_OBJ (unidades totales, versión objetivo).
- `unidades_estimadas_restringidas`: Unidades estimadas restringidas. BW ZRKF_UNIDAD_ESTIMADAS (Uds. Est.): YSDUDEST con material restringido y sin 18 expositores, cajas y bandejas (lista de BW a 01-oct-2026). Al sumar, solo entran los materiales cuyo código, sin los ceros de la izquierda, empieza por 5 (`TRIM(LEADING '0' FROM material) LIKE '5%'`). Los que empiezan por 3 (como el expositor 305656), por 9 o por cualquier otro dígito quedan fuera: no suman ni unidades ni venta neta. La medida todavía los trae: filtra el material.
- `venta_neta_estimada`: Venta neta estimada. BW ZVNETAEST. Al sumar, solo materiales cuyo código sin ceros empieza por 5 (`TRIM(LEADING '0' FROM material) LIKE '5%'`). Si empieza por 3, por 9 o por cualquier otro dígito, queda fuera: no suma ni venta neta ni unidades.
- `venta_neta_estimada_restringida`: Venta neta estimada restringida. BW ZRKF_ZBOKCOPA_010. Al sumar, solo materiales cuyo código sin ceros empieza por 5 (`TRIM(LEADING '0' FROM material) LIKE '5%'`). Si empieza por 3, por 9 o por cualquier otro dígito, queda fuera: no suma ni venta neta ni unidades.
- `venta_neta_estimada_abierta`: Venta neta estimada meses abiertos. BW ZVNETESTA (venta neta estimada de los meses abiertos). Mismo filtro de material: solo códigos que empiezan por 5. Si no empieza por 5, no se suma ni la venta neta ni las unidades.
- `venta_neta_estimada_abierta_sin_pedido`: Venta neta estimada sin pedido. BW «Venta Neta Estimada» de las queries PBI: ZVNETESTA con 0DOC_NUMBER = #. Mismo filtro de material: solo códigos que empiezan por 5. Si no empieza por 5, no se suma ni la venta neta ni las unidades.
- `venta_facturada`: Venta facturada. BW RCVTACOPA_OPT (ZVENTFACT).
- `venta_real`: Venta real. BW SEL_VENTA_REAL (venta facturada, real; «Importe Facturado» de las PBI_SEG).
- `rappel_ff_restringido`: Rappel fuera de factura restringido. BW ZRKF_ZBOKCOPA_019 (tipo de registro F, con FLETE/FOB).
- `rappel_finanzas`: Rappel finanzas. BW ZRKF_ZBOKCOPA_019_FI (tipo de registro B).
- `rappel_ff_calc`: Rappel fuera de factura calculado. BW ZCKF_ZBOCKOPA_019 = restringido − finanzas.
- `venta_neta`: Venta neta. BW VENTANETA_OPT = venta facturada + rappel calc − cargos − promoción de ventas.
- `venta_neta_restringida`: Venta neta restringida. BW ZRKF_ZBOKCOPA_009 (fila «Venta Neta» de la cuenta de resultados).
- `venta_neta_real`: Venta neta real. BW SEL_VENTA_NETA_REAL.
- `venta_neta_prevision`: Venta neta previsión. BW SEL_VTA_NT_OBJ_TABMA / SEL_VTA_NT_PRE (Venta Neta Prevista).
- `venta_neta_objetivo`: Venta neta objetivo. BW SEL_VTA_NT_OBJ.

Ejemplo:

```sql
-- PBI_SEG_CLI_VNE_Q004
SELECT version, MEASURE(venta_neta), MEASURE(venta_facturada)
FROM gold.mv_seguimiento_clientes_pbi
WHERE infoprovider = 'ZBOKCOPA' AND organizacion_ventas = 'ES10' AND anio BETWEEN 2022 AND 2025
  AND coalesce(cliente, '') <> '0000001727' AND coalesce(grupo_clientes, '') <> '20'
  AND coalesce(grupo_vendedores, '') NOT IN ('413', '419')
GROUP BY ALL
```

## mv_seguimiento_clientes_mensual (Seguimiento mensual de clientes)

Grupo «Seguimiento mensual de clientes» de la pestaña Agrupaciones: por cliente y mes, unidades y ventas del año anterior frente a las estimadas y al objetivo del año actual.

Queries de BW que replica: `VT_SEGUIMIENTO_CLIE_MOPT_VNE`, `VT_SEGUIMIENTO_CLIENTES_MOPT`.

Dimensiones:
- `infoprovider`: Parte del multicubo. Cubo de BW de la fila: ZBOKCOPA (CO-PA y ventas estimadas) o ZDSBCOPA (altas de plan). Las queries de ZBOKCOPA filtran ZBOKCOPA; las de ZMSCOPA cogen los dos.
- `anio`: Año. Año natural (BW 0CALYEAR).
- `mes`: Mes. Mes natural (BW 0CALMONTH2). Agrupar por mes para replicar el coste de la venta de BW.
- `anio_mes`: Año y mes. AAAAMM (BW 0CALMONTH).
- `version`: Versión. # = real, 000 = previsión, 001 = objetivo, 010 = OBSOLETA (BW 0VERSION).
- `sociedad`: Sociedad. BW 0COMP_CODE.
- `sociedad_texto`: Sociedad Texto. Origen: sap_proxy_dim_sociedad.nam_sociedad.
- `organizacion_ventas`: Organización de ventas. BW 0SALESORG.
- `organizacion_ventas_texto`: Organización de ventas Texto. Origen: sap_proxy_dim_org_ventas.des_organizacion_ventas.
- `canal`: Canal de distribución. BW 0DISTR_CHAN.
- `canal_texto`: Canal de distribución Texto. Origen: sap_proxy_dim_org_ventas.des_canal_distribucion.
- `cliente`: Cliente. BW 0CUSTOMER (10 dígitos con ceros, p. ej. '0000001727').
- `cliente_texto`: Cliente Texto. Origen: sap_proxy_dim_cliente.nam_cliente.
- `cliente_area_ventas`: Cliente del área de ventas. BW 0CUST_SALES.
- `cliente_area_ventas_texto`: Cliente del área de ventas Texto. Origen: sap_proxy_dim_cliente.nam_cliente.
- `grupo_vendedores`: Grupo de vendedores. BW 0CUST_SALES__0SALES_GRP.
- `grupo_vendedores_texto`: Grupo de vendedores Texto. Origen: sap_proxy_dim_cliente_area_ventas.des_grupo_vendedores, solo si el código del cliente en el área de ventas coincide con el de la fila.
- `oficina_ventas`: Oficina de ventas. BW 0CUST_SALES__0SALES_OFF.
- `oficina_ventas_texto`: Oficina de ventas Texto. Origen: sap_proxy_dim_cliente_area_ventas.des_oficina_ventas, solo si el código del cliente en el área de ventas coincide con el de la fila.
- `material`: Material. BW 0MATERIAL (18 dígitos con ceros).
- `material_texto`: Material Texto. Origen: sap_proxy_dim_material.des_material.
- `tipo_material`: Tipo de material. BW 0MATERIAL__0MATL_TYPE (FERT, HAWA…); vacío = sin material o sin tipo («Sin asignar» en BW).
- `tipo_material_texto`: Tipo de material Texto. Origen: sap_proxy_dim_material.des_tipo_material.
- `segmento`: Segmento. BW ZSEGMEN.
- `segmento_texto`: Segmento Texto. Origen: columna des_segmento de la fuente.
- `marca`: Marca. Marca de la línea de CO-PA (BW YCOPAPH1). En el cubo es `ref_marca`.
- `marca_texto`: Marca Texto. Origen: columna des_marca de la fuente. DOMESTOS, CIF y KH-7 salen aquí.
- `submarca`: Submarca. Submarca (BW YCOPAPH2). En el cubo es `ref_submarca`.
- `submarca_texto`: Submarca Texto. Origen: columna des_submarca de la fuente.
- `variedad`: Variedad. BW YCOPAPH3. En el cubo es `ref_variedad`.
- `variedad_texto`: Variedad Texto. Origen: columna des_variedad de la fuente.

Medidas (con `MEASURE()`):
- `unidades_totales`: Unidades totales. Unidades totales (facturadas + sin cargo). Tipos de registro F y B. BW YCOVVQ00 (ZRKF_UNIDAD_TOTALES, RCUNFAC_1); en las queries de cuenta de resultados, solo MKT_CUENTA_RESULT_C_P_OPT y MKT_CUENTA_RES_DPCT_UN la enseñan como fila «Unidades totales»; las demás enseñan unidades_facturadas.
- `unidades_reales`: Unidades reales. BW SEL_UNID_REAL (unidades totales, versión real).
- `unidades_objetivo`: Unidades objetivo. BW SEL_UN_OBJ (unidades totales, versión objetivo).
- `cantidad_estimada`: Cantidad estimada. BW RCUNEST_1 = YSDUDPED + 0CML_OR_QTY (0CML_OR_QTY no llega a ZBOKCOPA: 0).
- `importe_pedido`: Importe de pedido. BW YSDIMPPED (FACT EST de VT_SEGUIMIENTO).
- `venta_neta_estimada`: Venta neta estimada. BW ZVNETAEST. Al sumar, solo materiales cuyo código sin ceros empieza por 5 (`TRIM(LEADING '0' FROM material) LIKE '5%'`). Si empieza por 3, por 9 o por cualquier otro dígito, queda fuera: no suma ni venta neta ni unidades.
- `venta_facturada`: Venta facturada. BW RCVTACOPA_OPT (ZVENTFACT).
- `venta_real`: Venta real. BW SEL_VENTA_REAL (venta facturada, real; «Importe Facturado» de las PBI_SEG).
- `venta_objetivo`: Venta objetivo. BW SEL_VNTOBJ_OPT (venta facturada restringida, objetivo).
- `venta_neta_restringida`: Venta neta restringida. BW ZRKF_ZBOKCOPA_009 (fila «Venta Neta» de la cuenta de resultados).
- `venta_neta_real`: Venta neta real. BW SEL_VENTA_NETA_REAL.
- `venta_neta_objetivo`: Venta neta objetivo. BW SEL_VTA_NT_OBJ.

Ejemplo:

```sql
-- VT_SEGUIMIENTO_CLIE_MOPT_VNE: 2025 (año menor) y 2026 (año mayor), enero a septiembre
SELECT anio, mes, MEASURE(unidades_reales), MEASURE(venta_real), MEASURE(venta_neta_real),
       MEASURE(unidades_objetivo), MEASURE(venta_objetivo), MEASURE(venta_neta_objetivo), MEASURE(venta_neta_estimada)
FROM gold.mv_seguimiento_clientes_mensual
WHERE infoprovider = 'ZBOKCOPA' AND sociedad = 'ES10' AND anio IN (2025, 2026) AND mes BETWEEN 1 AND 9
GROUP BY ALL
-- UN EST: MEASURE(cantidad_estimada) con tipo_material IN ('FERT', 'HAWA')
```

## mv_transporte (Gastos de transporte)

Grupo «Gastos de transporte» de la pestaña Agrupaciones: coste de transporte, kilos, entregas y posiciones, por tipo de distribución (directa / operador logístico), transportista, ruta y destino.

Queries de BW que replica: `TRANS04`, `TRANS07`, `TRANS07_BO`, `TRANS08`, `TRANS05`.

Dimensiones:
- `anio`: Año. Año de la salida de mercancía planificada (BW 0CALYEAR de 0GI_DATE).
- `mes`: Mes. Mes de la salida de mercancía planificada.
- `anio_mes`: Año y mes. AAAAMM (BW 0CALMONTH).
- `origen`: Origen de la fila. ENTREGA (posición de entrega con peso) o COSTE (reparto de un coste de transporte).
- `entrega`: Entrega. BW 0DELIV_NUMB.
- `clase_entrega`: Clase de entrega. BW 0DEL_TYPE.
- `clase_transporte`: Clase de transporte. BW 0SHTYP.
- `tipo_posicion_coste`: Tipo de posición de coste. BW 0FCITEMTYP (tras el user exit de KH); vacío = «Sin asignar».
- `ruta`: Ruta. BW 0ROUTE.
- `ruta_texto`: Ruta Texto. Origen: sap_proxy_dim_ruta.des_ruta.
- `punto_expedicion`: Punto de expedición. BW 0SHIP_POINT.
- `punto_expedicion_texto`: Punto de expedición Texto. Origen: sap_proxy_dim_punto_expedicion.des_punto_expedicion.
- `tipo_distribucion`: Tipo de distribución. DI directa (propio), OL operador logístico (ajeno). BW CP_ROUTE__CTIP_DIS.
- `transportista`: Transportista. BW 0FORWAGENT.
- `transportista_texto`: Transportista Texto. Origen: sap_proxy_dim_proveedor.nam_proveedor.
- `agente`: Agente de transporte. BW CAGENTETR.
- `destinatario`: Destinatario. BW 0SHIP_TO.
- `destinatario_texto`: Destinatario Texto. Origen: sap_proxy_dim_cliente.nam_cliente.
- `pais_destinatario`: País del destinatario. BW 0SHIP_TO__0COUNTRY.
- `destinatario_interno`: Destinatario interno o entregas. Interno = destinatarios propios de KH (almacenes AL_*, 1726, 1727, 3143, 3365); Entregas = el resto. Estructura «Entregas / Interno» de TRANS07 (y filtro de TRANS04).
- `destinatario_interno_trans08`: Destinatario interno o entregas de TRANS08. Como destinatario_interno pero sin el 3365 (TRESSA): así lo tiene TRANS08.
- `material`: Material. BW 0MATERIAL.
- `material_texto`: Material Texto. Origen: sap_proxy_dim_material.des_material.
- `grupo_articulos`: Grupo de artículos. BW 0MATERIAL__0MATL_GROUP.
- `grupo_articulos_texto`: Grupo de artículos Texto. Origen: sap_proxy_dim_material.des_grupo_articulos.
- `organizacion_ventas`: Organización de ventas. BW 0SALESORG.
- `organizacion_ventas_texto`: Organización de ventas Texto. Origen: sap_proxy_dim_org_ventas.des_organizacion_ventas.
- `punto_salida`: Punto de salida. BW 0DEPPOINT.

Medidas (con `MEASURE()`):
- `coste`: Coste de transporte. BW 0FCNETVALUE (valor neto de gastos de porte). «Total coste» / «Coste Total».
- `coste_directo`: Coste directo. Coste con tipo de distribución DI (Coste entregado propio de TRANS07_BO). OJO: en TRANS04 la columna «Coste Directo» de BW no tiene restricción y es igual al total (descuido de BW).
- `coste_operador_logistico`: Coste operador logístico. Coste con tipo de distribución OL (Coste OL / Coste entregado ajeno).
- `kilos`: Kilos. BW 0GRS_WGT_DL (peso bruto de la entrega en kg). «Total kilos».
- `kilos_directos`: Kilos directos. Kgs Directos / Total kilos propios.
- `kilos_operador_logistico`: Kilos operador logístico. Kgs Oper.Log / Total kilos ajenos.
- `entregas`: Número de entregas. BW «Nº entregas» (CKF = 1 con agregación de excepción «contar valores ≠ 0» por 0DELIV_NUMB).
- `entregas_directos`: Número de entregas directos. Nº entregas Directos.
- `entregas_operador_logistico`: Número de entregas operador logístico. Nº entregas Oper.Log.
- `posiciones`: Número de posiciones. BW 0NO_DEL_IT (posiciones de entrega). «Nº posiciones total».
- `posiciones_directos`: Número de posiciones directos. Nº posiciones Directos.
- `posiciones_operador_logistico`: Número de posiciones operador logístico. Nº posiciones Oper.Log.
- `posiciones_distintas`: Número de posiciones distintas. BW SEL_20150610072102 «Nº posiciones» (contador por CENTR_POS ≠ #).
- `pct_kilos_directos`: % Kilos directos. % Dir.
- `pct_kilos_operador_logistico`: % Kilos operador logístico. % OL.
- `coste_tonelada`: Coste por tonelada. Coste/tn / Coste Total/TM.
- `coste_tonelada_directo`: Coste por tonelada directo. Coste/tn Directo / Coste entregado propio/TM.
- `coste_tonelada_operador_logistico`: Coste por tonelada operador logístico. Coste/tn OL / Coste entregado ajeno/TM.

Ejemplo:

```sql
-- TRANS04 2025 por mes
SELECT mes, MEASURE(kilos), MEASURE(coste), MEASURE(coste_tonelada), MEASURE(entregas), MEASURE(posiciones)
FROM gold.mv_transporte
WHERE anio = 2025 AND coalesce(clase_entrega, '') NOT IN ('ZLR', 'YNL')
  AND coalesce(tipo_posicion_coste, '') IN ('Y000', 'Y001', 'Y200', '', 'Y300', 'Y003', 'Y002')
  AND coalesce(ruta, '') <> 'OI0000' AND coalesce(punto_expedicion, '') <> 'PT10'
  AND destinatario_interno = 'Entregas' AND coalesce(clase_transporte, '') NOT IN ('Y003', 'Y001')
GROUP BY ALL
```

## mv_costes_co (Costes por orden y centro de coste)

Grupo «Costes por orden y centro de coste» de la pestaña Agrupaciones: costes reales frente a plan (previsión u objetivo) y su desviación, por mes y acumulados, por orden (marketing, trade) o por centro de coste.

Queries de BW que replica: `ZCO_OM_CCA_Q0001`, `ZCO_OM_CCA_Q0001_1`, `PBI_OM_CCA_Q0001`, `ZMKT_COSTES2`, `ZMKT_COSTES3`, `ZTRD_COSTES2`, `ZTRD_COSTES3`.

Dimensiones:
- `en_0cca_c11`: Está en 0CCA_C11. True = la fila está también en el cubo 0CCA_C11 (centros de coste); las queries de 0CCA_C11 filtran true.
- `solo_moneda_sociedad`: Solo en moneda de la sociedad en BW. True = plan o compromiso de órdenes: en BW solo existe en el tipo de moneda 10. Las queries con 0CURTYPE = 20 filtran false.
- `sociedad_co`: Sociedad CO. BW 0CO_AREA.
- `sociedad_co_texto`: Sociedad CO Texto. Origen: sap_proxy_dim_sociedad_co.nam_sociedad_co.
- `sociedad`: Sociedad. BW 0COMP_CODE.
- `sociedad_texto`: Sociedad Texto. Origen: sap_proxy_dim_sociedad.nam_sociedad.
- `ejercicio`: Ejercicio. BW 0FISCYEAR (= año natural).
- `periodo`: Periodo. BW 0FISCPER3 (1-12 = mes). Para los acumulados de BW: WHERE periodo <= N.
- `version`: Versión. BW 0VERSION: 000 real y plan de previsión, 001 objetivo.
- `tipo_valor`: Tipo de valor. BW 0VTYPE: 010 real, 020 plan.
- `estadistico`: Indicador estadístico. BW 0VTSTAT (las medidas solo usan 0).
- `centro_coste`: Centro de coste. BW 0COSTCENTER (10 dígitos con ceros).
- `centro_coste_texto`: Centro de coste Texto. Origen: sap_proxy_dim_centro_coste.nam_centro_coste.
- `orden`: Orden. BW 0COORDER.
- `orden_texto`: Orden Texto. Origen: sap_proxy_dim_orden.des_orden.
- `jerarquia_orden`: Jerarquía de órdenes MKT-TRD. Nodo de la jerarquía de órdenes MKT-TRD de BW: MARKETING o TRADE (por rango de número de orden).
- `jerarquia_orden_plan`: Jerarquía de órdenes ORD_PLAN. Nodo de la jerarquía ORD_PLAN de BW.
- `clase_coste`: Clase de coste. BW 0COSTELMNT (10 dígitos con ceros).
- `clase_coste_texto`: Clase de coste Texto. Origen: sap_proxy_dim_clase_coste.des_clase_coste.
- `documento_co`: Documento CO. BW 0CO_DOC_NO (solo real).
- `material`: Material. BW 0MATERIAL.
- `material_texto`: Material Texto. Origen: sap_proxy_dim_material.des_material.
- `marca`: Marca. Marca de la orden según CO-PA (BW YCOPAPH1).
- `tipo_objeto_interlocutor`: Tipo de objeto interlocutor. BW 0PIOBJSV: tipo de objeto interlocutor (0CCT centro de coste, 0COR orden…). ZTRD_COSTES3 excluye 0COR.

Medidas (con `MEASURE()`):
- `importe`: Importe. BW 0AMOUNT (moneda de la sociedad CO), sin restricciones.
- `costes_reales`: Costes reales. BW 0CCA_C11_RK002 / ZCCA_C11_RK002_1 «Costes reales»: 0METYPE 1000, 0DB_CR_IND S, 0VTSTAT #, 0VTYPE 10, versión 0 y documento CO informado.
- `costes_reales_sin_documento`: Costes reales sin documento CO. BW ZCCA_C11_RK002_5 «Costes reales» de ZTRD_COSTES3: como costes_reales pero sin exigir documento CO.
- `costes_plan_prevision`: Costes plan previsión. BW ZCCA_C11_RK001_1 «Costes plan (vv)» con la variable VERSION = 0 (previsión).
- `costes_plan_objetivo`: Costes plan objetivo. BW ZCCA_C11_RK001_1 «Costes plan (vv)» con la variable VERSION = 1 (objetivo).
- `desviacion`: Desviación. BW Desv. (abs) = reales − plan, con el plan de previsión.
- `desviacion_objetivo`: Desviación sobre objetivo. BW Desv. (abs) con el plan objetivo.
- `pct_desviacion`: % Desviación. BW Desv. (%) = reales % plan (BEx %: (A − B) / |B| × 100), plan de previsión.
- `pct_desviacion_objetivo`: % Desviación sobre objetivo. BW Desv. (%) con el plan objetivo.

Ejemplo:

```sql
-- ZMKT_COSTES2 2025, plan de previsión, por mes
SELECT periodo, MEASURE(costes_reales), MEASURE(costes_plan_prevision), MEASURE(desviacion), MEASURE(pct_desviacion)
FROM gold.mv_costes_co
WHERE ejercicio = 2025 AND jerarquia_orden = 'MARKETING' AND clase_coste NOT BETWEEN '0000640000' AND '0000649999'
GROUP BY ALL
```

## mv_precios_material (Evolución de precios por material)

Grupo «Evolución de precios por material» de la pestaña Agrupaciones: precio real de las entradas frente al precio estándar del cálculo de coste, por material y mes.

Queries de BW que replica: `BO_EP_MAT`, `BO_LEX_MAT`, `ZMM_PIP_Q001`.

Dimensiones:
- `origen`: Origen de la fila. Cubo de BW de la fila: C09 (cálculos de coste), C02 (ledger de materiales), C07, ZMMPREC.
- `sociedad`: Sociedad. BW 0COMP_CODE.
- `sociedad_texto`: Sociedad Texto. Origen: sap_proxy_dim_sociedad.nam_sociedad.
- `centro`: Centro. BW 0PLANT.
- `centro_texto`: Centro Texto. Origen: sap_proxy_dim_centro.nam_centro.
- `material`: Material. BW 0MATERIAL. Los precios se calculan por material: agrupar siempre por material.
- `material_texto`: Material Texto. Origen: sap_proxy_dim_material.des_material.
- `ejercicio`: Ejercicio. BW 0FISCYEAR.
- `periodo`: Periodo. BW 0FISCPER3 (= mes).
- `anio_mes`: Año y mes. AAAAMM (BW 0CALMONTH).
- `categoria_ml`: Categoría del ledger. BW 0CATEG (ZU = entradas).
- `componente_coste`: Componente de coste. BW 0COSTCOMP; vacío = «#» (filas sin componente).
- `componente_coste_texto`: Componente de coste Texto. Origen: sap_proxy_dim_componente_coste.des_componente_coste.
- `tipo_precio`: Tipo de precio. Solo ZMMPREC: tipo de precio (BW 0PRICE_TYPE, P02 = precio periódico).
- `tipo_proceso`: Tipo de proceso. Tipo de proceso del ledger (solo C02).

Medidas (con `MEASURE()`):
- `importe`: Importe. BW 0AMOUNT (solo C02).
- `diferencia_precio`: Diferencia de precio. BW 0PRICDIFF_S. (0PRICDIFF_M, 0EXRTDIFF_S y 0EXRTDIFF_M no están en el hecho: vacías en KH.)
- `cantidad`: Cantidad. BW 0QUANTITY.
- `cantidad_pedido`: Cantidad pedido. BW RR_CANTP «Cantidad Pedido» (0QUANTITY con 0COSTCOMP = #).
- `importe_fijo`: Importe fijo. BW 0AMOUNTFX.
- `importe_variable`: Importe variable. BW 0AMOUNTVR.
- `precio_estandar`: Precio estándar. BW RC100_1 «Precio estándar» = 0AMOUNTFX + 0AMOUNTVR (coste del cálculo liberado para su tamaño de lote).
- `tamano_lote`: Tamaño de lote. BW 0LOTSIZE_CM.
- `cantidad_plan`: Cantidad plan. BW 0PRDPLN_QTY.
- `tamano_lote_calculo`: Tamaño de lote del cálculo. BW RC101_1 «Tamaño del lote cc» (variable de fórmula VAR002 del material-centro) = tamaño de lote del cálculo de coste.
- `precio_real`: Precio real. BW RR104 «Precio real» = (0AMOUNT + diferencias) × tamaño de lote / Cantidad Pedido, solo entradas (0CATEG ZU). Por material.
- `precio_material`: Precio del material. BW 0PRICE_MAT de ZMMPREC (ZMM_PIP_Q001): precio del material por qty_base_precio unidades (en KH, 1.000). Por material y mes.
- `base_precio`: Base de precio. BW 0PRICE_BASE: cantidad a la que se refiere precio_material.
- `std_plan_base_100`: STD plan base 100. BW «STD PLAN Base 100» = precio real / precio estándar. Por material y mes.

Ejemplo:

```sql
-- BO_EP_MAT septiembre de 2025
SELECT material, MEASURE(precio_real), MEASURE(precio_estandar), MEASURE(std_plan_base_100)
FROM gold.mv_precios_material
WHERE sociedad = 'ES10' AND ejercicio = 2025 AND periodo = 9
GROUP BY ALL
```

## mv_pedidos (Pedidos: rechazos y cierre de unidades)

Queries sueltas de ISDANCOM (Análisis Comercial): repartos anulados por motivo de rechazo y cierre de unidades facturadas frente al presupuesto.

Queries de BW que replica: `VT_MOTIVO_RECHAZO`, `MK_CIERRE_UNIDAD_PRESU`, `PED_DIA_Q002`.

Dimensiones:
- `infoprovider`: Parte del multicubo. Parte del multicubo: ISDCOMERC (pedidos, entregas y facturas = fct_pedidos_sd) o ZBOKCOPA (líneas de CO-PA: plan).
- `tipo_fila`: Tipo de fila. Tipo de fila de fct_pedidos_sd (A1_FACTURA, A2_PEDIDO, B_FACTURA, C_FACTURA, RECHAZO…).
- `anio`: Año. BW 0CALYEAR.
- `mes`: Mes. BW 0CALMONTH2.
- `anio_mes`: Año y mes. AAAAMM (BW 0CALMONTH).
- `organizacion_ventas`: Organización de ventas. BW 0SALESORG.
- `organizacion_ventas_texto`: Organización de ventas Texto. Origen: sap_proxy_dim_org_ventas.des_organizacion_ventas.
- `canal_distribucion`: Canal de distribución. BW 0DISTR_CHAN.
- `canal_distribucion_texto`: Canal de distribución Texto. Origen: sap_proxy_dim_org_ventas.des_canal_distribucion.
- `sector`: Sector. BW 0DIVISION.
- `sector_texto`: Sector Texto. Origen: sap_proxy_dim_org_ventas.des_sector.
- `cliente_area_ventas`: Cliente del área de ventas. Cliente de 0CUST_SALES (10 dígitos con ceros).
- `cliente_area_ventas_texto`: Cliente del área de ventas Texto. Origen: sap_proxy_dim_cliente.nam_cliente.
- `oficina_ventas`: Oficina de ventas. BW 0CUST_SALES__0SALES_OFF.
- `grupo_vendedores`: Grupo de vendedores. BW 0CUST_SALES__0SALES_GRP.
- `pedido`: Pedido. BW 0DOC_NUMBER.
- `material`: Material. BW 0MATERIAL.
- `material_texto`: Material Texto. Origen: sap_proxy_dim_material.des_material.
- `grupo_articulos`: Grupo de artículos. BW 0MATL_GROUP.
- `grupo_articulos_texto`: Grupo de artículos Texto. Origen: sap_proxy_dim_material.des_grupo_articulos, solo si el código del maestro coincide con el de la fila.
- `marca`: Marca. BW 0MATERIAL__YCOPAPH1.
- `marca_texto`: Marca Texto. Origen: columna des_marca de la fuente.
- `motivo_rechazo`: Motivo de rechazo. BW 0REASON_REJ.
- `motivo_rechazo_texto`: Motivo de rechazo Texto. Origen: columna des_motivo_rechazo de la fuente.
- `version`: Versión. BW 0VERSION (solo líneas de ZBOKCOPA): 000 previsión, 001 objetivo, # real.

Medidas (con `MEASURE()`):
- `unidades_pedido`: Unidades de pedido. BW YSDUDPED (unidades de pedido).
- `unidades_entregadas`: Unidades entregadas. BW YSDUDENT (unidades de entrega).
- `unidades_facturadas`: Unidades facturadas. BW YSDUDFAC (unidades facturadas). «Cantidad Facturada» de MK_CIERRE_UNIDAD_PRESU.
- `unidades_rechazadas`: Unidades rechazadas. BW YSDUDREP (unidades de reparto anulado).
- `importe_rechazado`: Importe rechazado. BW YSDIMPREP (importe de reparto anulado).
- `unidades_presupuesto`: Unidades presupuesto. BW «Cantidad Objetivo» = NODIM(YCOVVQ00) con versión 0 (previsión). OJO: en BW sale de ZKCOPA02, que tiene el plan cargado varias veces (ver MK_CIERRE_UNIDAD_PRESU).
- `pct_consecucion`: % Consecución. BW «% Consec.» = unidades facturadas % presupuesto.

Ejemplo:

```sql
-- VT_MOTIVO_RECHAZO 2025 por mes y motivo
SELECT mes, motivo_rechazo, MEASURE(unidades_rechazadas), MEASURE(importe_rechazado)
FROM gold.mv_pedidos
WHERE anio = 2025 AND organizacion_ventas = 'ES10'
  AND NOT (organizacion_ventas = 'ES10' AND canal_distribucion = '10' AND sector = '10' AND cliente_area_ventas = '0000001727')
GROUP BY ALL
```

## mv_produccion (Órdenes de producción: consumos)

Query ZQRY_ZBWRESPBI (órdenes de producción para Power BI): cantidades necesarias, tomadas y entregadas de las órdenes de fabricación.

Queries de BW que replica: `ZQRY_ZBWRESPBI`.

Dimensiones:
- `anio`: Año. BW 0CALYEAR.
- `mes`: Mes. BW 0CALMONTH2.
- `anio_mes`: Año y mes. AAAAMM (BW 0CALMONTH).
- `orden`: Orden. BW 0PRODORDER (12 dígitos con ceros).
- `responsable_produccion`: Responsable de producción. BW 0PRODORDER__0PRODSCHED (responsable de control de producción: DP, EX, IN).
- `centro`: Centro. BW 0PRODORDER__0PLANT.
- `centro_texto`: Centro Texto. Origen: sap_proxy_dim_centro.nam_centro.
- `material`: Material. BW 0MATERIAL (componente de la reserva; vacío en la fila de cabecera de la orden).
- `material_texto`: Material Texto. Origen: sap_proxy_dim_material.des_material.
- `material_causante`: Material causante. BW ZCAUSANTE.
- `material_causante_texto`: Material causante Texto. Origen: sap_proxy_dim_material.des_material.
- `almacen`: Almacén. BW LGORT.
- `lote`: Lote. BW 0BATCH.

Medidas (con `MEASURE()`):
- `cantidad_necesaria`: Cantidad necesaria. BW 0REQ_QTY (cantidad necesaria en unidad de almacén).
- `cantidad_tomada`: Cantidad tomada. BW ZCTOMA (cantidad de toma).
- `cantidad_entrada`: Cantidad en unidad de entrada. BW 0OI_ERFMG (cantidad en unidad de medida de entrada).
- `cantidad_entregada`: Cantidad entregada. BW 0PDLV_QTY (cantidad entregada de la orden; fila de cabecera).
- `cantidad_base`: Cantidad base. BW ZCANBASE (cantidad base de la orden; fila de cabecera).

Ejemplo:

```sql
-- ZQRY_ZBWRESPBI 2025, responsable DP, por orden
SELECT orden, material, MEASURE(cantidad_necesaria), MEASURE(cantidad_tomada), MEASURE(cantidad_entregada)
FROM gold.mv_produccion
WHERE anio = 2025 AND responsable_produccion = 'DP'
GROUP BY ALL
```

## mv_precios_componente (Precios del material por componente)

Query ZQRY_COSTES_MATERIAL_2 (precios del material por conceptos): precio estándar, precio periódico (Pip) y precio real por componente de coste.

Queries de BW que replica: `ZQRY_COSTES_MATERIAL_2`, `ZQRY_COSTES_MATERIAL_2`.

Dimensiones:
- `origen`: Origen de la fila. DSO de BW: ZDSOANPR (entradas del ledger por componente) o ZMATCOST (desglose del precio).
- `sociedad`: Sociedad. BW 0COMP_CODE.
- `sociedad_texto`: Sociedad Texto. Origen: sap_proxy_dim_sociedad.nam_sociedad.
- `centro`: Centro. Ámbito de valoración.
- `centro_texto`: Centro Texto. Origen: sap_proxy_dim_centro.nam_centro.
- `material`: Material. BW 0MATERIAL. «Real» se calcula por material y componente: agrupar siempre por los dos.
- `material_texto`: Material Texto. Origen: sap_proxy_dim_material.des_material.
- `ejercicio`: Ejercicio. BW 0FISCYEAR.
- `periodo`: Periodo. BW 0FISCPER3 (= mes).
- `componente_coste`: Componente de coste. BW 0COSTCOMP (01009 Mercaderías, 01010 Materia prima…).
- `componente_coste_texto`: Componente de coste Texto. Origen: sap_proxy_dim_componente_coste.des_componente_coste.
- `material_componente`: Material y componente. Material y componente juntos: para sumar «Real» de varios materiales (se calcula en cada par y se suma fuera).
- `tipo_precio`: Tipo de precio. BW 0PRICE_TYPE (S estándar, V periódico).
- `nivel_coste`: Nivel de coste. BW 0COSTLEVEL (vacío = coste total; X = niveles inferiores).

Medidas (con `MEASURE()`):
- `importe_entradas`: Importe de las entradas. BW ZIMP (importe de las entradas del periodo en el componente).
- `cantidad_entregada`: Cantidad entregada. BW 0PDLV_QTY (repetida en cada componente: no sumar entre componentes).
- `cantidad_traspasos`: Cantidad de traspasos. BW ZCANTRAS (repetida en cada componente).
- `precio_real`: Precio real. BW «Real» = ZIMP / (0PDLV_QTY + ZCANTRAS) × 1000, por material y componente.
- `precio_estandar`: Precio estándar. BW «Precio estándar» = 0AMOUNT con 0COSTLEVEL # y 0PRICE_TYPE S.
- `pip`: Precio interno periódico. BW «Pip» = 0AMOUNT con 0COSTLEVEL # y 0PRICE_TYPE V (precio interno periódico).

Ejemplo:

```sql
-- ZQRY_COSTES_MATERIAL_2, septiembre de 2025, un material
SELECT componente_coste, MEASURE(precio_estandar), MEASURE(pip), MEASURE(precio_real)
FROM gold.mv_precios_componente
WHERE ejercicio = 2025 AND periodo = 9 AND material = '000000000000503241'
GROUP BY ALL
```

## mv_entregas (Movimientos de distribución (entregas))

Query TRANS05 (KPI movimientos de distribución): kilos, unidades y palets de las entregas con transporte finalizado.

Queries de BW que replica: `TRANS05`.

Dimensiones:
- `anio_fin_transporte`: Año de fin del transporte. Año de la fecha real de fin del transporte (VTTK.DATEN) · BW 0DTSHP_EACT.
- `mes`: Mes. Mes de la salida de mercancía planificada (LIKP.WADAT) · BW 0CALMONTH2.
- `anio_mes`: Año y mes. AAAAMM de la salida de mercancía planificada · BW 0CALMONTH.
- `clase_transporte`: Clase de transporte. Clase del transporte de la entrega (VTTK.SHTYP) · BW 0DELIV_NUMB__0SHTYP; vacía si no tiene transporte.
- `clase_entrega`: Clase de entrega. BW 0DEL_TYPE.
- `status_salida_mercancia`: Estado de la salida de mercancías. BW 0GOODSMV_ST (C = salida de mercancías contabilizada).
- `ruta`: Ruta. BW 0ROUTE.
- `ruta_texto`: Ruta Texto. Origen: sap_proxy_dim_ruta.des_ruta.
- `punto_expedicion`: Punto de expedición. BW 0SHIP_POINT.
- `punto_expedicion_texto`: Punto de expedición Texto. Origen: sap_proxy_dim_punto_expedicion.des_punto_expedicion.
- `destinatario`: Destinatario. BW 0SHIP_TO.
- `destinatario_texto`: Destinatario Texto. Origen: sap_proxy_dim_cliente.nam_cliente.
- `destinatario_interno`: Destinatario interno o entregas. Interno = destinatarios propios de KH que TRANS05 excluye (AL_*, 1726, 1727, 3143); Entregas = el resto.
- `tipo_distribucion`: Tipo de distribución. DI directa, OL operador logístico · BW CP_ROUTE__CTIP_DIS.
- `organizacion_ventas`: Organización de ventas. BW 0SALESORG.
- `organizacion_ventas_texto`: Organización de ventas Texto. Origen: sap_proxy_dim_org_ventas.des_organizacion_ventas.
- `material`: Material. BW 0MATERIAL.
- `material_texto`: Material Texto. Origen: sap_proxy_dim_material.des_material.

Medidas (con `MEASURE()`):
- `kilos`: Kilos. BW 0DEL_GR_WT «Total Kgs distribución»: peso total de la entrega (LIKP.BTGEW), una vez por entrega.
- `kilos_directos`: Kilos directos. Kgs Directos (tipo de distribución DI).
- `kilos_operador_logistico`: Kilos operador logístico. Kgs Oper.Log. (tipo de distribución OL).
- `unidades`: Unidades. BW 0ACT_DL_QTY «Total unidades».
- `unidades_picking`: Unidades por picking. BW ZZCANTPCK «Unidades p/picking».
- `unidades_completo`: Unidades por completo. BW ZZCANTENT «Unidades p/completo».
- `palets_completos`: Número de palets completos. BW RNUM_PALC «Nº palets uns p/completo».
- `palets`: Número de palets. BW RNUM_PAL «Nº palets totales».

Ejemplo:

```sql
-- TRANS05 2025 por mes
SELECT mes, MEASURE(kilos), MEASURE(kilos_directos), MEASURE(unidades), MEASURE(palets)
FROM gold.mv_entregas
WHERE anio_fin_transporte = 2025 AND coalesce(clase_transporte, '') NOT IN ('', 'Y001', 'Y003')
  AND coalesce(clase_entrega, '') NOT IN ('ZLR', 'LB') AND status_salida_mercancia = 'C'
  AND coalesce(ruta, '') <> 'OI0000' AND coalesce(punto_expedicion, '') <> 'ES13' AND destinatario_interno = 'Entregas'
GROUP BY ALL
```

## mv_evolucion_stock (Evolución de stocks (MD04))

Query DS_EVSTOCK_001 «Evolución Stocks PBI» sobre el multicubo ZPRODPLANIF: evolución del stock por semana a partir de la lista de necesidades MRP (MD04) y del stock actual. Todas las restricciones de semana son relativas a hoy.

Queries de BW que replica: `DS_EVSTOCK_001`, `DS_EVSTOCK_001`.

Dimensiones:
- `semana`: Semana. Semana ISO AAAASS de la fecha del elemento (BW 0CALWEEK). En el stock: semana actual (stock de hoy) o semana anterior (stock al cierre).
- `semanas_desde_hoy`: Semanas desde hoy. Semanas entre la semana del elemento y la actual: 0 = semana actual (BW V_SEMACT / 0CWEEK), 1 = la siguiente, −1 = la anterior.
- `lunes_semana`: Lunes de la semana. Lunes de la semana del elemento (para ordenar y para Power BI).
- `fecha`: Fecha del elemento. Fecha del elemento MRP (MDEZ.DAT00; BW 0CALDAY). En el stock: hoy o el domingo anterior.
- `origen`: Origen de la fila. Parte del multicubo: ZMD04 (lista MRP) o 0IC_C03 (stock).
- `material`: Material. BW 0MATERIAL.
- `des_material`: Texto del material.
- `centro`: Centro. BW 0PLANT.
- `centro_texto`: Centro Texto. Origen: sap_proxy_dim_centro.nam_centro.
- `almacen`: Almacén. BW 0STOR_LOC; vacío = sin almacén (BW #).
- `tipo_elemento`: Tipo de elemento MRP. Indicador del elemento MRP (MDEZ.DELKZ; BW Z_MRPIND): WB, SH, PP, SB, BB, VC, VJ, AR, FE, PA, LA, BE, BA, RP.
- `elemento`: Elemento MRP. Texto del elemento MRP (BW Z_MRPABR): Stock, StocSg, NecPPl, NecSec, NecSC, OrdClt, Entr., ResOrd, OrdFab, OrdPrv, AvConf, RepPed, SolPed, Devol.
- `detalle_elemento`: Detalle del elemento MRP. Datos del elemento MRP (MDEZ.EXTRA; BW Z_MRPELM). En las previsiones (NecPPl) es la versión, VSF.
- `tipo_material`: Tipo de material. BW 0MATERIAL__0MATL_TYPE (FERT, HAWA…).
- `marca`: Marca. BW 0MATERIAL__YCOPAPH1 (nivel 1 de la jerarquía de producto CO-PA).
- `des_marca`: Texto de la marca.
- `submarca`: Submarca. BW 0MATERIAL__YCOPAPH2.
- `grupo_articulos`: Grupo de artículos. BW 0MATERIAL__0MATL_GROUP.

Medidas (con `MEASURE()`):
- `limite`: Limite. Constante 6.350 de la query (fórmula =6350).
- `previsiones_necppl`: Previsiones (NecPPI). Necesidades primarias planificadas (NecPPl, versión VSF) de 4 semanas antes a 26 después de la actual.
- `previsiones_necsec`: Previsiones (NecSec). Necesidades secundarias (NecSec), semanas −4 a +26.
- `previsiones_necsc`: Previsiones (NecSC). Necesidades de subcontratación (NecSC), semanas −4 a +26.
- `previsiones`: Previsiones. NecPPl + NecSec + NecSC.
- `previsiones_4sem_obsoleto`: Previsiones (4 sem) obsoleto. NecPPl VSF de las 4 semanas anteriores a la actual (con el filtro de semanas de la query sale 0).
- `previsiones_necppl_pal`: Previsiones (NecPPI) (PAL). Como previsiones_necppl, en palets.
- `previsiones_necsec_pal`: Previsiones (NecSec) (PAL). En palets.
- `previsiones_necsc_pal`: Previsiones (NecSC) (PAL). En palets.
- `previsiones_pal`: Previsiones (PAL). Suma de las tres en palets.
- `previsiones_pal_obsoleto`: Previsiones (PAL) obsoleto. NecPPl y NecSec con detalle VSF (en la práctica solo NecPPl), semanas −4 a +26, en palets.
- `previsiones_4sem_pal_obsoleto`: Previsiones (4 sem) (PAL) obsoleto. Lo mismo en las 4 semanas anteriores, en palets.
- `ventas`: Ventas. Entregas (Entr.), pedidos de cliente (OrdClt) y reservas de orden (ResOrd), de la semana actual a +26.
- `ventas_pal`: Ventas (PAL). En palets.
- `fabricacion_fert`: Fabricación FERT. Órdenes de fabricación, previsionales, confirmaciones y repartos de pedido (OrdFab, OrdPrv, AvConf, RepPed) de materiales FERT, semanas 0 a +26. Sin solicitudes de pedido.
- `fabricacion_hawa`: Fabricación HAWA. Lo mismo más las solicitudes de pedido (SolPed), materiales HAWA.
- `fabricacion_resto`: Fabricación Resto. Como HAWA, materiales que no son FERT ni HAWA (con el filtro de la query sale 0).
- `fabricacion`: Fabricación. FERT + HAWA + resto.
- `fabricacion_fert_pal`: Fabricación FERT (PAL). En palets. Ojo: esta sí incluye SolPed (la de unidades no).
- `fabricacion_hawa_pal`: Fabricación HAWA (PAL). En palets.
- `fabricacion_resto_pal`: Fabricación Resto (PAL). En palets.
- `fabricacion_pal`: Fabricación (PAL). .
- `movimientos`: Movimientos. Previsiones + ventas + fabricación.
- `stock_inicial`: Stock Inicial. Elemento Stock de la MD04 (stock de los almacenes que planifica el MRP). BW la enseña con el signo cambiado (propiedad «invertir signo» de la query); aquí va con el signo de SAP.
- `stock_inicial_pal`: Stock Inicial (PAL). En palets. BW la enseña con el signo cambiado (propiedad «invertir signo» de la query); aquí va con el signo de SAP.
- `stock_seguridad`: Stock Seg. Stock de seguridad (StocSg, negativo en la MD04). BW la enseña con el signo cambiado (propiedad «invertir signo» de la query); aquí va con el signo de SAP.
- `stock_seguridad_pal`: Stock Seg (PAL). En palets. BW la enseña con el signo cambiado (propiedad «invertir signo» de la query); aquí va con el signo de SAP.
- `stock_disp`: Stock Disp. Suma de la cantidad disponible de cada elemento (MDEZ.MNG02; BW Z_SCRQTY, que en BW también suma). BW la enseña con el signo cambiado (propiedad «invertir signo» de la query); aquí va con el signo de SAP.
- `stock_disp_pal`: Stock Disp (PAL). (la primera de las dos): en palets, sin restricción de semana. BW la enseña con el signo cambiado (propiedad «invertir signo» de la query); aquí va con el signo de SAP.
- `stock_disp_sem_act`: Stock Disp Sem Act. Disponible de la semana actual. BW la enseña con el signo cambiado (propiedad «invertir signo» de la query); aquí va con el signo de SAP.
- `stock_disp_sem_act_pal`: Stock Disp (PAL). (la segunda): disponible de la semana actual en palets. BW la enseña con el signo cambiado (propiedad «invertir signo» de la query); aquí va con el signo de SAP.
- `stock_disp_sem_1`: Stock Disp Sem 1. Disponible de la semana siguiente.
- `stock_disp_sem_2`: Stock Disp Sem 2. .
- `stock_disp_sem_3`: Stock Disp Sem 3. .
- `stock_disp_sem_4`: Stock Disp Sem 4. .
- `stk_disp_s1`: STK Disp S1. El de la semana 1 o, si es 0, el de la semana actual.
- `stk_disp_s2`: STK Disp S2. El de la semana 2 o, si es 0, STK Disp S1.
- `stk_disp_s3`: STK Disp S3. El de la semana 3 o, si es 0, STK Disp S1 (así está en BW; lo lógico sería S2).
- `stk_disp_s4`: STK Disp S4. El de la semana 4 o, si es 0, STK Disp S3.
- `stock_disp_calc`: Stock Disp Calc. Semana actual + S1 + S2 + S3 + S4 (oculta en la query).
- `stock_act`: Stock Act. Stock valorado de hoy del centro ES10 (BW 0VALSTCKQTY, semana actual), todos los almacenes.
- `stock`: Stock. Stock valorado al cierre de la semana anterior, centro ES10 (con el filtro de semanas de la query sale 0).
- `stock_es19`: Stock (ES19). Lo mismo, almacén ES19.
- `stock_wmbq`: Stock (WMBQ). Lo mismo, almacén WMBQ.
- `stock_sa`: Stock (SA). Lo mismo, sin almacén.
- `stock_pal`: Stock (PAL). (la segunda): stock al cierre de la semana anterior, ES10, en palets.
- `stock_wm01_pal`: Stock (PAL). (la primera): lo mismo, solo el almacén WM01.
- `stock_material`: Stock Material. Stock actual + fabricación + ventas + NecPPl − previsiones 4 sem + stock de seguridad − stock sin almacén. En BW esta columna es ACUMULADA por semanas (cada semana suma las anteriores); aquí es el valor de cada semana: para el acumulado, sumar las semanas en orden (en DAX, un acumulado por lunes_semana).
- `stock_material_total`: Stock Material Total. Fabricación + ventas + NecPPl (oculta en la query).
- `stock_total`: Stock Total. Stock de la semana anterior − sin almacén + fabricación + ventas + NecPPl − previsiones 4 sem. En BW esta columna es ACUMULADA por semanas (cada semana suma las anteriores); aquí es el valor de cada semana: para el acumulado, sumar las semanas en orden (en DAX, un acumulado por lunes_semana).
- `stock_total_pal`: Stock Total (PAL). Stock (PAL) + fabricación (PAL) + ventas (PAL) + previsiones (PAL) obsoleto − previsiones 4 sem (PAL). En BW esta columna es ACUMULADA por semanas (cada semana suma las anteriores); aquí es el valor de cada semana: para el acumulado, sumar las semanas en orden (en DAX, un acumulado por lunes_semana).
- `stock_material_total_pal`: Stock Material Total (PAL). En BW tiene la misma fórmula que Stock Total (PAL). En BW esta columna es ACUMULADA por semanas (cada semana suma las anteriores); aquí es el valor de cada semana: para el acumulado, sumar las semanas en orden (en DAX, un acumulado por lunes_semana).

Ejemplo:

```sql
-- DS_EVSTOCK_001: semana actual y 26 siguientes, por semana
SELECT semana, MEASURE(previsiones), MEASURE(ventas), MEASURE(fabricacion), MEASURE(stock_disp), MEASURE(stock_material)
FROM gold.mv_evolucion_stock
WHERE semanas_desde_hoy BETWEEN 0 AND 26 AND tipo_material IN ('FERT', 'HAWA')
  AND marca NOT IN ('00004', '00005', '00007', '00008', '00009', '00010', '00011', '00012') AND coalesce(material, '') <> ''
GROUP BY semana ORDER BY semana
```
