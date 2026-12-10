---
name: kh_queries_bw_diferencias
description: >-
  Qué había en BW y cómo está en Databricks, con el motivo de cada diferencia. Cargar cuando una cifra no coincide con BW.
metadata:
  category: data
  agent: null
  display-name: "Diferencias BW y Databricks"
---

# BW frente a Databricks

> Generado a partir de la documentación del modelo (descripciones acordadas con KH, metric views y queries de BW validadas). 

Qué había en BW, cómo está en Databricks y, cuando no es igual, el motivo. Sirve para entender por qué una cifra o una tabla está de una forma u otra. La definición de BW de cada query sale de su lectura por RFC (RSZ_X_COMPONENT_GET, carpeta `queries_octubre`).

## Diferencias generales entre BW y Databricks, y por qué

1. **De dónde salen los datos.** BW leía de extractores del ERP y guardaba cubos y DSO. Databricks lee las tablas de SAP
   (por el proxy) y rehace en código la lógica de los extractores y de las transformaciones de BW. Por eso las cifras
   cuadran con BW, pero se calculan de otra forma.
2. **Cómo se organiza.** Criterio general: cada carga de BW es una tabla de hechos (`fct_`); cada cubo, una vista
   `vw_cubo_*` si filtra o junta hechos; un multicubo, una vista que une hechos con dimensiones compartidas; y las
   medidas de las queries, una metric view por grupo de queries. Así una medida se define una vez y es igual en todas
   las queries (en BW la misma métrica estaba copiada, a veces distinta, en cada query).
3. **Textos y jerarquías.** En BW los textos y jerarquías eran atributos de los InfoObjects. En Databricks los textos
   están en las `dim_` (y al lado de cada código en las vistas de cubo y metric views) y las jerarquías de BW (clientes A,
   órdenes MKT-TRD y ORD_PLAN, producto) son columnas de nivel en las dimensiones.
4. **Lo que se mantiene igual que BW aunque sea raro**, para que las cifras cuadren y nadie vea cambios: coste de la
   venta CR/CE decidido mes a mes, impuestos con el punto verde fijo de 2023, `amt_vvr23` a 0 (BW no tiene regla),
   `amt_vvp83` a 0 (ya no existe), signos de las medidas tal como los guarda SAP (BW invertía algunos solo al
   enseñarlos).
5. **Descuidos de BW que se corrigen** (documentados en la descripción de la columna o en la sección de su cubo, más
   abajo): claves de DSO que perdían líneas, campos mal mapeados, datos duplicados, números cortados. Criterio: no perder
   nada de lo que tenía BW, pero si BW estaba mal por un descuido, en Databricks se hace bien y se documenta.
6. **Tasas y cánones.** En BW hay dos fórmulas: la del cubo (punto verde + etiqueta ecológica) y la de las queries de
   cuenta de resultados (más scrap comercial). En Databricks son dos columnas: `amt_tasas_canones` (como el cubo) y
   `amt_tasas_canones_cuenta_resultados` (como las queries).
7. **Cuenta de resultados y permisos.** Las queries de BW llegaban hasta Margen comercial. Por debajo (Margen explotación
   y BAI) se sigue la KE30 de SAP, no BW: el total de estructura de BW (ZT_ESTR) solo suma VVX00-09 y desde 2025 da 0,
   porque la estructura está en VV001-003; la KE30 suma las dos. Va en una vista aparte (`vw_fct_copa_bai`) para poder
   restringir el acceso.
8. **Fotos e intradía.** Lo que en BW era una foto cargada de noche (lista MRP de ZPRODPLANIF, stock) en Databricks se
   recalcula desde las tablas de SAP; la lista MRP se refresca varias veces al día. Las diferencias que se ven al
   comparar son por la hora de la foto.
9. **Ventas estimadas.** En BW salían de un proceso de análisis (APD) sobre ISDCOMERC que no se puede leer; en Databricks
   se calculan desde `fct_pedidos_sd` con la misma regla (importe de pedido × porcentaje del cliente del fichero de BW).
10. **Datos que en BW se mantenían a mano** (porcentajes de venta estimada, tipo de distribución de rutas, canal de
    cliente…): se cargan desde fichero con la foto de BW mientras KH decide cómo mantenerlos.
11. **Lo que no se migra** por decisión de KH: tesorería (ZTRMP00; los flujos de BW están parados desde 2023), Mapex,
    VT_MOTIVO_RECHAZO5, las queries de prueba o copia y los materiales de prueba 503139 y PRESCOM.

## Columnas con una diferencia o particularidad de BW explicada

- `fct_cargos.id_organizacion_ventas`: Organización de ventas Clave. Igual a la sociedad, como en BW. Texto en dim_org_ventas. Origen: regla de BW (0SALESORG = 0COMP_CODE).
- `fct_cargos.id_canal_distribucion`: Canal de distribución Clave. Siempre 10, como en BW. Texto en dim_org_ventas. Origen: constante (BW 0DISTR_CHAN).
- `fct_cargos.id_sector`: Sector Clave. Siempre 10, como en BW. Texto en dim_org_ventas. Origen: constante (BW 0DIVISION).
- `fct_copa.amt_vvp83`: Campo obsoleto. Ya no existe en las tablas de CO-PA ni se calcula: siempre 0, como en BW (texto «No asignado»). Origen: BW YCOVVP83.
- `fct_copa.amt_vvr23`: Costes reales de preparación. Siempre 0, como en BW (texto «No disponible»): el campo está en CO-PA, pero la transformación de BW no tiene regla para él. Origen: SAP CE1KH01 y CE2KH01.VVR23 (BW YCOVVR23).
- `fct_costes_producto.qty_cantidad_categoria`: Cantidad de la categoría. Cantidad de la categoría o proceso, repetida en cada componente como en BW (no sumar entre componentes); solo C07. Origen: BW 0QUANT_CCMP.
- `fct_historico_ean.ref_ean_anterior`: EAN anterior. EAN antes del cambio; BW quería guardarlo pero, por un descuido, guarda el nuevo. Origen: SAP CDPOS.VALUE_OLD.
- `dim_cliente_area_ventas.id_canal_cliente`: Canal de cliente Clave. Del fichero manual de BW; vacío si el cliente no está, como en BW. Origen: fichero bw_pcust_sales.csv (BW ZCANAL).
- `dim_material.ref_formato_din`: Formato DIN. Unidades por caja. BW lo rellena con ceros a 4 posiciones (12 → 0012); aquí va sin ceros. Origen: SAP MARA.FORMT (BW ZFORMATO).
- `dim_material.id_submarca`: Submarca Clave. 10 primeros caracteres de la jerarquía. Si el material solo tiene marca, vale la marca (como en BW). Texto en des_submarca. Origen: SAP MARA.PRDHA, regla de BW (YCOPAPH2).
- `dim_material.id_variedad`: Variedad Clave. Jerarquía completa. Si es más corta, vale la submarca o la marca (como en BW). Texto en des_variedad. Origen: SAP MARA.PRDHA, regla de BW (YCOPAPH3).
- `dim_orden_produccion.des_hoja_ruta`: Hoja de ruta Texto. Se busca por tipo, grupo y alternativa; BW lo buscaba solo por grupo (corregido). Origen: SAP PLKO.KTEXT (BW ZHRTEXT).

## Descuidos de BW corregidos en cubos nuevos

Errores de BW encontrados al replicar los cubos en databricks, y que no reproduciremos.

### CUBO ZLISTMAT (query ZLISTAMAT, lista de materiales)

- **BW no tiene el peso bruto del palet.** El campo que debería guardarlo repite el peso bruto de la unidad; parece un descuido de mapeo. Databricks sí lo lleva (`qty_peso_bruto_palet`, que suma 100.123,873).

### CUBO ZKH_EANH (query MM_EAN_Q001, histórico de EAN)

- ZKH_EANH es un DSO. La query MM_EAN_Q001 es solo un listado: no tiene métricas ni variables. Muestra material, EAN, fecha desde, FLAG, nº de cambio, año y mes, más el grupo de artículos.
- **Rama 1, cambios de EAN (FLAG = X):** viene del extractor ZBW_EAN_H, que lee CDPOS con MARA/EAN11 y le pone la fecha UDATE de CDHDR. Son 1.364 cambios y coinciden con nuestro CDPOS: 1.438 menos las 74 filas con el EAN nuevo vacío.
- **Rama 2, EAN anterior (FLAG vacío):** viene de la misma fuente y son 486 cambios, que son los que tienen EAN anterior. Aquí hay un descuido de BW: en vez del EAN anterior guarda otra vez el nuevo, y en 74 casos lo deja vacío.
- **Rama 3, maestro de material:** el EAN actual de cada material, con FLAG X y la fecha de alta como fecha desde. Arrastra "basura" de BW:
  - Unos 1.200 materiales con códigos que no son materiales, como «1/2 PEUR» o «301416-301399».
  - Materiales sin los ceros a la izquierda.
  - Filas antiguas que se quedan cuando el EAN cambia.
- **Rama 4, ZBOKCOPA:** la añadió Seidor en 2025 para la venta facturada. Está vacía: ZVENTFACT vale 0 en todas las filas.
- **El DSO está todo duplicado:** cada fila aparece con año 0000 y con año 1900. Año y mes son constantes, nunca llevan un año real.

**Qué hace Databricks:**
- Las filas de FLAG vacío llevan el EAN anterior de verdad (VALUE_OLD).
- El maestro sale de MARA, solo con materiales reales y sin filas antiguas.
- No se llevan ni el año y el mes constantes, ni la venta facturada vacía, ni las filas duplicadas.
- Consecuencia: en las filas de FLAG vacío, el EAN será distinto del de BW. El correcto es el de Databricks.

### CUBO Z_DEUDOR (query ZFI_IMP_Q002, deudores e impagados)

- **BW pierde líneas de algunos documentos.** La clave del DSO no incluye la posición del documento, así que cuando una factura o un abono tiene varias líneas abiertas del mismo cliente, BW se queda solo con una. El 03-nov-2026 pasaba en el documento 0700001494: tiene 5 líneas de abono y BW solo guarda una, así que le faltan 453,90 € en el tramo de más de 120 días. Databricks lleva todas las líneas.
- **La factura colectiva sale cortada.** BW solo guarda el primer dígito del número (por ejemplo, «2» en lugar de «26102800»). Databricks lleva el número completo.

Además, hay una regla en BW que replicamos tal cual, pero que conviene que conozcáis:
- **Al pagador 0000001512 se le suman 30 días** antes de calcular la antigüedad, así que sus partidas salen un tramo más tarde que las del resto. Está fija en el código de BW.
- Las partidas de libro mayor especial (efectos, anticipos…) no tienen fecha de vencimiento en el informe y salen siempre en el tramo de más de 120 días.

**Qué hace Databricks:**
- La antigüedad se calcula con la fecha del día en que se consulta. En BW se calcula con la fecha de la carga, así que, si un día la carga falla, los tramos se quedan desfasados.

## Query a query

## mv_cuenta_resultados

### MKT_CUENTA_RES_CP_OPT_DPCT: Marketing Cuenta de Resultados Real y Obj Det PCT

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_cuenta_resultados` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = Mes Intervalo, Mes Intervalo; 0CALYEAR = Año, GE 2021, Año; 0COMP_CODE = Sociedad; 0MATERIAL__YCOPAPH1 = Marca; 0MATERIAL__YCOPAPH2 = Submarca; 0SALESORG = Organización de Ventas; 0VERSION = 1 (Objetivo (1)), 0 (Previsión (0)), # (Real); ZVRGAR = NO H.

Fila o columna de BW → definición en BW → medida en Databricks:
- Unidades totales (en BW la fila apunta a «Unidades totales (facturadas)»: solo tipo F): `ZRKF_ZBOKCOPA_041` = Métrica base = [Unidades totales]; ZVRGAR = F → `unidades_facturadas`
- VTA FACTURADA: `RCVTACOPA_OPT` = =(ZVENTFACT) → `venta_facturada`
- Rappel + Cargos: `RAPMASCARGO_OPT` = ([Rappel fuera factura (calc)] * -(1)) + [Cargos restringido] → `rappel_cargos`
- Rappel fuera factura: `ZCKF_ZBOCKOPA_019` = [Rappel fuera factura restringido] - [Rappel finanzas] → `rappel_ff_calc`
- Cargo Aniversario: `ZRKF_ZBOKCOPA_021` = Métrica base = YCOVVK00 (Cargo Aniversario); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_aniversario_restringido`
- Cargo Aperturas: `ZRKF_ZBOKCOPA_022` = Métrica base = YCOVVK01 (Cargo Aperturas); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_aperturas_restringido`
- Cargos DPP Cadena: `ZRKF_ZBOKCOPA_023` = Métrica base = YCOVVK02 (Cargos DPP Cadena); material restringido (regla 7 de 00_reglas_generales.md) → `cargos_dpp_cadena_restringido`
- Cargo Cartelería/ fo: `ZRKF_ZBOKCOPA_024` = Métrica base = YCOVVK06 (Cargo Cartelería/ fo); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_carteleria_restringido`
- Cargo Publicidad: `ZRKF_ZBOKCOPA_026` = Métrica base = YCOVVK07 (Cargo Publicidad); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_publicidad_restringido`
- Cargo Exposición: `ZRKF_ZBOKCOPA_027` = Métrica base = YCOVVK08 (Cargo Exposición); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_exposicion_restringido`
- Cargo Gama: `ZRKF_ZBOKCOPA_028` = Métrica base = YCOVVK09 (Cargo Gama); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_gama_restringido`
- Cargo gest. central: `ZRKF_ZBOKCOPA_029` = Métrica base = YCOVVK10 (Cargo gest. central); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_gestion_central_restringido`
- Cargo gest. pagaré: `ZRKF_ZBOKCOPA_030` = Métrica base = YCOVVK11 (Cargo gest. pagaré); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_gestion_pagare_restringido`
- Cargo Introducción: `ZRKF_ZBOKCOPA_031` = Métrica base = YCOVVK12 (Cargo Introducción); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_introduccion_restringido`
- Cargo Merchandising: `ZRKF_ZBOKCOPA_032` = Métrica base = YCOVVK13 (Cargo Merchandising); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_merchandising_restringido`
- Cargo Referenciación: `ZRKF_ZBOKCOPA_033` = Métrica base = YCOVVK14 (Cargo Referenciación); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_referenciacion_restringido`
- Cargo Roturas no dev: `ZRKF_ZBOKCOPA_034` = Métrica base = YCOVVK15 (Cargo Roturas no dev); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_roturas_no_dev_restringido`
- Cargo Distribución: `ZRKF_ZBOKCOPA_035` = Métrica base = YCOVVK18 (Cargo Distribución); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_distribucion_restringido`
- Cargo Plataforma: `ZRKF_ZBOKCOPA_036` = Métrica base = YCOVVK19 (Cargo Plataforma); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_plataforma_restringido`
- Cargos Varios: `ZRKF_ZBOKCOPA_037` = Métrica base = YCOVVK03 (Cargos Varios); material restringido (regla 7 de 00_reglas_generales.md) → `cargos_varios_restringido`
- Incidencias aceptada: `ZRKF_ZBOKCOPA_038` = Métrica base = YCOVVKIA (Incidencias aceptada); material restringido (regla 7 de 00_reglas_generales.md) → `incidencias_aceptadas_restringido`
- C. ejerc. anteriores: `ZRKF_ZBOKCOPA_039` = Métrica base = YCOVVKEA (C. ejerc. anteriores); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_ejercicios_anteriores_restringido`
- Promoción Ventas: `ZPVENTAS` → `promocion_ventas`
- Merchandising/promot: `ZRKF_ZBOKCOPA_018` = Métrica base = YCOVVP08 (Merchandising/promot); material restringido (regla 7 de 00_reglas_generales.md) → `merchandising_promot_restringido`
- Cargo Promo cadena: `ZRKF_ZBOKCOPA_017` = Métrica base = YCOVVK17 (Cargo Promo cadena); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_promo_cadena_restringido`
- Promo Ventas I (Cargo Trade Horizont): `ZRKF_ZBOKCOPA_016` = Métrica base = YCOVVK16 (Cargo Trade Horizont); material restringido (regla 7 de 00_reglas_generales.md) → `promo_ventas_trade_horizont_restringida`
- Promo Ventas (Base): `ZRKF_ZBOKCOPA_015` = Métrica base = YCOVVP73 (Promoción Ventas); material restringido (regla 7 de 00_reglas_generales.md) → `promo_ventas_base_restringida`
- Venta Neta: `VENTANETA_OPT` = ((ZVENTFACT - ([Rappel fuera factura (calc)] * -(1))) - ZCARG) - ZPVENTAS → `venta_neta`
- Tasas y Canones: `TASAS_Y_CANONES_OPT` = (YCOVVC23 + YCOVVC25) + ZCOVVC28 → `tasas_canones`
- Punto verde (componente de la fórmula): `YCOVVC23` → `punto_verde`
- Etiqueta ecológica (componente de la fórmula): `YCOVVC25` → `etiqueta_ecologica`
- Scrap comercial (componente de la fórmula): `ZCOVVC28` → `scrap_comercial`
- Coste Venta (simplificado): `COSTVENT_OPT3` = ((([Coste Venta CR-Cpro(fix v0)] + [Coste Venta CR-Cpro(fix v0]) + [Coste Venta CE-CPro (fix v0)]) + [Coste Venta CE-Cpro (fix v1)]) + [Coste Venta CR-CPro (fix)] → `coste_venta_simplificado`
- Margen Bruto: `MGBRUTO_OPT3` = (([Venta Neta restringida] - [Tasas y Canones]) - [Coste Venta (simplif)]) - [Impuesto Plasticos] → `margen_bruto_simplificado`
- Transporte Total: (fórmula en la descripción de la medida) → `transporte_total`
- Transporte: `ZGAS_TRNS` → `transporte`
- Penalizaciones serv. cliente: `YCOVVC17` → `penalizaciones_servicio_cliente`
- Margen Distribución: `MGDISTR_OPT3` = ([Margen Bruto (cte vta cimpl)] - ZGAS_TRNS) - YCOVVC17 → `margen_distribucion_simplificado`
- Promo Trade: `ZPTRADE` → `promo_trade`
- Promocion Cliente: `YCOVVP32` → `promocion_cliente`
- Promo Estadist. Cliente TRD: `PROM_EST_CTE` = ((YCOVVP60 + YCOVVP61) + YCOVVP62) + YCOVVP63 → `promo_estadistica_cliente_trd`
- Otros Trade: `YCOVVC13` → `otros_trade`
- Promoción mat.varios: `YCOVVP31` → `promocion_mat_varios`
- Trade (Obsequios): `YCOVVP04` → `obsequios`
- MC sin MKT S/VN: (fórmula en la descripción de la medida) → `mc_sin_marketing_simplificado`
- Marketing: `ZMARKET` → `marketing`
- TI Acciones Ciales: `ZTI_ACCOM` → `ti_acciones_comerciales`
- Margen Comercial: `MGCIAL_OPT3` = [Margen Distribución (simplf)] - ZTI_ACCOM → `margen_comercial_simplificado`

### MKT_CUENTA_RESULT_C_P_OPT: Marketing Cuenta de Resultados Real y Obj

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_cuenta_resultados` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = Mes Intervalo, Mes Intervalo; 0CALYEAR = Año, Año; 0COMP_CODE = Sociedad; 0CUST_SALES = Cliente; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A); 0MATERIAL__YCOPAPH1 = Marca; 0MATERIAL__YCOPAPH2 = Submarca; 0SALESORG = Organización de Ventas; 0VERSION = # (Real), 0 (Previsión (0)), 1 (Objetivo (1)).

Fila o columna de BW → definición en BW → medida en Databricks:
- Botellas: `BOTELLAS_OPT` = NODIM(&VAR_LABOR&) * YCOVVQ00 → `botellas`
- Unidades totales (facturadas + sin cargo: tipos F y B): `YCOVVQ00` → `unidades_totales`
- Venta tarifa: `ZRKF_ZBOKCOPA_011` → `venta_tarifa_restringida`
- Descuentos: `ZDESC` → `descuentos`
- DDP Financiero: `ZRKF_ZBOKCOPA_040` → `ddp_financiero_restringido`
- VTA FACTURADA: `ZRKF_ZBOKCOPA_013` → `venta_facturada_restringida`
- Rappel + Cargos: `RAPMASCARGO_OPT` = ([Rappel fuera factura (calc)] * -(1)) + [Cargos restringido] → `rappel_cargos`
- Rappel fuera factura: `YCOVVC24` → `rappel_fuera_factura`
- Cargo Aniversario: `YCOVVK00` → `cargo_aniversario`
- Cargo Aperturas: `YCOVVK01` → `cargo_aperturas`
- Cargos DPP Cadena: `YCOVVK02` → `cargos_dpp_cadena`
- Cargo Cartelería/ fo: `YCOVVK06` → `cargo_carteleria`
- Cargo Publicidad: `YCOVVK07` → `cargo_publicidad`
- Cargo Exposición: `YCOVVK08` → `cargo_exposicion`
- Cargo Gama: `YCOVVK09` → `cargo_gama`
- Cargo gest. central: `YCOVVK10` → `cargo_gestion_central`
- Cargo gest. pagaré: `YCOVVK11` → `cargo_gestion_pagare`
- Cargo Introducción: `YCOVVK12` → `cargo_introduccion`
- Cargo Merchandising: `YCOVVK13` → `cargo_merchandising`
- Cargo Referenciación: `YCOVVK14` → `cargo_referenciacion`
- Cargo Roturas no dev: `YCOVVK15` → `cargo_roturas_no_dev`
- Cargo Distribución: `YCOVVK18` → `cargo_distribucion`
- Cargo Plataforma: `YCOVVK19` → `cargo_plataforma`
- Cargos Varios: `YCOVVK03` → `cargos_varios`
- Incidencias aceptada: `YCOVVKIA` → `incidencias_aceptadas`
- C. ejerc. anteriores: `YCOVVKEA` → `cargo_ejercicios_anteriores`
- Promoción Ventas: `ZRKF_ZBOKCOPA_014` → `promocion_ventas_restringida`
- Merchandising/promot: `YCOVVP08` → `merchandising_promot`
- Cargo Promo cadena: `YCOVVK17` → `cargo_promo_cadena`
- Promo Ventas I (Cargo Trade Horizont): `YCOVVK16` → `promo_ventas_trade_horizont`
- Promo Ventas (Base): `YCOVVP73` → `promo_ventas_base`
- Venta Neta: `ZRKF_ZBOKCOPA_009` = Métrica base = [Venta Neta]; 0MATERIAL = NO 000000000000304646 (CAJA B1 12 DOY 2 FACING 500 TK), NO 000000000000305057 (CAJA B1 12UD 750PULV), 000000000000300000 .. 000000000000599999, # (Sin asignar), 000000000000900068 (FOB+Insurance),  → `venta_neta_restringida`
- Tasas y Canones: `TASAS_Y_CANONES_OPT` = (YCOVVC23 + YCOVVC25) + ZCOVVC28 → `tasas_canones`
- Punto verde (componente de la fórmula): `YCOVVC23` → `punto_verde`
- Etiqueta ecológica (componente de la fórmula): `YCOVVC25` → `etiqueta_ecologica`
- Scrap comercial (componente de la fórmula): `ZCOVVC28` → `scrap_comercial`
- Coste Venta: `COSTVENT_OPT` = (ZCOS_CR * (ZCOS_CR > 0)) + (ZCOS_CE * (ZCOS_CR <= 0)) → `coste_venta`
- Margen Bruto: `MGBRUT_OPT2` = (([Venta Neta restringida] - ZTASCAN) - [Impuesto Plasticos]) - [Coste Venta] → `margen_bruto`
- Transporte Total: (fórmula en la descripción de la medida) → `transporte_total`
- Transporte: `ZGAS_TRNS` → `transporte`
- Penalizaciones serv. cliente: `YCOVVC17` → `penalizaciones_servicio_cliente`
- Margen Distribución: `MGDISTR_OPT2` = ([Margen Bruto] - ZGAS_TRNS) - YCOVVC17 → `margen_distribucion`
- Promo Trade: `ZPTRADE` → `promo_trade`
- Promocion Cliente: `YCOVVP32` → `promocion_cliente`
- Promo Estadist. Cliente TRD: `PROM_EST_CTE` = ((YCOVVP60 + YCOVVP61) + YCOVVP62) + YCOVVP63 → `promo_estadistica_cliente_trd`
- Otros Trade: `YCOVVC13` → `otros_trade`
- Promoción mat.varios: `YCOVVP31` → `promocion_mat_varios`
- Trade (Obsequios): `YCOVVP04` → `obsequios`
- Marketing: `ZMARKET` → `marketing`
- Promo Estadist.Cliente MKT: `PROM_EST_CTE_MKT` = (YCOVVP72 + YCOVVP70) + YCOVVP71 → `promo_estadistica_cliente_mkt`
- Otros MKT: `ZMKT_OTROS` = ZMARKET - [Promo Estadist.Cliente MKT] → `otros_marketing`
- TI Acciones Ciales: `ZTI_ACCOM` → `ti_acciones_comerciales`
- MC sin MKT S/VN: (fórmula en la descripción de la medida) → `mc_sin_marketing`

### MKT_CUENTA_RES_DPCT_UN: Marketing Cuenta de Resultados UN

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_cuenta_resultados` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = Mes Intervalo, Mes Intervalo; 0CALYEAR = Año, Año; 0COMP_CODE = Sociedad; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A); 0MATERIAL__YCOPAPH1 = Marca; 0MATERIAL__YCOPAPH2 = Submarca; 0SALESORG = Organización de Ventas; 0VERSION = # (Real), 0 (Previsión (0)), 1 (Objetivo (1)), 10 (OBSOLETA - SI2013-01227).

Fila o columna de BW → definición en BW → medida en Databricks:
- Unidades totales (facturadas + sin cargo: tipos F y B): `YCOVVQ00` → `unidades_totales`
- Venta tarifa: `ZRKF_ZBOKCOPA_011` → `venta_tarifa_restringida`
- Descuentos: `ZDESC` → `descuentos`
- VTA FACTURADA: `ZRKF_ZBOKCOPA_013` → `venta_facturada_restringida`
- Rappel + Cargos: `RAPMASCARGO_OPT` = ([Rappel fuera factura (calc)] * -(1)) + [Cargos restringido] → `rappel_cargos`
- Rappel fuera factura: `YCOVVC24` → `rappel_fuera_factura`
- Cargo Aniversario: `YCOVVK00` → `cargo_aniversario`
- Cargo Aperturas: `YCOVVK01` → `cargo_aperturas`
- Cargos DPP Cadena: `YCOVVK02` → `cargos_dpp_cadena`
- Cargo Cartelería/ fo: `YCOVVK06` → `cargo_carteleria`
- Cargo Publicidad: `YCOVVK07` → `cargo_publicidad`
- Cargo Exposición: `YCOVVK08` → `cargo_exposicion`
- Cargo Gama: `YCOVVK09` → `cargo_gama`
- Cargo gest. central: `YCOVVK10` → `cargo_gestion_central`
- Cargo gest. pagaré: `YCOVVK11` → `cargo_gestion_pagare`
- Cargo Introducción: `YCOVVK12` → `cargo_introduccion`
- Cargo Merchandising: `YCOVVK13` → `cargo_merchandising`
- Cargo Referenciación: `YCOVVK14` → `cargo_referenciacion`
- Cargo Roturas no dev: `YCOVVK15` → `cargo_roturas_no_dev`
- Cargo Distribución: `YCOVVK18` → `cargo_distribucion`
- Cargo Plataforma: `YCOVVK19` → `cargo_plataforma`
- Cargos Varios: `YCOVVK03` → `cargos_varios`
- Incidencias aceptada: `YCOVVKIA` → `incidencias_aceptadas`
- C. ejerc. anteriores: `YCOVVKEA` → `cargo_ejercicios_anteriores`
- Promoción Ventas: `ZRKF_ZBOKCOPA_014` → `promocion_ventas_restringida`
- Merchandising/promot: `YCOVVP08` → `merchandising_promot`
- Cargo Promo cadena: `YCOVVK17` → `cargo_promo_cadena`
- Promo Ventas I (Cargo Trade Horizont): `YCOVVK16` → `promo_ventas_trade_horizont`
- Promo Ventas (Base): `YCOVVP73` → `promo_ventas_base`
- Venta Neta: `ZRKF_ZBOKCOPA_009` → `venta_neta_restringida`
- Tasas y Canones: `TASAS_Y_CANONES_OPT` = (YCOVVC23 + YCOVVC25) + ZCOVVC28 → `tasas_canones`
- Punto verde (componente de la fórmula): `YCOVVC23` → `punto_verde`
- Etiqueta ecológica (componente de la fórmula): `YCOVVC25` → `etiqueta_ecologica`
- Scrap comercial (componente de la fórmula): `ZCOVVC28` → `scrap_comercial`
- Coste Venta: `COSTVENT_OPT` = (ZCOS_CR * (ZCOS_CR > 0)) + (ZCOS_CE * (ZCOS_CR <= 0)) → `coste_venta`
- Margen Bruto: `MGBRUT_OPT2` → `margen_bruto`
- Transporte Total: (fórmula en la descripción de la medida) → `transporte_total`
- Transporte: `ZGAS_TRNS` → `transporte`
- Penalizaciones serv. cliente: `YCOVVC17` → `penalizaciones_servicio_cliente`
- Margen Distribución: `MGDISTR_OPT2` → `margen_distribucion`
- Promo Trade: `ZPTRADE` → `promo_trade`
- Promocion Cliente: `YCOVVP32` → `promocion_cliente`
- Promo Estadist. Cliente TRD: `PROM_EST_CTE` = ((YCOVVP60 + YCOVVP61) + YCOVVP62) + YCOVVP63 → `promo_estadistica_cliente_trd`
- Otros Trade: `YCOVVC13` → `otros_trade`
- Promoción mat.varios: `YCOVVP31` → `promocion_mat_varios`
- Trade (Obsequios): `YCOVVP04` → `obsequios`
- MC sin MKT S/VN: (fórmula en la descripción de la medida) → `mc_sin_marketing`

### MKT_CUENTA_RES_PBI: PBI Cuenta de Resultados P&L

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_cuenta_resultados` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = Mes Intervalo, Mes Intervalo; 0CALYEAR = Año, Año; 0COMP_CODE = Sociedad; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A); 0MATERIAL__0MATL_TYPE = FERT, HAWA, # (Sin asignar); 0MATERIAL__YCOPAPH1 = Marca; 0MATERIAL__YCOPAPH2 = Submarca; 0SALESORG = Organización de Ventas; 0VERSION = # (Real), 0 (Previsión (0)), 1 (Objetivo (1)), 10 (OBSOLETA - SI2013-01227); ZVRGAR = NO H.

Fila o columna de BW → definición en BW → medida en Databricks:
- Unidades totales (en BW la fila apunta a «Unidades totales (facturadas)»: solo tipo F): `ZRKF_ZBOKCOPA_041` = Métrica base = [Unidades totales]; ZVRGAR = F → `unidades_facturadas`
- Venta tarifa: `ZRKF_ZBOKCOPA_011` → `venta_tarifa_restringida`
- Descuentos (ZDESC + DDP financiero): (fórmula en la descripción de la medida) → `descuentos_total`
- VTA FACTURADA: `ZRKF_ZBOKCOPA_013` → `venta_facturada_restringida`
- Rappel + Cargos: `RAPMASCARGO_OPT` = ([Rappel fuera factura (calc)] * -(1)) + [Cargos restringido] → `rappel_cargos`
- Rappel fuera factura: `ZCKF_ZBOCKOPA_019` = [Rappel fuera factura restringido] - [Rappel finanzas] → `rappel_ff_calc`
- Cargo Aniversario: `YCOVVK00` → `cargo_aniversario`
- Cargo Aperturas: `YCOVVK01` → `cargo_aperturas`
- Cargos DPP Cadena: `YCOVVK02` → `cargos_dpp_cadena`
- Cargo Cartelería/ fo: `YCOVVK06` → `cargo_carteleria`
- Cargo Publicidad: `YCOVVK07` → `cargo_publicidad`
- Cargo Exposición: `YCOVVK08` → `cargo_exposicion`
- Cargo Gama: `YCOVVK09` → `cargo_gama`
- Cargo gest. central: `YCOVVK10` → `cargo_gestion_central`
- Cargo gest. pagaré: `YCOVVK11` → `cargo_gestion_pagare`
- Cargo Introducción: `YCOVVK12` → `cargo_introduccion`
- Cargo Merchandising: `YCOVVK13` → `cargo_merchandising`
- Cargo Referenciación: `YCOVVK14` → `cargo_referenciacion`
- Cargo Roturas no dev: `YCOVVK15` → `cargo_roturas_no_dev`
- Cargo Distribución: `YCOVVK18` → `cargo_distribucion`
- Cargo Plataforma: `YCOVVK19` → `cargo_plataforma`
- Cargos Varios: `YCOVVK03` → `cargos_varios`
- Incidencias aceptada: `YCOVVKIA` → `incidencias_aceptadas`
- C. ejerc. anteriores: `YCOVVKEA` → `cargo_ejercicios_anteriores`
- Promoción Ventas: `ZRKF_ZBOKCOPA_014` → `promocion_ventas_restringida`
- Merchandising/promot: `YCOVVP08` → `merchandising_promot`
- Cargo Promo cadena: `YCOVVK17` → `cargo_promo_cadena`
- Promo Ventas I (Cargo Trade Horizont): `YCOVVK16` → `promo_ventas_trade_horizont`
- Promo Ventas (Base): `YCOVVP73` → `promo_ventas_base`
- Venta Neta: `ZRKF_ZBOKCOPA_009` → `venta_neta_restringida`
- Tasas y Canones: `TASAS_Y_CANONES_OPT` = (YCOVVC23 + YCOVVC25) + ZCOVVC28 → `tasas_canones`
- Punto verde (componente de la fórmula): `YCOVVC23` → `punto_verde`
- Etiqueta ecológica (componente de la fórmula): `YCOVVC25` → `etiqueta_ecologica`
- Scrap comercial (componente de la fórmula): `ZCOVVC28` → `scrap_comercial`
- Coste Venta: `COSTVENT_OPT` = (ZCOS_CR * (ZCOS_CR > 0)) + (ZCOS_CE * (ZCOS_CR <= 0)) → `coste_venta`
- Margen Bruto: `MGBRUT_OPT2` → `margen_bruto`
- Transporte Total: (fórmula en la descripción de la medida) → `transporte_total`
- Transporte: `ZGAS_TRNS` → `transporte`
- Penalizaciones serv. cliente: `YCOVVC17` → `penalizaciones_servicio_cliente`
- Margen Distribución: `MGDISTR_OPT2` → `margen_distribucion`
- Promo Trade: `ZPTRADE` → `promo_trade`
- Promocion Cliente: `YCOVVP32` → `promocion_cliente`
- Promo Estadist. Cliente TRD: `PROM_EST_CTE` = ((YCOVVP60 + YCOVVP61) + YCOVVP62) + YCOVVP63 → `promo_estadistica_cliente_trd`
- Otros Trade: `YCOVVC13` → `otros_trade`
- Promoción mat.varios: `YCOVVP31` → `promocion_mat_varios`
- Trade (Obsequios): `YCOVVP04` → `obsequios`
- MC sin MKT S/VN: (fórmula en la descripción de la medida) → `mc_sin_marketing`

### MKT_CUENTA_RES_PBI_AAMC: PBI Cuenta de Resultados P&L AA Mes cerrado

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_cuenta_resultados` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = 1 (Enero) .. Mes cerrado ZTABMA; 0CALYEAR = Año (TabMA); 0COMP_CODE = Sociedad; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A); 0MATERIAL__0MATL_TYPE = FERT, HAWA, # (Sin asignar); 0MATERIAL__YCOPAPH1 = Marca; 0MATERIAL__YCOPAPH2 = Submarca; 0SALESORG = Organización de Ventas; 0VERSION = # (Real), 0 (Previsión (0)), 1 (Objetivo (1)), 10 (OBSOLETA - SI2013-01227); ZVRGAR = NO H.

Fila o columna de BW → definición en BW → medida en Databricks:
- Unidades totales (en BW la fila apunta a «Unidades totales (facturadas)»: solo tipo F): `ZRKF_ZBOKCOPA_041` = Métrica base = [Unidades totales]; ZVRGAR = F → `unidades_facturadas`
- Venta tarifa: `ZRKF_ZBOKCOPA_011` = Métrica base = YCOVVC00 (Venta tarifa); material restringido (regla 7 de 00_reglas_generales.md) → `venta_tarifa_restringida`
- Descuentos: (fórmula en la descripción de la medida) → `descuentos_total`
- VTA FACTURADA: `ZRKF_ZBOKCOPA_013` = Métrica base = [Venta Facturada]; material restringido (regla 7 de 00_reglas_generales.md) → `venta_facturada_restringida`
- Rappel + Cargos: `RAPMASCARGO_OPT` = ([Rappel fuera factura (calc)] * -(1)) + [Cargos restringido] → `rappel_cargos`
- Rappel fuera factura: `ZCKF_ZBOCKOPA_019` = [Rappel fuera factura restringido] - [Rappel finanzas] → `rappel_ff_calc`
- Cargo Aniversario: `YCOVVK00` → `cargo_aniversario`
- Cargo Aperturas: `YCOVVK01` → `cargo_aperturas`
- Cargos DPP Cadena: `YCOVVK02` → `cargos_dpp_cadena`
- Cargo Cartelería/ fo: `YCOVVK06` → `cargo_carteleria`
- Cargo Publicidad: `YCOVVK07` → `cargo_publicidad`
- Cargo Exposición: `YCOVVK08` → `cargo_exposicion`
- Cargo Gama: `YCOVVK09` → `cargo_gama`
- Cargo gest. central: `YCOVVK10` → `cargo_gestion_central`
- Cargo gest. pagaré: `YCOVVK11` → `cargo_gestion_pagare`
- Cargo Introducción: `YCOVVK12` → `cargo_introduccion`
- Cargo Merchandising: `YCOVVK13` → `cargo_merchandising`
- Cargo Referenciación: `YCOVVK14` → `cargo_referenciacion`
- Cargo Roturas no dev: `YCOVVK15` → `cargo_roturas_no_dev`
- Cargo Distribución: `YCOVVK18` → `cargo_distribucion`
- Cargo Plataforma: `YCOVVK19` → `cargo_plataforma`
- Cargos Varios: `YCOVVK03` → `cargos_varios`
- Incidencias aceptada: `YCOVVKIA` → `incidencias_aceptadas`
- C. ejerc. anteriores: `YCOVVKEA` → `cargo_ejercicios_anteriores`
- Promoción Ventas: `ZRKF_ZBOKCOPA_014` = Métrica base = ZPVENTAS (Promoción Ventas); material restringido (regla 7 de 00_reglas_generales.md) → `promocion_ventas_restringida`
- Merchandising/promot: `ZRKF_ZBOKCOPA_018` = Métrica base = YCOVVP08 (Merchandising/promot); material restringido (regla 7 de 00_reglas_generales.md) → `merchandising_promot_restringido`
- Promo Ventas I (Cargo Trade Horizont): `ZRKF_ZBOKCOPA_016` = Métrica base = YCOVVK16 (Cargo Trade Horizont); material restringido (regla 7 de 00_reglas_generales.md) → `promo_ventas_trade_horizont_restringida`
- Cargo Promo cadena: `ZRKF_ZBOKCOPA_017` = Métrica base = YCOVVK17 (Cargo Promo cadena); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_promo_cadena_restringido`
- Promo Ventas (Base): `ZRKF_ZBOKCOPA_015` = Métrica base = YCOVVP73 (Promoción Ventas); material restringido (regla 7 de 00_reglas_generales.md) → `promo_ventas_base_restringida`
- Venta Neta: `ZRKF_ZBOKCOPA_009` = Métrica base = [Venta Neta]; 0MATERIAL = NO 000000000000304646 (CAJA B1 12 DOY 2 FACING 500 TK), NO 000000000000305057 (CAJA B1 12UD 750PULV), 000000000000300000 .. 000000000000599999, # (Sin asignar), 000000000000900068 (FOB+Insurance),  → `venta_neta_restringida`
- Tasas y Canones: `TASAS_Y_CANONES_OPT` = (YCOVVC23 + YCOVVC25) + ZCOVVC28 → `tasas_canones`
- Punto verde (componente de la fórmula): `YCOVVC23` → `punto_verde`
- Etiqueta ecológica (componente de la fórmula): `YCOVVC25` → `etiqueta_ecologica`
- Scrap comercial (componente de la fórmula): `ZCOVVC28` → `scrap_comercial`
- Coste Venta: `COSTVENT_OPT` = (ZCOS_CR * (ZCOS_CR > 0)) + (ZCOS_CE * (ZCOS_CR <= 0)) → `coste_venta`
- Margen Bruto: `MGBRUTO_OPT3` = (([Venta Neta restringida] - [Tasas y Canones]) - [Coste Venta (simplif)]) - [Impuesto Plasticos] → `margen_bruto_simplificado`
- Transporte Total: (fórmula en la descripción de la medida) → `transporte_total`
- Transporte: `ZGAS_TRNS` → `transporte`
- Penalizaciones serv. cliente: `YCOVVC17` → `penalizaciones_servicio_cliente`
- Margen Distribución: `MGDISTR_OPT3` = ([Margen Bruto (cte vta cimpl)] - ZGAS_TRNS) - YCOVVC17 → `margen_distribucion_simplificado`
- Unidades sin cargo: `ZRKF_ZBOKCOPA_042` = Métrica base = [Unidades totales]; ZVRGAR = B → `unidades_sin_cargo`
- Promo Trade: `ZPTRADE` → `promo_trade`
- Promocion Cliente: `YCOVVP32` → `promocion_cliente`
- Promo Estadist. Cliente TRD: `PROM_EST_CTE` = ((YCOVVP60 + YCOVVP61) + YCOVVP62) + YCOVVP63 → `promo_estadistica_cliente_trd`
- Otros Trade: `YCOVVC13` → `otros_trade`
- Promoción mat.varios: `YCOVVP31` → `promocion_mat_varios`
- Trade (Obsequios): `YCOVVP04` → `obsequios`
- MC sin MKT S/VN: (fórmula en la descripción de la medida) → `mc_sin_marketing_simplificado`

Diferencias y motivo: Se fijan año 2026 y mes ≤ 10 (el mes cerrado al 05-nov-2026) para que la comprobación no cambie al cerrar el mes siguiente; en el día a día la query equivale a `anio = anio_cerrado AND mes <= mes_cerrado`. Son datos de 2026: si llegan correcciones de esos meses, BW y Databricks se mueven a la vez y hay que volver a leer BW.

### MKT_CUENTA_RES_PBI_AAMC_TST: PBI Cuenta de Resultados P&L AA Mes cerrado (copia de test)

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_cuenta_resultados` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = 1 (Enero) .. Mes cerrado ZTABMA; 0COMP_CODE = Sociedad; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A); 0MATERIAL__0MATL_TYPE = FERT, HAWA, # (Sin asignar); 0MATERIAL__YCOPAPH1 = Marca; 0MATERIAL__YCOPAPH2 = Submarca; 0SALESORG = Organización de Ventas; 0VERSION = # (Real), 0 (Previsión (0)), 1 (Objetivo (1)), 10 (OBSOLETA - SI2013-01227); ZVRGAR = NO H.

Diferencias y motivo: Es la copia de test de MKT_CUENTA_RES_PBI_AAMC, con las mismas medidas y filtros pero **sin filtro de año**: suma toda la historia de BW (desde antes de 2015) de enero al mes cerrado. En Databricks CO-PA empieza en 2015 y el plan en 2022, así que el total no puede cuadrar. Sus medidas quedan comprobadas con MKT_CUENTA_RES_PBI_AAMC.

### POWER_BI_PYG: Carga Power BI PyG

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_cuenta_resultados` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = Mes Intervalo, Mes Intervalo; 0CALYEAR = Año, Año; 0COMP_CODE = Sociedad; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A); 0MATERIAL__YCOPAPH1 = Marca; 0MATERIAL__YCOPAPH2 = Submarca; 0SALESORG = Organización de Ventas; 0VERSION = # (Real), 0 (Previsión (0)), 1 (Objetivo (1)); ZVRGAR = NO H.

Fila o columna de BW → definición en BW → medida en Databricks:
- Unidades totales (en BW la fila apunta a «Unidades totales (facturadas)»: solo tipo F): `ZRKF_ZBOKCOPA_041` = Métrica base = [Unidades totales]; ZVRGAR = F → `unidades_facturadas`
- Venta tarifa: `ZRKF_ZBOKCOPA_011` = Métrica base = YCOVVC00 (Venta tarifa); material restringido (regla 7 de 00_reglas_generales.md) → `venta_tarifa_restringida`
- Descuentos: (fórmula en la descripción de la medida) → `descuentos_total`
- VTA FACTURADA: `ZRKF_ZBOKCOPA_013` = Métrica base = [Venta Facturada]; material restringido (regla 7 de 00_reglas_generales.md) → `venta_facturada_restringida`
- Rappel + Cargos: `RAPMASCARGO_OPT` = ([Rappel fuera factura (calc)] * -(1)) + [Cargos restringido] → `rappel_cargos`
- Rappel fuera factura: `ZCKF_ZBOCKOPA_019` = [Rappel fuera factura restringido] - [Rappel finanzas] → `rappel_ff_calc`
- Cargo Aniversario: `ZRKF_ZBOKCOPA_021` = Métrica base = YCOVVK00 (Cargo Aniversario); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_aniversario_restringido`
- Cargo Aperturas: `ZRKF_ZBOKCOPA_022` = Métrica base = YCOVVK01 (Cargo Aperturas); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_aperturas_restringido`
- Cargos DPP Cadena: `ZRKF_ZBOKCOPA_023` = Métrica base = YCOVVK02 (Cargos DPP Cadena); material restringido (regla 7 de 00_reglas_generales.md) → `cargos_dpp_cadena_restringido`
- Cargo Cartelería/ fo: `ZRKF_ZBOKCOPA_024` = Métrica base = YCOVVK06 (Cargo Cartelería/ fo); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_carteleria_restringido`
- Cargo Publicidad: `ZRKF_ZBOKCOPA_026` = Métrica base = YCOVVK07 (Cargo Publicidad); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_publicidad_restringido`
- Cargo Exposición: `ZRKF_ZBOKCOPA_027` = Métrica base = YCOVVK08 (Cargo Exposición); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_exposicion_restringido`
- Cargo Gama: `ZRKF_ZBOKCOPA_028` = Métrica base = YCOVVK09 (Cargo Gama); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_gama_restringido`
- Cargo gest. central: `ZRKF_ZBOKCOPA_029` = Métrica base = YCOVVK10 (Cargo gest. central); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_gestion_central_restringido`
- Cargo gest. pagaré: `ZRKF_ZBOKCOPA_030` = Métrica base = YCOVVK11 (Cargo gest. pagaré); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_gestion_pagare_restringido`
- Cargo Introducción: `ZRKF_ZBOKCOPA_031` = Métrica base = YCOVVK12 (Cargo Introducción); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_introduccion_restringido`
- Cargo Merchandising: `ZRKF_ZBOKCOPA_032` = Métrica base = YCOVVK13 (Cargo Merchandising); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_merchandising_restringido`
- Cargo Referenciación: `ZRKF_ZBOKCOPA_033` = Métrica base = YCOVVK14 (Cargo Referenciación); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_referenciacion_restringido`
- Cargo Roturas no dev: `ZRKF_ZBOKCOPA_034` = Métrica base = YCOVVK15 (Cargo Roturas no dev); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_roturas_no_dev_restringido`
- Cargo Distribución: `ZRKF_ZBOKCOPA_035` = Métrica base = YCOVVK18 (Cargo Distribución); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_distribucion_restringido`
- Cargo Plataforma: `ZRKF_ZBOKCOPA_036` = Métrica base = YCOVVK19 (Cargo Plataforma); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_plataforma_restringido`
- Cargos Varios: `ZRKF_ZBOKCOPA_037` = Métrica base = YCOVVK03 (Cargos Varios); material restringido (regla 7 de 00_reglas_generales.md) → `cargos_varios_restringido`
- Incidencias aceptada: `ZRKF_ZBOKCOPA_038` = Métrica base = YCOVVKIA (Incidencias aceptada); material restringido (regla 7 de 00_reglas_generales.md) → `incidencias_aceptadas_restringido`
- C. ejerc. anteriores: `ZRKF_ZBOKCOPA_039` = Métrica base = YCOVVKEA (C. ejerc. anteriores); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_ejercicios_anteriores_restringido`
- Promoción Ventas: `ZRKF_ZBOKCOPA_014` = Métrica base = ZPVENTAS (Promoción Ventas); material restringido (regla 7 de 00_reglas_generales.md) → `promocion_ventas_restringida`
- Merchandising/promot: `ZRKF_ZBOKCOPA_018` = Métrica base = YCOVVP08 (Merchandising/promot); material restringido (regla 7 de 00_reglas_generales.md) → `merchandising_promot_restringido`
- Promo Ventas I (Cargo Trade Horizont): `ZRKF_ZBOKCOPA_016` = Métrica base = YCOVVK16 (Cargo Trade Horizont); material restringido (regla 7 de 00_reglas_generales.md) → `promo_ventas_trade_horizont_restringida`
- Cargo Promo cadena: `ZRKF_ZBOKCOPA_017` = Métrica base = YCOVVK17 (Cargo Promo cadena); material restringido (regla 7 de 00_reglas_generales.md) → `cargo_promo_cadena_restringido`
- Promo Ventas (Base): `ZRKF_ZBOKCOPA_015` = Métrica base = YCOVVP73 (Promoción Ventas); material restringido (regla 7 de 00_reglas_generales.md) → `promo_ventas_base_restringida`
- Venta Neta: `ZRKF_ZBOKCOPA_009` = Métrica base = [Venta Neta]; 0MATERIAL = NO 000000000000304646 (CAJA B1 12 DOY 2 FACING 500 TK), NO 000000000000305057 (CAJA B1 12UD 750PULV), 000000000000300000 .. 000000000000599999, # (Sin asignar), 000000000000900068 (FOB+Insurance),  → `venta_neta_restringida`
- Tasas y Canones: `TASAS_Y_CANONES_OPT` = (YCOVVC23 + YCOVVC25) + ZCOVVC28 → `tasas_canones`
- Punto verde (componente de la fórmula): `YCOVVC23` → `punto_verde`
- Etiqueta ecológica (componente de la fórmula): `YCOVVC25` → `etiqueta_ecologica`
- Scrap comercial (componente de la fórmula): `ZCOVVC28` → `scrap_comercial`
- Coste Venta: `COSTVENT_OPT3` = ((([Coste Venta CR-Cpro(fix v0)] + [Coste Venta CR-Cpro(fix v0]) + [Coste Venta CE-CPro (fix v0)]) + [Coste Venta CE-Cpro (fix v1)]) + [Coste Venta CR-CPro (fix)] → `coste_venta_simplificado`
- Margen Bruto: `MGBRUTO_OPT3` = (([Venta Neta restringida] - [Tasas y Canones]) - [Coste Venta (simplif)]) - [Impuesto Plasticos] → `margen_bruto_simplificado`
- Transporte Total: (fórmula en la descripción de la medida) → `transporte_total`
- Transporte: `ZGAS_TRNS` → `transporte`
- Penalizaciones serv. cliente: `YCOVVC17` → `penalizaciones_servicio_cliente`
- Margen Distribución: `MGDISTR_OPT3` = ([Margen Bruto (cte vta cimpl)] - ZGAS_TRNS) - YCOVVC17 → `margen_distribucion_simplificado`
- Unidades sin cargo: `ZRKF_ZBOKCOPA_042` = Métrica base = [Unidades totales]; ZVRGAR = B → `unidades_sin_cargo`
- TI Acciones Ciales: `ZTI_ACCOM` → `ti_acciones_comerciales`
- Marketing: `ZMARKET` → `marketing`
- Promo Trade: `ZPTRADE` → `promo_trade`
- Promocion Cliente: `YCOVVP32` → `promocion_cliente`
- Promo Estadist. Cliente TRD: `PROM_EST_CTE` = ((YCOVVP60 + YCOVVP61) + YCOVVP62) + YCOVVP63 → `promo_estadistica_cliente_trd`
- Otros Trade: `YCOVVC13` → `otros_trade`
- Promoción mat.varios: `YCOVVP31` → `promocion_mat_varios`
- Trade (Obsequios): `YCOVVP04` → `obsequios`
- Margen Comercial: `MGCIAL_OPT3` = [Margen Distribución (simplf)] - ZTI_ACCOM → `margen_comercial_simplificado`

Diferencias y motivo: No se comprueba la fila «Acciones Comerciales» (estructura propia de la query, sin medida global en BW).

### MKT_CUENTA_RES_PBI_ZMSCOPA: PBI Cuenta de Resultados P&L 3 (MC)

- **BW**: InfoProvider `ZMSCOPA`.
- **Databricks**: metric view `mv_cuenta_resultados` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0VERSION = # (Real), 0 (Previsión (0)), 1 (Objetivo (1)), 10 (OBSOLETA - SI2013-01227); 0CALMONTH2 = Mes Intervalo, Mes Intervalo; 0CALYEAR = Año, Año; 0COMP_CODE = Sociedad; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A); 0MATERIAL__0MATL_TYPE = FERT, HAWA, # (Sin asignar); 0MATERIAL__YCOPAPH1 = Marca; 0MATERIAL__YCOPAPH2 = Submarca; 0SALESORG = Organización de Ventas.

Fila o columna de BW → definición en BW → medida en Databricks:
- Unidades totales (en BW la fila apunta a «Unidades totales (facturadas)»: solo tipo F): `ZRKF_ZBOKCOPA_041` → `unidades_facturadas`
- Venta tarifa: `ZRKF_ZMSCCOPA_004` = Métrica base = YCOVVC00 (Venta tarifa); material restringido (regla 7 de 00_reglas_generales.md) → `venta_tarifa_restringida_zmscopa`
- Descuentos: (fórmula en la descripción de la medida) → `descuentos_total`
- VTA FACTURADA: `RCVTACOPA_OPT` → `venta_facturada`
- Rappel + Cargos: `RAPMASCARGO_OPT_ZMSCOPA` = ([Rappel fuera factura restringido] * -(1)) + [Cargos restringido] → `rappel_cargos_zmscopa`
- Rappel fuera factura: `YCOVVC24` → `rappel_fuera_factura`
- Cargo Aniversario: `YCOVVK00` → `cargo_aniversario`
- Cargo Aperturas: `YCOVVK01` → `cargo_aperturas`
- Cargos DPP Cadena: `YCOVVK02` → `cargos_dpp_cadena`
- Cargo Cartelería/ fo: `YCOVVK06` → `cargo_carteleria`
- Cargo Publicidad: `YCOVVK07` → `cargo_publicidad`
- Cargo Exposición: `YCOVVK08` → `cargo_exposicion`
- Cargo Gama: `YCOVVK09` → `cargo_gama`
- Cargo gest. central: `YCOVVK10` → `cargo_gestion_central`
- Cargo gest. pagaré: `YCOVVK11` → `cargo_gestion_pagare`
- Cargo Introducción: `YCOVVK12` → `cargo_introduccion`
- Cargo Merchandising: `YCOVVK13` → `cargo_merchandising`
- Cargo Referenciación: `YCOVVK14` → `cargo_referenciacion`
- Cargo Roturas no dev: `YCOVVK15` → `cargo_roturas_no_dev`
- Cargo Distribución: `YCOVVK18` → `cargo_distribucion`
- Cargo Plataforma: `YCOVVK19` → `cargo_plataforma`
- Cargos Varios: `YCOVVK03` → `cargos_varios`
- Incidencias aceptada: `YCOVVKIA` → `incidencias_aceptadas`
- C. ejerc. anteriores: `YCOVVKEA` → `cargo_ejercicios_anteriores`
- Promoción Ventas: `ZRKF_ZBOKCOPA_014` → `promocion_ventas_restringida`
- Merchandising/promot: `ZRKF_ZBOKCOPA_018` → `merchandising_promot_restringido`
- Cargo Promo cadena: `ZRKF_ZBOKCOPA_017` → `cargo_promo_cadena_restringido`
- Promo Ventas I (Cargo Trade Horizont): `ZRKF_ZBOKCOPA_016` → `promo_ventas_trade_horizont_restringida`
- Promo Ventas (Base): `ZRKF_ZBOKCOPA_015` → `promo_ventas_base_restringida`
- Venta Neta: `ZRKF_ZMSCOPA_009` = Métrica base = [Venta Neta]; 0MATERIAL = NO 000000000000304646 (CAJA B1 12 DOY 2 FACING 500 TK), NO 000000000000305057 (CAJA B1 12UD 750PULV), 000000000000300000 .. 000000000000599999, # (Sin asignar), 000000000000900068 (FOB+Insurance), 0 → `venta_neta_restringida_zmscopa`
- Tasas y Canones: `TASAS_Y_CANONES_OPT` → `tasas_canones`
- Punto verde (componente de la fórmula): `YCOVVC23` → `punto_verde`
- Etiqueta ecológica (componente de la fórmula): `YCOVVC25` → `etiqueta_ecologica`
- Scrap comercial (componente de la fórmula): `ZCOVVC28` → `scrap_comercial`
- Coste Venta (simplificado de ZMSCOPA): `ZCK_ZMSCOPA_COSTEVENT_OPT3` = (([Coste Venta CR-Cpro(fix v0] + [Coste Venta CR-CPro (fix)]) + [Coste Venta CE-Cpro (fix v1)]) + [Coste Venta CE-CPro (fix v#)] → `coste_venta_simplificado_zmscopa`
- Margen Bruto: `MGBRUT_OPT_ZMSCOPA` = (([Venta Neta restringida] - [Tasas y Canones]) - [Coste Venta]) - [Impuesto Plasticos] → `margen_bruto_old_zmscopa`
- Transporte Total: (fórmula en la descripción de la medida) → `transporte_total`
- Transporte: `ZGAS_TRNS` → `transporte`
- Penalizaciones serv. cliente: `YCOVVC17` → `penalizaciones_servicio_cliente`
- Margen Distribución: `MGDISTR_OPT_ZMSCOPA` = ([Margen Bruto OLD] - ZGAS_TRNS) - YCOVVC17 → `margen_distribucion_old_zmscopa`
- Promo Trade: `ZPTRADE` → `promo_trade`
- Promocion Cliente: `YCOVVP32` → `promocion_cliente`
- Promo Estadist. Cliente TRD: `PROM_EST_CTE` → `promo_estadistica_cliente_trd`
- Otros Trade: `YCOVVC13` → `otros_trade`
- Promoción mat.varios: `YCOVVP31` → `promocion_mat_varios`
- Trade (Obsequios): `YCOVVP04` → `obsequios`
- MC sin MKT S/VN: (fórmula en la descripción de la medida) → `mc_sin_marketing_old_zmscopa`

Diferencias y motivo: Se comprueba el objetivo de 2026, que ya no cambia (real y previsión de 2026 se siguen moviendo).

## mv_ingreso_comercial

### VT_COEF_VNN_OPT2: Ventas Ingreso Cial Bot

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_ingreso_comercial` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = 1 (Enero) .. Mes (obligatorio), 1 (Enero) .. Mes (obligatorio); 0CALYEAR = Año Int, Año Int; 0COMP_CODE = Sociedad; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A); 0VERSION = # (Real).

Fila o columna de BW → definición en BW → medida en Databricks:
- Botellas: `BOTELLAS_OPT` = NODIM(&VAR_LABOR&) * YCOVVQ00 → `botellas`
- Unid totales: `YCOVVQ00` → `unidades_totales`
- Unid Bonif: `YCOVVQ02` → `unidades_bonificadas`
- Venta tarifa: `YCOVVC00` → `venta_tarifa`
- Descuentos: `ZDESC` → `descuentos`
- DDP Financiero: `YCOVVC27` → `ddp_financiero`
- VTA FACTURADA: `RCVTACOPA_OPT` = =(ZVENTFACT) → `venta_facturada`
- Cargos: `ZCARG` → `cargos`
- Promoción Ventas: `ZPVENTAS` → `promocion_ventas`
- Venta Neta: `VENTANETA_OPT` = ((ZVENTFACT - ([Rappel fuera factura (calc)] * -(1))) - ZCARG) - ZPVENTAS → `venta_neta`
- Car+Rap+PrVtas: `CARMASPROMOV_OPT` = (ZPVENTAS + ZCARG) + (YCOVVC24 * -(1)) → `cargos_rappel_promo_ventas`
- Promo Trade: `ZPTRADE` → `promo_trade`
- Ingreso Cial: `INCIAL_OPT` = [Venta Neta] - ZPTRADE → `ingreso_comercial`
- % Dto.: `P_DTO` = ZDESC %A YCOVVC00 → `pct_dto`
- % T. Cargos: `TLCARGOSPCT_OPT` = (ZCARG - YCOVVC24) %A [Venta Facturada] → `pct_total_cargos`
- % Car+Rap+PrVtas: `PCARGOPROMOV_OPT` = [Car+Rap+PrVtas] %A [Venta Facturada] → `pct_car_rap_prvtas`
- Coef Cial: `COEFCIAL_OPT` = [Ingreso Cial] %A YCOVVC00 → `coef_comercial`
- Ingreso Cial Bot: `INGCIALUNIT_OPT` = [Ingreso Cial] / [Botellas] → `ingreso_comercial_botella`
- Venta Neta Ud: (fórmula en la descripción de la medida) → `venta_neta_unidad`

Diferencias y motivo: Los porcentajes y precios unitarios se calculan después de sumar, como en BW (no se suman porcentajes).

### VT_COEF_VNN_2: Ventas Ingreso Cial Bot (Detalle)

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_ingreso_comercial` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = 1 (Enero) .. Mes (obligatorio); 0CALYEAR = Año Int, Año Int; 0COMP_CODE = Sociedad; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A); 0VERSION = # (Real).

Fila o columna de BW → definición en BW → medida en Databricks:
- Botellas: `BOTELLAS_OPT` = NODIM(&VAR_LABOR&) * YCOVVQ00 → `botellas`
- Unid totales: `YCOVVQ00` → `unidades_totales`
- Unid Bonif: `YCOVVQ02` → `unidades_bonificadas`
- Venta tarifa: `YCOVVC00` → `venta_tarifa`
- Descuentos: `ZDESC` → `descuentos`
- DDP Financiero: `YCOVVC27` → `ddp_financiero`
- VTA FACTURADA: `RCVTACOPA_OPT` = =(ZVENTFACT) → `venta_facturada`
- Cargos: `ZCARG` → `cargos`
- Promoción Ventas: `ZPVENTAS` → `promocion_ventas`
- Venta Neta: `VENTANETA_OPT` = ((ZVENTFACT - ([Rappel fuera factura (calc)] * -(1))) - ZCARG) - ZPVENTAS → `venta_neta`
- Car+Rap+PrVtas: `CARMASPROMOV_OPT` = (ZPVENTAS + ZCARG) + (YCOVVC24 * -(1)) → `cargos_rappel_promo_ventas`
- Promo Trade: `ZPTRADE` → `promo_trade`
- Ingreso Cial: `INCIAL_OPT` = [Venta Neta] - ZPTRADE → `ingreso_comercial`

### VT_COEF_VNN_3: Ventas Ingreso Cial Bot (Detalle unitario)

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_ingreso_comercial` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = 1 (Enero) .. Mes (obligatorio), 1 (Enero) .. Mes (obligatorio); 0CALYEAR = Año Int, Año Int; 0COMP_CODE = Sociedad; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A); 0VERSION = # (Real).

Fila o columna de BW → definición en BW → medida en Databricks:
- Vta Tarifa unit: (fórmula en la descripción de la medida) → `venta_tarifa_unidad`
- Vta Fra unitaria: (fórmula en la descripción de la medida) → `venta_facturada_unidad`
- Vta Neta s/TRPU: (fórmula en la descripción de la medida) → `venta_neta_sin_promo_unidad`
- Vta Neta Total: (fórmula en la descripción de la medida) → `venta_neta_unidad`
- % Margen Distribución sobre VN: (fórmula en la descripción de la medida) → `pct_margen_distribucion_old`
- % Margen Comercial sin MK sobre VN: `P_MC_S_MKT` = [MC_S_MKT_TOT] %A [Venta Neta] → `pct_mc_sin_marketing_old`

Diferencias y motivo: Los márgenes usan el coste de la venta decidido mes a mes: se suman los meses y después se divide.

## mv_seguimiento_clientes_pbi

### PBI_SEG_CLI_VNE_Q004: Power BI Cierres (años de la variable «Año actual»)

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_seguimiento_clientes_pbi` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALYEAR = Año Actual .. Año Actual; 0CUSTOMER = NO 1727 (KHLLOREDA PORTUGAL, UNIPESSOAL LDA.); 0CUST_SALES__0CUST_GROUP = NO 20 (Empleados); 0CUST_SALES__0SALES_GRP = NO 413 (Méjico), NO 419 (Panama); 0SALESORG = ES10.

Fila o columna de BW → definición en BW → medida en Databricks:
- Venta Neta Real / Prev / Objetivo (fila de cada versión): `VENTANETA_OPT` = ((ZVENTFACT - ([Rappel fuera factura (calc)] * -(1))) - ZCARG) - ZPVENTAS → `venta_neta`
- Importe Facturado (fila de versión real): `RCVTACOPA_OPT` = =(ZVENTFACT) → `venta_facturada`

### PBI_SEG_CLI_VNE_Q004 (año menor): Power BI Cierres: columnas «Año Ant» hasta el mes actual

- **Databricks**: metric view `mv_seguimiento_clientes_pbi` sobre `vw_cubo_zmscopa`.

Fila o columna de BW → definición en BW → medida en Databricks:
- Importe Facturado Acum Año Ant (venta neta real): `VENTANETA_OPT` → `venta_neta`
- Importe Facturado Acum (venta facturada real): `RCVTACOPA_OPT` → `venta_facturada`

### PBI_SEG_CLI_VNE_Q005: Power BI Año cerrado

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_seguimiento_clientes_pbi` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALYEAR = 2018 .. 2021; 0SALESORG = ES10.

Fila o columna de BW → definición en BW → medida en Databricks:
- Importe Facturado Año ant (año 2020): `SEL_VENTA_NETA_REAL` = Métrica base = [Venta Neta restringida]; 0VERSION = # (Real) → `venta_neta_real`
- Importe Facturado (año 2021): `SEL_VENTA_NETA_REAL` = Métrica base = [Venta Neta restringida]; 0VERSION = # (Real) → `venta_neta_real`

Diferencias y motivo: Pese al nombre, las columnas «Importe Facturado» de esta query son venta neta real (Venta Neta Real). No se comprueban PREV. ACUM y OBJ. ACUM: dependen de variables de fecha relativas al día de hoy.

### PBI_SEG_CLI_VNE_Q005 (acumulado): Power BI Año cerrado: venta neta acumulada de los meses cerrados

- **Databricks**: metric view `mv_seguimiento_clientes_pbi` sobre `vw_cubo_zmscopa`.

Fila o columna de BW → definición en BW → medida en Databricks:
- Venta Neta acumulada meses cerrados / EST. ACUM: `SEL_VENTA_NETA_REAL` → `venta_neta_real`

### PBI_SEG_CLI_VNE_Q002: Power BI Seguimiento Clientes VNE: columnas del año anterior

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_seguimiento_clientes_pbi` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH = GE 01.2022 (Enero 2022); 0MATERIAL = 000000000000500000 .. 000000000000599999; 0SALESORG = ES10.

Fila o columna de BW → definición en BW → medida en Databricks:
- Unidades Facturadas. Año Anterior (fila de versión real): `ZRKF_ZBOKCOPA_041` = Métrica base = [Unidades totales]; ZVRGAR = F → `unidades_facturadas`
- Unidades Prev Año Anterior: (fórmula en la descripción de la medida) → `unidades_prevision`
- Unidades Objei Año Anterior: `SEL_UN_OBJ` → `unidades_objetivo`

Diferencias y motivo: Solo se comprueban las columnas del año anterior: las de 2026 (estimado, mes actual, meses abiertos) dependen del día en que se ejecuta la query en BW.

### PBI_SEG_CLI_VNE_Q002 (venta neta): Power BI Seguimiento Clientes VNE: venta neta real del año anterior

- **Databricks**: metric view `mv_seguimiento_clientes_pbi` sobre `vw_cubo_zmscopa`.

Fila o columna de BW → definición en BW → medida en Databricks:
- Importe Facturado Acum Año Ant (venta neta real): `SEL_VENTA_NETA_REAL` → `venta_neta_real`

## mv_seguimiento_clientes_mensual

### VT_SEGUIMIENTO_CLIE_MOPT_VNE: Seguimiento Clientes Mensual VNEst

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_seguimiento_clientes_mensual` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = 1 (Enero) .. Mes (obligatorio); 0COMP_CODE = Sociedad; 0CUST_SALES = Clientes [jerarquía A], ~ROOT (Jerarquía estándar) [jerarquía A]; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A).

Fila o columna de BW → definición en BW → medida en Databricks:
- UN FACT. (2025): `SEL_UNID_REAL` = Métrica base = YCOVVQ00 (Unidades totales); 0VERSION = # (Real) → `unidades_reales`
- FACT (2025): `SEL_VENTA_REAL` → `venta_real`
- VTA NETA (2025): `SEL_VENTA_NETA_REAL` = Métrica base = [Venta Neta restringida]; 0VERSION = # (Real) → `venta_neta_real`
- OBJ UNIT (2026): `SEL_UN_OBJ` = Métrica base = [Unidades Totales]; 0VERSION = 1 (Objetivo (1)) → `unidades_objetivo`
- OBJ VENTAS (2026): `SEL_VNTOBJ_OPT` = Métrica base = [VTA FACTURADA restringido]; 0VERSION = 1 (Objetivo (1)) → `venta_objetivo`
- OBJ VTA NETA (2026): `SEL_VTA_NT_OBJ` = Métrica base = [Venta Neta restringida]; 0VERSION = 1 (Objetivo (1)) → `venta_neta_objetivo`

Diferencias y motivo: **Diferencia conocida en las columnas de estimado de 2026** (UN EST, FACT EST, VTA NETA EST: 552 unidades, 1.418,71 € y 799,37 €): dos devoluciones ZRE sin entrega (pedidos 1300003970 y 1300003974) que Databricks pone en julio y mayo (fecha VDATU, como el extractor) y BW en el mes de creación. Es de `fct_pedidos_sd`; por eso esas columnas no se comprueban aquí. El resto de meses, igual al céntimo.

### VT_SEGUIMIENTO_CLIENTES_MOPT: Ventas Seguimiento Clientes Mensual

- **BW**: InfoProvider `ZBOKCOPA`.
- **Databricks**: metric view `mv_seguimiento_clientes_mensual` sobre `vw_cubo_zmscopa`.
- **Restricciones fijas en BW**: 0CALMONTH2 = 1 (Enero) .. Mes (obligatorio); 0COMP_CODE = Sociedad; 0CUST_SALES = Clientes [jerarquía A]; 0CUST_SALES__0SALES_GRP = Grupo vendedores (A), Grupo vendedores (A); 0CUST_SALES__0SALES_OFF = Oficina de ventas (A), Oficina de ventas (A).

Fila o columna de BW → definición en BW → medida en Databricks:
- UN FACT. (2025): `SEL_UNID_REAL` = Métrica base = YCOVVQ00 (Unidades totales); 0VERSION = # (Real) → `unidades_reales`
- FACT (2025): `SEL_VENTA_REAL` → `venta_real`
- OBJ UNIT (2026): `SEL_UN_OBJ` = Métrica base = [Unidades Totales]; 0VERSION = 1 (Objetivo (1)) → `unidades_objetivo`
- OBJ VENTAS (2026): `SEL_VNTOBJ_OPT` → `venta_objetivo`

Diferencias y motivo: UN EST y FACT EST (estimado de 2026) no se comprueban, por la misma diferencia conocida de la query anterior.

## mv_transporte

### TRANS04: KPI-Distribución directa

- **BW**: InfoProvider `GTRANS`.
- **Databricks**: metric view `mv_transporte` sobre `vw_cubo_gtrans`.
- **Restricciones fijas en BW**: 0CALYEAR = Año (opción de selección); 0DEL_TYPE = NO ZLR, NO YNL; 0FCITEMTYP = Y000, Y001, Y200, # (Sin asignar), Y300, Y003, Y002; 0ROUTE = NO OI0000; 0SHIP_POINT = NO PT10; 0SHIP_TO = NO AL_ES00 (ALMACÉN PLANTA), NO AL_ES19 (CARRERAS A&D MADRID (SESEÑA IV)), NO AL_ES10 (Fábrica Canovellas), NO AL_WM01 (Almacén WM), NO 1726 (KH Lloreda España S.A.), NO AL_ES13 (AUMARTRANS LLINARS), NO 1727 (KHLLOREDA PORTUGAL, UNIPESSOAL LDA.), NO AL_ES15 (AUMARTRANS GRANOLLERS), NO 3365 (TRANSPORTE Y COMERCIAL TRESSA LTDA.), NO 3143 (ENTEX EXTERN); 0SHTYP = NO Y003, NO Y001.

Fila o columna de BW → definición en BW → medida en Databricks:
- Total coste: `0FCNETVALUE` → `coste`
- Coste OL: (fórmula en la descripción de la medida) → `coste_operador_logistico`

Diferencias y motivo: En BW la columna «Coste Directo» de esta query no tiene restricción y es igual al total (descuido de BW); aquí `coste_directo` es solo el directo. Kilos y número de entregas tienen diferencias pequeñas explicadas (BW conserva entregas cuyo transporte hoy no está finalizado en SAP): no se comprueban.

### TRANS07: Gastos de transporte en general (gastos y kilos)

- **BW**: InfoProvider `GTRANS`.
- **Databricks**: metric view `mv_transporte` sobre `vw_cubo_gtrans`.
- **Restricciones fijas en BW**: 0CALMONTH = Año natural/Mes; 0CALYEAR = Año (opción de selección).

Fila o columna de BW → definición en BW → medida en Databricks:
- Val.neto gst.porte (fila Entregas / fila Interno): `0FCNETVALUE` → `coste`

### TRANS07_BO: Gastos de transporte en general (gastos y kilos) BO

- **BW**: InfoProvider `GTRANS`.
- **Databricks**: metric view `mv_transporte` sobre `vw_cubo_gtrans`.
- **Restricciones fijas en BW**: 0CALMONTH = Últimos 12 meses excluyendo el mes actual.

Fila o columna de BW → definición en BW → medida en Databricks:
- Coste Total: `0FCNETVALUE` → `coste`
- Coste entregado propio: (fórmula en la descripción de la medida) → `coste_directo`
- Coste entregado ajeno: (fórmula en la descripción de la medida) → `coste_operador_logistico`
- Total kilos: `0GRS_WGT_DL` → `kilos`
- Total kilos propios: (fórmula en la descripción de la medida) → `kilos_directos`
- Total kilos ajenos: (fórmula en la descripción de la medida) → `kilos_operador_logistico`

Diferencias y motivo: Meses que no se comprueban: enero y febrero de 2026 (un coste de 872 € que BW pone en enero y SAP en febrero: error del delta de BW), abril, mayo y agosto (kilos de entregas que BW conserva con el transporte reabierto; mayo además 42 € de una entrega borrada en SAP que BW no anula). En octubre solo el coste.

### TRANS08: Detalle de gastos por agente/transportista/concepto

- **BW**: InfoProvider `GTRANS`.
- **Databricks**: metric view `mv_transporte` sobre `vw_cubo_gtrans`.
- **Restricciones fijas en BW**: 0CALMONTH = Año natural/Mes; 0CALYEAR = Año (opción de selección).

Fila o columna de BW → definición en BW → medida en Databricks:
- Val.neto gst.porte (fila Entregas / fila Interno, sin el 3365 en internos): `0FCNETVALUE` → `coste`

### TRANS05: KPI Movimientos (distribución)

- **BW**: InfoProvider `ODS_TRAN`.
- **Databricks**: metric view `mv_transporte` sobre `vw_cubo_gtrans`.
- **Restricciones fijas en BW**: 0CALMONTH = Año natural/Mes; 0CALYEAR = Año natural; 0DELIV_NUMB__0SHTYP = NO # (Sin asignar), NO Y001, NO Y003; 0DEL_TYPE = NO ZLR, NO LB; 0DTSHP_EACT = Fecha fin de transporte; 0GOODSMV_ST = C; 0ROUTE = NO OI0000, NO OI0000; 0SHIP_POINT = NO ES13; 0SHIP_TO = NO AL_WM01 (Almacén WM), NO AL_ES10 (Fábrica Canovellas), NO AL_ES19 (CARRERAS A&D MADRID (SESEÑA IV)), NO AL_ES00 (ALMACÉN PLANTA), NO AL_ES13 (AUMARTRANS LLINARS), NO 1726 (KH Lloreda España S.A.), NO 1727 (KHLLOREDA PORTUGAL, UNIPESSOAL LDA.), NO AL_ES15 (AUMARTRANS GRANOLLERS), NO 3143 (ENTEX EXTERN).

Diferencias y motivo: Lee el DSO ODS_TRAN con medidas que no están en `fct_transporte` (palets, unidades de picking y unidades completas): sale de `fct_entregas_sd` y se comprueba en su propio metric view, `mv_entregas`.

## mv_costes_co

### ZCO_OM_CCA_Q0001: Costes por Centro de Coste

- **BW**: InfoProvider `0CCA_C11`.
- **Databricks**: metric view `mv_costes_co` sobre `vw_cubo_0coom_c02`.
- **Restricciones fijas en BW**: 0CO_AREA = Sociedad CO (entrada de valor individual, obligatoria); 0CURTYPE = 20; 0FISCYEAR = Ejercicio (entrada valor individual, obligatoria) .. Ejercicio actual (entrada valor individual, obligatorio).

Fila o columna de BW → definición en BW → medida en Databricks:
- Cst.reales (12 meses): `0CCA_C11_RK002` = Métrica base = 0AMOUNT (Importe); 0CO_DOC_NO = NO #; 0DB_CR_IND = S; 0METYPE = 1000; 0VALUATION = # (Sin asignar); 0VERSION = 0 (Previsión (0)); 0VTSTAT = #; 0VTYPE = 10 → `costes_reales`
- Cst.plan (12 meses): `ZCCA_C11_RK001_1` → `costes_plan_prevision`

### ZCO_OM_CCA_Q0001_1: Costes por Centro de Coste (Plan/Objetivo)

- **BW**: InfoProvider `0COOM_C02`.
- **Databricks**: metric view `mv_costes_co` sobre `vw_cubo_0coom_c02`.
- **Restricciones fijas en BW**: 0CO_AREA = Sociedad CO (entrada de valor individual, obligatoria); 0CURTYPE = 20; 0FISCYEAR = Ejercicio (entrada valor individual, obligatoria).

Fila o columna de BW → definición en BW → medida en Databricks:
- Cst.reales (12 meses): `0CCA_C11_RK002` → `costes_reales`
- Cst.plan (12 meses): `ZCCA_C11_RK001_1` = Métrica base = 0AMOUNT (Importe); 0DB_CR_IND = S; 0METYPE = 1000; 0VALUATION = # (Sin asignar); 0VERSION = Version obl; 0VTSTAT = #; 0VTYPE = 20 → `costes_plan_objetivo`

### PBI_OM_CCA_Q0001: PBI Costes por Centro de Coste

- **BW**: InfoProvider `0COOM_C02`.
- **Databricks**: metric view `mv_costes_co` sobre `vw_cubo_0coom_c02`.
- **Restricciones fijas en BW**: 0CURTYPE = 20; 0FISCYEAR = Ejercicio (intervalo).

Fila o columna de BW → definición en BW → medida en Databricks:
- Costes reales: `0CCA_C11_RK002` → `costes_reales`
- Costes plan: `ZCCA_C11_RK001_1` = Métrica base = 0AMOUNT (Importe); 0DB_CR_IND = S; 0METYPE = 1000; 0VALUATION = # (Sin asignar); 0VERSION = Version obl; 0VTSTAT = #; 0VTYPE = 20 → `costes_plan_prevision`

### ZMKT_COSTES2: Costes Marketing x Orden

- **BW**: InfoProvider `0COOM_C02`.
- **Databricks**: metric view `mv_costes_co` sobre `vw_cubo_0coom_c02`.
- **Restricciones fijas en BW**: 0COORDER = MARKETING (Órdenes de Acciones de Marketing) [jerarquía MARKETING], MARKETING (Órdenes de Acciones de Marketing) [jerarquía MARKETING]; 0COSTELMNT = NO 640000 .. 649999; 0CURTYPE = 10; 0FISCYEAR = Ejercicio (entrada valor individual, obligatoria).

Fila o columna de BW → definición en BW → medida en Databricks:
- Cst.reales (12 meses): `0CCA_C11_RK002` → `costes_reales`
- Cst.plan (12 meses): `ZCCA_C11_RK001_1` = Métrica base = 0AMOUNT (Importe); 0DB_CR_IND = S; 0METYPE = 1000; 0VALUATION = # (Sin asignar); 0VERSION = Version obl; 0VTSTAT = #; 0VTYPE = 20 → `costes_plan_prevision`

### ZMKT_COSTES3: Costes Marketing x CECO

- **BW**: InfoProvider `0COOM_C02`.
- **Databricks**: metric view `mv_costes_co` sobre `vw_cubo_0coom_c02`.
- **Restricciones fijas en BW**: 0COSTCENTER = ES10/40301 (Consumer Marketing) [jerarquía ES10JE_KH_ES10], ES10/70008 (Comunicación) [jerarquía ES10JE_KH_ES10], ES10/70004 (Prospección Internac) [jerarquía ES10JE_KH_ES10]; 0COSTELMNT = NO 640000 .. 649999; 0CO_AREA = Sociedad CO (entrada de valor individual, obligatoria); 0CURTYPE = 10; 0FISCYEAR = Ejercicio (entrada valor individual, obligatoria).

Fila o columna de BW → definición en BW → medida en Databricks:
- Cst.reales (12 meses): `0CCA_C11_RK002` → `costes_reales`
- Cst.plan (12 meses): `ZCCA_C11_RK001_1` = Métrica base = 0AMOUNT (Importe); 0DB_CR_IND = S; 0METYPE = 1000; 0VALUATION = # (Sin asignar); 0VERSION = Version obl; 0VTSTAT = #; 0VTYPE = 20 → `costes_plan_prevision`

Diferencias y motivo: Cada nodo de la jerarquía de BW tiene un solo centro de coste, con el mismo número.

### ZTRD_COSTES2: Costes Trade x Orden (Jerarquía)

- **BW**: InfoProvider `0COOM_C02`.
- **Databricks**: metric view `mv_costes_co` sobre `vw_cubo_0coom_c02`.
- **Restricciones fijas en BW**: 0COORDER = TRADE (ordenes Trade) [jerarquía MKT-TRD]; 0COSTELMNT = NO 640000 .. 649999; 0CURTYPE = 10; 0FISCYEAR = Ejercicio (entrada valor individual, obligatoria).

Fila o columna de BW → definición en BW → medida en Databricks:
- Cst.reales (12 meses): `0CCA_C11_RK002` → `costes_reales`
- Cst.plan (12 meses): `ZCCA_C11_RK001_1` = Métrica base = 0AMOUNT (Importe); 0DB_CR_IND = S; 0METYPE = 1000; 0VALUATION = # (Sin asignar); 0VERSION = Version obl; 0VTSTAT = #; 0VTYPE = 20 → `costes_plan_prevision`

### ZTRD_COSTES3: Costes Trade x Orden (multicubo ZCOOMPA2 = 0COOM_C02)

- **BW**: InfoProvider `ZCOOMPA2`.
- **Databricks**: metric view `mv_costes_co` sobre `vw_cubo_0coom_c02`.
- **Restricciones fijas en BW**: 0COORDER = TRADE (ordenes Trade) [jerarquía MKT-TRD]; 0COSTELMNT = NO 640000 .. 649999; 0CURTYPE = 10; 0FISCYEAR = Ejercicio (entrada valor individual, obligatoria); 0PIOBJSV = NO 0COR.

Fila o columna de BW → definición en BW → medida en Databricks:
- Cst.reales (12 meses; sin exigir documento CO): `ZCCA_C11_RK002_5` → `costes_reales_sin_documento`
- Cst.plan (12 meses): `ZCCA_C11_RK001_1` → `costes_plan_prevision`

Diferencias y motivo: ZCOOMPA2 es 0COOM_C02 más una parte (ZCOIMOR) que no aporta medidas: se lee el mismo origen que las demás.

## mv_precios_material

### BO_EP_MAT: EVOLUCION PRECIOS. MAT y Peso Std

- **BW**: InfoProvider `MCOPC`.
- **Databricks**: metric view `mv_precios_material` sobre `sap_proxy_fct_costes_producto`.
- **Restricciones fijas en BW**: 0CALMONTH = Año natural/Mes (valor individual, entrada obligatoria); 0COMP_CODE = ES10 (KH Lloreda España); 0CURTYPE = 10; 0MATERIAL = ZMATXMAT.

Fila o columna de BW → definición en BW → medida en Databricks:
- STD PLAN Base 100 (precio real / precio estándar): (fórmula en la descripción de la medida) → `std_plan_base_100`

Diferencias y motivo: Comprobados con SQL los 151 materiales con valor de septiembre de 2025 (los 7 restantes salen 0 en BW: sin entradas ZU); aquí se repiten 6.

### BO_LEX_MAT: Costes MAT y Peso Std

- **BW**: InfoProvider `MCOPC`.
- **Databricks**: metric view `mv_precios_material` sobre `sap_proxy_fct_costes_producto`.
- **Restricciones fijas en BW**: 0CALMONTH = Año natural/Mes (valor individual, entrada obligatoria); 0COMP_CODE = ES10 (KH Lloreda España); 0CURTYPE = 10; 0MATERIAL = Coste x Mat.

Fila o columna de BW → definición en BW → medida en Databricks:
- STD PLAN Base 100 (precio real / precio estándar): (fórmula en la descripción de la medida) → `std_plan_base_100`

Diferencias y motivo: Comprobados con SQL los 151 materiales con valor de septiembre de 2025 (los 7 restantes salen 0 en BW: sin entradas ZU); aquí se repiten 6. BO_LEX_MAT devuelve exactamente lo mismo que BO_EP_MAT.

### ZMM_PIP_Q001: Materiales: PIP por meses (ZMMPREC)

- **BW**: InfoProvider `ZMMPREC`.
- **Databricks**: metric view `mv_precios_material` sobre `sap_proxy_fct_costes_producto`.
- **Restricciones fijas en BW**: 0CALMONTH = Año natural/Mes (valor individual, entrada obligatoria) .. Año natural/Mes (valor individual, entrada obligatoria); 0MATERIAL = ZMATXMAT.

Fila o columna de BW → definición en BW → medida en Databricks:
- Precio de material: `0PRICE_MAT` → `precio_material`

Diferencias y motivo: Precio por 1.000 unidades (base del precio de KH). BW devuelve 9.154 materiales con precio en septiembre de 2025.

## mv_pedidos

### VT_MOTIVO_RECHAZO: Ventas Motivo de Rechazo

- **BW**: InfoProvider `ISDANCOM`.
- **Databricks**: metric view `mv_pedidos` sobre `vw_cubo_isdancom`.
- **Restricciones fijas en BW**: 0CALMONTH2 = Mes Intervalo; 0CALYEAR = Año Int; 0CUST_SALES = NO 10/10/ES10/1727 [jerarquía A]; 0SALESORG = Organización de ventas.

Fila o columna de BW → definición en BW → medida en Databricks:
- Unidades de reparto anulado: `YSDUDREP` → `unidades_rechazadas`
- Importe de reparto anulado: `YSDIMPREP` → `importe_rechazado`

### MK_CIERRE_UNIDAD_PRESU: Cierre de unidades frente a presupuesto

- **BW**: InfoProvider `ISDANCOM`.
- **Databricks**: metric view `mv_pedidos` sobre `vw_cubo_isdancom`.
- **Restricciones fijas en BW**: 0CALMONTH2 = Mes; 0CALYEAR = Año Mayor (OBL), Año Menor (OBL).

Fila o columna de BW → definición en BW → medida en Databricks:
- UN (año menor) / UN FACT (año mayor): `YSDUDFAC` → `unidades_facturadas`
- UN PPTO (año mayor, versión 0): no se compara, ver nota: (fórmula en la descripción de la medida) → `unidades_presupuesto`

Diferencias y motivo: Se usan años cerrados (2025 frente a 2024) para que la cifra no se mueva. **Septiembre de 2024 no se compara:** BW tiene 23.400 unidades más, la factura 3100233996 del pedido 1000253905, cuya entrega (2000285456) se borró en SAP después de facturarla; `fct_pedidos_sd` llega a las facturas a través de la entrega y la pierde (es el único caso desde 2018; pendiente de decidir si se corrige).

**«UN PPTO» no se compara:** BW lo lee del cubo ZKCOPA02, que tiene el mismo plan cargado varias veces sin borrar las peticiones anteriores (enero de 2026: 4 veces 2.568.672 y 2 veces 2.404.366 = 14.754.808, unas 6 veces el plan real). Error de BW: aquí `unidades_presupuesto` es el plan de la versión 000 de ZBOKCOPA una sola vez.

### PED_DIA_Q002: Pedidos diarios último mes

- **BW**: InfoProvider `ZISDCOMD`.
- **Databricks**: metric view `mv_pedidos` sobre `vw_cubo_isdancom`.
- **Restricciones fijas en BW**: 0MATERIAL__YCOPAPH1 = NO 00015 (CIF), NO 00014 (DOMESTOS), NO 00016 (O´CEDAR); ZS_GRP_SF = Grupo de Vendedores; ZS_OFF_SF = Oficina de ventas; Z_0CALDAY = Día natural actual (exit SAP) .. Día natural actual (exit SAP).

Diferencias y motivo: Lee el cubo ZISDCOMD (foto diaria de ISDCOMERC) con la fecha de creación = hoy (exit de SAP): la cifra cambia cada día y no hay una foto fija con la que comparar. Sus medidas (unidades e importes de pedido, entrega, factura y anulación) son las de este metric view, que ya se comprueban con las otras dos queries.

## mv_produccion

### ZQRY_ZBWRESPBI: Query órdenes de producción PBI

- **BW**: InfoProvider `ZBWRESPBI`.
- **Databricks**: metric view `mv_produccion` sobre `vw_cubo_zbwrespbi`.
- **Restricciones fijas en BW**: 0CALMONTH2 = Mes Intervalo; 0CALYEAR = Año; 0PRODORDER = Orden; 0PRODORDER__0PRODSCHED = DP.

Fila o columna de BW → definición en BW → medida en Databricks:
- Cantidad necesaria: `0REQ_QTY` → `cantidad_necesaria`
- Cantidad de toma: `ZCTOMA` → `cantidad_tomada`
- Ctd. en UME: `0OI_ERFMG` → `cantidad_entrada`
- Cantidad de entrega: `0PDLV_QTY` → `cantidad_entregada`
- Cantidad Base: `ZCANBASE` → `cantidad_base`

Diferencias y motivo: Totales de BW (2025, DP): necesaria 40.563.622,392; toma 32.585.445,545; UME 24.483.935,544; entrega 23.829.650,445; base 21.397.965,049. Las cifras de la celda son esas menos las dos órdenes excluidas, en las que BW tiene posiciones de reserva repetidas (la imagen anterior de la posición tras un cambio en SAP, que el delta no anuló): en la 1049167 el componente 100111 dos veces (726,32) y en la 1049323 los componentes 100195, 100251 y 100419 dos veces. Databricks tiene lo que hay hoy en SAP (RESB). Con todas las órdenes, toma, entrega y base cuadran igual; necesaria y UME salen 171.787,21 y 1.598,57 por debajo de BW.

## mv_precios_componente

### ZQRY_COSTES_MATERIAL_2: Precios material por conceptos (todos los materiales)

- **BW**: InfoProvider `ZMCANPR`.
- **Databricks**: metric view `mv_precios_componente` sobre `vw_cubo_zmcanpr`.
- **Restricciones fijas en BW**: 0FISCPER = Período/Ejercicio (entrada intervalo, obligatoria); 0MATERIAL = Material (opciones de selección, opcional).

Fila o columna de BW → definición en BW → medida en Databricks:
- Precio estándar: (fórmula en la descripción de la medida) → `precio_estandar`
- Pip: (fórmula en la descripción de la medida) → `pip`
- Real (suma de los componentes): (fórmula en la descripción de la medida) → `precio_real`

Diferencias y motivo: Se compara la suma de todas las celdas material × componente (16.611 en BW, 791 materiales). **El 503031 no se compara:** en SAP no tiene periodos del ledger de materiales de agosto a diciembre de 2025 (CKMLPP / CKMLPRKEPH) y BW enseña en septiembre el precio de julio (729,57 estándar, 785,08 Pip); aquí sale vacío. Es el único material con esa diferencia; pendiente de decidir si se replica ese arrastre del último precio.

### ZQRY_COSTES_MATERIAL_2: Precios material por conceptos (4 materiales, suma de sus componentes)

- **BW**: InfoProvider `ZMCANPR`.
- **Databricks**: metric view `mv_precios_componente` sobre `vw_cubo_zmcanpr`.
- **Restricciones fijas en BW**: 0FISCPER = Período/Ejercicio (entrada intervalo, obligatoria); 0MATERIAL = Material (opciones de selección, opcional).

Fila o columna de BW → definición en BW → medida en Databricks:
- Precio estándar: (fórmula en la descripción de la medida) → `precio_estandar`
- Pip: (fórmula en la descripción de la medida) → `pip`
- Real (suma de los componentes): (fórmula en la descripción de la medida) → `precio_real`

## mv_entregas

### TRANS05: KPI Movimientos (distribución)

- **BW**: InfoProvider `ODS_TRAN`.
- **Databricks**: metric view `mv_entregas` sobre `sap_proxy_fct_entregas_sd`.
- **Restricciones fijas en BW**: 0CALMONTH = Año natural/Mes; 0CALYEAR = Año natural; 0DELIV_NUMB__0SHTYP = NO # (Sin asignar), NO Y001, NO Y003; 0DEL_TYPE = NO ZLR, NO LB; 0DTSHP_EACT = Fecha fin de transporte; 0GOODSMV_ST = C; 0ROUTE = NO OI0000, NO OI0000; 0SHIP_POINT = NO ES13; 0SHIP_TO = NO AL_WM01 (Almacén WM), NO AL_ES10 (Fábrica Canovellas), NO AL_ES19 (CARRERAS A&D MADRID (SESEÑA IV)), NO AL_ES00 (ALMACÉN PLANTA), NO AL_ES13 (AUMARTRANS LLINARS), NO 1726 (KH Lloreda España S.A.), NO 1727 (KHLLOREDA PORTUGAL, UNIPESSOAL LDA.), NO AL_ES15 (AUMARTRANS GRANOLLERS), NO 3143 (ENTEX EXTERN).

Fila o columna de BW → definición en BW → medida en Databricks:
- Kgs Directos: (fórmula en la descripción de la medida) → `kilos_directos`
- Kgs Oper.Log.: (fórmula en la descripción de la medida) → `kilos_operador_logistico`
- Total Kgs distribución: `0DEL_GR_WT` → `kilos`
- Total unidades: `0ACT_DL_QTY` → `unidades`

Diferencias y motivo: Kilos y unidades cuadran exactos en julio, agosto y noviembre. En los otros meses hay diferencias pequeñas (menos del 0,1 %; el año: kilos −2.859, unidades −2.397) sin analizar todavía. **No se comprueban unidades p/picking, p/completo ni palets:** se calculan con la función de KH Z_PICKING_SI_NO y los datos de paletización de hoy, y BW guarda lo que salía el día de la carga; la suma picking + completo cuadra en julio (2.236.097), el reparto no.

## mv_evolucion_stock

### DS_EVSTOCK_001: Evolución Stocks PBI, por semana

- **BW**: InfoProvider `ZPRODPLANIF`.
- **Databricks**: metric view `mv_evolucion_stock` sobre `vw_cubo_zprodplanif`.
- **Restricciones fijas en BW**: 0CALWEEK = Semana Actual .. Semana Actual; 0MATERIAL = Material (opciones de selección, opcional); 0MATERIAL__0MATL_GROUP = Grupo de artículos; 0MATERIAL__0MATL_TYPE = FERT, HAWA; 0MATERIAL__YCOPAPH1 = Marca, NO 00004 (Ex-KH-Vitro), NO 0000400001 (Ex-KH-Vitro), NO 0001100001 (KH-Insecticida), NO 00011 (KH-Insecticida), NO 00005 (KH-Detergente), NO 00007 (KH Hornos), NO 0000700001 (KH Hornos), NO 00009 (Historicos), NO 00010 (Resto), NO 0001000001 (Resto), NO 000100000100000001 (Resto), NO 0000800001 (Packs), NO 00008 (Packs), NO 00012 (Nuevos productos); 0MATERIAL__YCOPAPH2 = Submarca; 0MATERIAL__ZINDPEL = Material Peligroso.

Fila o columna de BW → definición en BW → medida en Databricks:
- Limite: (fórmula en la descripción de la medida) → `limite`
- Previsiones: (fórmula en la descripción de la medida) → `previsiones`
- Previsiones (PAL): (fórmula en la descripción de la medida) → `previsiones_pal`
- Ventas: (fórmula en la descripción de la medida) → `ventas`
- Ventas (PAL): (fórmula en la descripción de la medida) → `ventas_pal`
- Fabricación: (fórmula en la descripción de la medida) → `fabricacion`
- Fabricación (PAL): (fórmula en la descripción de la medida) → `fabricacion_pal`
- Stock: (fórmula en la descripción de la medida) → `stock`
- Stock (PAL): (fórmula en la descripción de la medida) → `stock_wm01_pal`
- Stock Seg: (fórmula en la descripción de la medida) → `stock_seguridad`
- Stock Inicial: (fórmula en la descripción de la medida) → `stock_inicial`
- Stock Inicial (PAL): (fórmula en la descripción de la medida) → `stock_inicial_pal`
- Stock Disp: `Z_SCRQTY` → `stock_disp`
- Movimientos: (fórmula en la descripción de la medida) → `movimientos`
- Stock Disp (PAL): (fórmula en la descripción de la medida) → `stock_disp_pal`
- Stock Disp (PAL): (fórmula en la descripción de la medida) → `stock_disp_sem_act_pal`
- Stock Act: `0VALSTCKQTY` → `stock_act`
- Stock (PAL): (fórmula en la descripción de la medida) → `stock_pal`
- Stock Seg (PAL): (fórmula en la descripción de la medida) → `stock_seguridad_pal`

Diferencias y motivo: **Comparación informativa (no cuenta como fallo).** La foto de BW es del 12-nov-2026 a las 13:54 (ZMD04 cargada a las 13:35) y la nuestra es la de la carga nocturna; además, la MD04 cambia cada día. Por eso las cifras no pueden cuadrar exactas y la celda enseña la diferencia y su % en la columna `estado`, sin marcarla como error.

**La lógica sí está comprobada exacta:** el 12-nov se leyó por RFC la propia foto de ZMD04 de BW (/BIC/AZMD042, carga de las 13:35) y, aplicándole las fórmulas de este metric view, salieron EXACTAS las 27 semanas de previsiones, ventas, fabricación, stock de seguridad, stock inicial y stock disponible de la query.

**Diferencias que no son de hora:**
- **Descuido de BW en el aDSO ZMD04:** su clave es solo material + centro + fecha + elemento de referencia (Z_MRPELM); si varias líneas de la MD04 coinciden, BW guarda la última y pierde el resto (p. ej. varias necesidades secundarias del mismo padre el mismo día). Aquí están todas, como en la MD04 de SAP. Afecta sobre todo a componentes, que esta query no enseña.
- **Stock Act:** BW da 0,63 M unidades más por un error de su cubo 0IC_C03 (los puntos de referencia de stock quedaron mal al rehacer el cubo en 2021: materiales antiguos con stock en BW y 0 en SAP, y stocks negativos). Aquí es el stock valorado de SAP; se comprueba exacto contra MBEW en la sección final. Las columnas que BW enseña con el signo cambiado (stock inicial, de seguridad y disponible) se comparan con el signo de SAP. «Stock» y «Stock (PAL)» salen 0, como en BW: son el stock de la semana anterior, que el filtro de semanas deja fuera.

### DS_EVSTOCK_001: Evolución Stocks PBI, resultado total

- **BW**: InfoProvider `ZPRODPLANIF`.
- **Databricks**: metric view `mv_evolucion_stock` sobre `vw_cubo_zprodplanif`.
- **Restricciones fijas en BW**: 0CALWEEK = Semana Actual .. Semana Actual; 0MATERIAL = Material (opciones de selección, opcional); 0MATERIAL__0MATL_GROUP = Grupo de artículos; 0MATERIAL__0MATL_TYPE = FERT, HAWA; 0MATERIAL__YCOPAPH1 = Marca, NO 00004 (Ex-KH-Vitro), NO 0000400001 (Ex-KH-Vitro), NO 0001100001 (KH-Insecticida), NO 00011 (KH-Insecticida), NO 00005 (KH-Detergente), NO 00007 (KH Hornos), NO 0000700001 (KH Hornos), NO 00009 (Historicos), NO 00010 (Resto), NO 0001000001 (Resto), NO 000100000100000001 (Resto), NO 0000800001 (Packs), NO 00008 (Packs), NO 00012 (Nuevos productos); 0MATERIAL__YCOPAPH2 = Submarca; 0MATERIAL__ZINDPEL = Material Peligroso.

Fila o columna de BW → definición en BW → medida en Databricks:
- Previsiones: (fórmula en la descripción de la medida) → `previsiones`
- Previsiones (PAL): (fórmula en la descripción de la medida) → `previsiones_pal`
- Ventas: (fórmula en la descripción de la medida) → `ventas`
- Ventas (PAL): (fórmula en la descripción de la medida) → `ventas_pal`
- Fabricación: (fórmula en la descripción de la medida) → `fabricacion`
- Fabricación (PAL): (fórmula en la descripción de la medida) → `fabricacion_pal`
- Stock: (fórmula en la descripción de la medida) → `stock`
- Stock (PAL): (fórmula en la descripción de la medida) → `stock_wm01_pal`
- Stock Seg: (fórmula en la descripción de la medida) → `stock_seguridad`
- Stock Inicial: (fórmula en la descripción de la medida) → `stock_inicial`
- Stock Inicial (PAL): (fórmula en la descripción de la medida) → `stock_inicial_pal`
- Stock Disp: `Z_SCRQTY` → `stock_disp`
- Movimientos: (fórmula en la descripción de la medida) → `movimientos`
- Stock Disp (PAL): (fórmula en la descripción de la medida) → `stock_disp_pal`
- Stock Disp (PAL): (fórmula en la descripción de la medida) → `stock_disp_sem_act_pal`
- Stock Act: `0VALSTCKQTY` → `stock_act`
- Stock (PAL): (fórmula en la descripción de la medida) → `stock_pal`
- Stock Seg (PAL): (fórmula en la descripción de la medida) → `stock_seguridad_pal`
- Stock Material: (fórmula en la descripción de la medida) → `stock_material`
- Stock Total: (fórmula en la descripción de la medida) → `stock_total`
- Stock Material Total (PAL): (fórmula en la descripción de la medida) → `stock_material_total_pal`
- Stock Total (PAL): (fórmula en la descripción de la medida) → `stock_total_pal`

Diferencias y motivo: **Comparación informativa (no cuenta como fallo).** La foto de BW es del 12-nov-2026 a las 13:54 (ZMD04 cargada a las 13:35) y la nuestra es la de la carga nocturna; además, la MD04 cambia cada día. Por eso las cifras no pueden cuadrar exactas y la celda enseña la diferencia y su % en la columna `estado`, sin marcarla como error.

**La lógica sí está comprobada exacta:** el 12-nov se leyó por RFC la propia foto de ZMD04 de BW (/BIC/AZMD042, carga de las 13:35) y, aplicándole las fórmulas de este metric view, salieron EXACTAS las 27 semanas de previsiones, ventas, fabricación, stock de seguridad, stock inicial y stock disponible de la query.

**Diferencias que no son de hora:**
- **Descuido de BW en el aDSO ZMD04:** su clave es solo material + centro + fecha + elemento de referencia (Z_MRPELM); si varias líneas de la MD04 coinciden, BW guarda la última y pierde el resto (p. ej. varias necesidades secundarias del mismo padre el mismo día). Aquí están todas, como en la MD04 de SAP. Afecta sobre todo a componentes, que esta query no enseña.
- **Stock Act:** BW da 0,63 M unidades más por un error de su cubo 0IC_C03 (los puntos de referencia de stock quedaron mal al rehacer el cubo en 2021: materiales antiguos con stock en BW y 0 en SAP, y stocks negativos). Aquí es el stock valorado de SAP; se comprueba exacto contra MBEW en la sección final.
