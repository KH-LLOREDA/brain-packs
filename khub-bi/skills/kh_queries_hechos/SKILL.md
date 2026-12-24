---
name: kh_queries_hechos
description: >-
  Tablas fct_, vw_fct_copa, vw_fct_copa_bai y vistas vw_cubo_. Cargar para elegir la tabla o vista de un indicador.
metadata:
  category: data
  agent: null
  display-name: "Hechos y vistas KH"
---

# Hechos y vistas

> Generado a partir de la documentación del modelo (descripciones acordadas con KH, metric views y queries de BW validadas). 

## Qué tabla usar

- Cuenta de resultados, ventas y márgenes: `vw_fct_copa` (o su metric view). Tiene todo `fct_copa` más las columnas calculadas que repiten las queries de BW, hasta Margen comercial. `vw_fct_copa_bai` añade las líneas restringidas hasta el BAI (acceso restringido).
- Para replicar una query de BW concreta: su metric view (ver `05_queries_bw.md`) o su vista de cubo.
- Las vistas de cubo `vw_cubo_*` ya llevan los textos de los códigos principales.

## fct_cargos

Tabla `gold.sap_proxy_fct_cargos`. Cargos a clientes. Cargos comerciales a clientes (fijos, por porcentaje y sus asignaciones), una fila por línea de cargo o de asignación. Origen: tablas Z de SAP ZCATR001, ZCATR002, ZCATR004 y ZCADM002 (BW cubo ZCAR_C01).

Código → texto: `id_sociedad` → `dim_sociedad`; `id_organizacion_ventas` → `dim_org_ventas`; `id_canal_distribucion` → `dim_org_ventas`; `id_sector` → `dim_org_ventas`; `id_cliente_solicitante` → `dim_cliente`; `id_cliente_grupo` → `dim_cliente`; `id_cliente_cadena` → `dim_cliente`; `id_cliente_area_ventas` → `dim_cliente_area_ventas`; `id_cargo` → `dim_cargo`; `id_material` → `dim_material`.
Se relaciona con: `dim_cargo`, `dim_cliente`, `dim_cliente_area_ventas`, `dim_material`, `dim_org_ventas`, `dim_sociedad`.

Columnas:
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP ZCATR001.SOCIEDAD (BW 0COMP_CODE).
- `id_organizacion_ventas`: Organización de ventas Clave. Igual a la sociedad, como en BW. Texto en dim_org_ventas. Origen: regla de BW (0SALESORG = 0COMP_CODE).
- `id_canal_distribucion`: Canal de distribución Clave. Siempre 10, como en BW. Texto en dim_org_ventas. Origen: constante (BW 0DISTR_CHAN).
- `id_sector`: Sector Clave. Siempre 10, como en BW. Texto en dim_org_ventas. Origen: constante (BW 0DIVISION).
- `id_cliente_solicitante`: Cliente solicitante Clave. Cliente al que se hace el cargo. Texto y atributos en dim_cliente. Origen: SAP ZCATR001.CLIENTE (BW 0SOLD_TO).
- `id_cliente_grupo`: Cliente grupo Clave. Grupo del cliente (nivel 2 de la jerarquía de clientes). Texto en dim_cliente. Origen: SAP ZCATR001.GRUPO (BW 0CUST_HIE02).
- `id_cliente_cadena`: Cliente cadena Clave. Cadena del cliente (nivel 3 de la jerarquía de clientes). Texto en dim_cliente. Origen: SAP ZCATR001.CADENA (BW 0CUST_HIE03).
- `id_cliente_area_ventas`: Cliente del área de ventas Clave. El solicitante; si no hay, el grupo; si no, la cadena (rutina de BW). Cruza con dim_cliente_area_ventas junto con la organización de ventas, el canal y el sector. Origen: regla de BW (0CUST_SALES).
- `id_cargo`: Cargo Clave. Texto y tipo en dim_cargo. Origen: SAP ZCATR001.CARGO (BW ZCARGO).
- `id_material`: Material Clave. Texto y atributos en dim_material. Origen: SAP ZCATR001.MATNR (BW 0MATERIAL).
- `ref_ean`: Código EAN. EAN del material del cargo. Origen: SAP ZCATR001.EAN11 (BW 0EANUPC).
- `ref_jerarquia_producto`: Jerarquía de producto. Variedad del cargo; si no hay, la submarca; si no, la marca. Origen: SAP ZCATR001 (BW 0PROD_HIER).
- `id_factura`: Factura. Número de la factura de venta a la que se refiere el cargo. Origen: SAP ZCATR001.FACT_SD (BW 0BILL_NUM).
- `dte_factura`: Fecha de factura. Origen: SAP ZCATR001.FFACTURA (BW 0BILL_DATE).
- `num_anio`: Año. Año del cargo. Origen: SAP ZCATR001.ANO y ZCATR002.ANO (BW 0CALYEAR).
- `num_mes`: Mes. Periodo del cargo; en las asignaciones de cargos fijos, el mes de la fecha contable. Origen: SAP ZCATR001 y ZCATR002 (BW 0CALMONTH2).
- `id_documento_fi`: Documento contable. Documento FI de la asignación; solo en asignaciones de cargos fijos. Origen: SAP ZCATR002.DFI (BW 0DOC_NUM).
- `dte_contabilizacion`: Fecha de contabilización. Solo en asignaciones de cargos fijos. Origen: SAP ZCATR002.FCONTABLE (BW 0CRM_ORDDAT).
- `ref_moneda`: Moneda. Moneda de la sociedad (EUR por defecto). Origen: SAP T001.WAERS (BW 0CURRENCY).
- `typ_importe`: Tipo de importe. C cargo, A abono; solo en asignaciones de cargos fijos. Origen: SAP ZCATR002.TIPIMP (BW ZTIPIMP).
- `id_factura_cargo`: Factura del cargo. Factura con la que se cobra el cargo fijo; solo en asignaciones. Origen: SAP ZCATR002.FACT_CARGO (BW ZFACT_CAR).
- `ref_reclasificado`: Reclasificado. Indicador de cargo reclasificado. Origen: SAP ZCATR002.RECLAS (BW ZRECLAS).
- `ref_anulado`: Anulado. Indicador de cargo anulado. Origen: SAP ZCATR002.ANULADO (BW ZANULADO).
- `des_concepto`: Concepto. Texto libre del concepto del cargo. Origen: SAP ZCATR004.CONCEPTO (BW CONCEPTO).
- `ref_imputacion`: Imputación. Imputación fija del cargo (campo «Imp. fij.» de la tabla de cargos de SAP). Origen: SAP ZCATR004.ZIMPUTAF (BW ZIMPUTAF).
- `dte_accion`: Fecha de la acción. Fecha de la acción comercial, si es una fecha válida; en BW está vacía en 2026. Origen: SAP ZCATR004.FACCION (BW ZFACCION).
- `ref_tipo_registro`: Tipo de registro. Rama de la que sale la fila: cargo, cargo con asignación, cargo fijo o asignación de cargo fijo. No está en BW.
- `amt_importe_cargo`: Importe del cargo. En la moneda de ref_moneda; haber en negativo. Origen: SAP ZCATR001.VALOR (BW 0AMOUNT).
- `amt_importe_base`: Importe base. Base sobre la que se calcula el cargo; haber en negativo. Origen: SAP ZCATR001.VBASE (BW 0INVCD_AMNT).
- `amt_importe_asignado`: Importe asignado. Importe asignado del cargo fijo; abonos en negativo. Origen: SAP ZCATR002.IASIG (BW ZIMPASIG).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_compras

Tabla `gold.sap_proxy_fct_compras`. Compras. Posiciones de pedido de compra (filas PEDIDO) y su historial: entradas de mercancía, facturas, traslados… (filas HISTORIAL). Corrige los errores de BW. Origen: SAP EKKO, EKPO y EKBE (BW multicubo MP_CKPI: CPUR_C01, PUR_O01 y PUR_O02).

Código → texto: `id_sociedad` → `dim_sociedad`; `id_centro` → `dim_centro`; `id_material` → `dim_material`; `id_proveedor` → `dim_proveedor`.
Se relaciona con: `dim_centro`, `dim_material`, `dim_proveedor`, `dim_sociedad`, `dim_tiempo`.

Columnas:
- `cat_origen`: Origen de la fila. PEDIDO = posición de pedido (como CPUR_C01 de BW); HISTORIAL = línea del historial del pedido (como PUR_O01). No sumar las dos.
- `id_pedido_compra`: Pedido de compra. Número del pedido. Origen: SAP EKPO.EBELN (BW 0OI_EBELN).
- `id_posicion_pedido_compra`: Posición del pedido. Origen: SAP EKPO.EBELP (BW 0OI_EBELP).
- `ref_imputacion`: Número de imputación. Solo en el historial. Origen: SAP EKBE.ZEKKN.
- `ref_tipo_historial`: Tipo de operación. Solo en el historial: 1 entrada de mercancía, 2 factura, 3 cargo posterior, 6 y 8 salida y entrada de traslado, 7 consumo, 9 hoja de servicio. Origen: SAP EKBE.VGABE.
- `ref_categoria_historial`: Categoría del historial. Solo en el historial. Origen: SAP EKBE.BEWTP.
- `ref_ejercicio_documento`: Ejercicio del documento. Ejercicio del documento de material o de la factura; solo en el historial. Origen: SAP EKBE.GJAHR.
- `id_documento`: Documento. Documento de material o factura; solo en el historial. Origen: SAP EKBE.BELNR (BW 0MAT_DOC).
- `id_posicion_documento`: Posición del documento. Solo en el historial. Origen: SAP EKBE.BUZEI (BW 0DOC_ITEM).
- `ref_clase_movimiento`: Clase de movimiento. Solo en el historial. Origen: SAP EKBE.BWART.
- `dte_fecha_pedido`: Fecha del pedido. BW imputa las entradas al año y mes de esta fecha. Cruza con dim_tiempo. Origen: SAP EKKO.BEDAT (BW 0CALYEAR y 0CALMONTH de PUR_O01).
- `dte_contabilizacion`: Fecha de contabilización. Fecha de la entrada o de la factura; solo en el historial. Origen: SAP EKBE.BUDAT.
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP EKKO.BUKRS (BW 0COMP_CODE).
- `id_centro`: Centro Clave. Texto en dim_centro. Origen: SAP EKPO.WERKS (BW 0PLANT).
- `id_material`: Material Clave. Texto y atributos en dim_material. Origen: SAP EKPO.MATNR (BW 0MATERIAL).
- `ref_grupo_articulos`: Grupo de artículos Clave. Grupo de artículos de la posición del pedido. Origen: SAP EKPO.MATKL (BW 0MATL_GROUP).
- `id_proveedor`: Proveedor Clave. Texto y atributos en dim_proveedor. Origen: SAP EKKO.LIFNR (BW 0VENDOR).
- `ref_organizacion_compras`: Organización de compras. Origen: SAP EKKO.EKORG (BW 0PURCH_ORG).
- `ref_grupo_compras`: Grupo de compras. Origen: SAP EKKO.EKGRP (BW 0PUR_GROUP).
- `ref_categoria_documento`: Categoría del documento de compras. F = pedido. Origen: SAP EKKO.BSTYP.
- `ref_clase_pedido`: Clase de pedido. Origen: SAP EKKO.BSART.
- `flg_borrado`: Posición borrada. Indicador de posición de pedido borrada. Origen: SAP EKPO.LOEKZ.
- `flg_entrega_final`: Entrega final. Indicador de que la posición ya no espera más entregas. Origen: SAP EKPO.ELIKZ (BW 0COMPL_DEL).
- `ref_tipo_imputacion`: Tipo de imputación. Tipo de imputación de la posición (a centro de coste, orden…). Origen: SAP EKPO.KNTTP.
- `ref_tipo_posicion`: Tipo de posición. Origen: SAP EKPO.PSTYP.
- `qty_cantidad`: Cantidad. En la unidad de pedido: la cantidad pedida (PEDIDO) o la del historial con signo (HISTORIAL; las entradas son las de BW). Origen: SAP EKPO.MENGE y EKBE.MENGE (BW 0PO_QTY y 0PDLV_QTY).
- `ref_unidad`: Unidad de pedido. Unidad de qty_cantidad. Origen: SAP EKPO.MEINS.
- `qty_cantidad_base`: Cantidad en unidad base. qty_cantidad pasada a la unidad base del material. Origen: SAP EKPO.UMREZ y UMREN.
- `ref_unidad_base`: Unidad base. Unidad de qty_cantidad_base. Origen: SAP EKPO.LMEIN (BW 0BASE_UOM).
- `amt_importe`: Importe. Valor neto pedido (PEDIDO) o importe del historial con signo, en la moneda del documento (HISTORIAL). Origen: SAP EKPO.NETWR y EKBE.WRBTR.
- `ref_moneda`: Moneda. Moneda de amt_importe. Origen: SAP EKKO.WAERS y EKBE.WAERS.
- `amt_importe_ml`: Importe en moneda local. Importe del historial en la moneda de la sociedad, con signo; solo en el historial. Origen: SAP EKBE.DMBTR (BW 0INVCD_AMNT en facturas).
- `amt_precio_neto`: Precio neto. Precio neto de la posición del pedido, por qty_base_precio unidades. Origen: SAP EKPO.NETPR (BW 0NETPRICE).
- `qty_base_precio`: Cantidad base del precio. Origen: SAP EKPO.PEINH (BW 0PRICE_UNIT).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_confirmaciones_pp

Tabla `gold.sap_proxy_fct_confirmaciones_pp`. Confirmaciones de producción. Unidades producidas y tiempos (preparación, limpieza, máquina y mano de obra) por orden de fabricación. Filas ORDEN y ENTRADA: no sumarlas juntas. Tiempos en horas. En BW está parado desde el 22-08-2023; aquí, todos los años. Origen: tabla Z de SAP ZBWUNDPRO, programa ZBWCO_IMPUNPP (BW cubo ZCUNDPRO).

Código → texto: `id_sociedad` → `dim_sociedad`; `id_sociedad_co` → `dim_sociedad_co`; `id_material` → `dim_material`.
Se relaciona con: `dim_material`, `dim_sociedad`, `dim_sociedad_co`, `dim_tiempo`.

Columnas:
- `cat_origen`: Tipo de fila. ORDEN = una fila por orden y mes; ENTRADA = una fila por entrada de mercancía de la orden. No sumar las dos. Origen: BW 0FLAG (C y P).
- `dte_fecha`: Fecha. Fecha de contabilización de la entrada (ENTRADA) o de una entrada del mes (ORDEN). Cruza con dim_tiempo. Origen: SAP ZBWUNDPRO.BUDAT (BW 0CALDAY).
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP MSEG.BUKRS (BW 0COMP_CODE).
- `id_sociedad_co`: Sociedad CO Clave. Texto en dim_sociedad_co. Origen: SAP MSEG.KOKRS (BW 0CO_AREA).
- `id_orden_produccion`: Orden de fabricación Clave. Atributos en dim_orden_produccion. Origen: SAP ZBWUNDPRO (BW 0PRODORDER).
- `id_material`: Material Clave. Material de la entrada; texto en dim_material. Origen: SAP MSEG.MATNR (BW 0MATERIAL).
- `id_grupo_hoja_ruta`: Grupo de hojas de ruta. Grupo de la hoja de ruta de la orden. Origen: SAP AFKO.PLNNR (BW 0PLNNR).
- `ref_contador_grupo_hoja_ruta`: Contador de grupo de hoja de ruta. Solo en filas ENTRADA. Origen: SAP AFKO.PLNAL (BW ZPLNAL).
- `ref_tipo_hoja_ruta`: Tipo de hoja de ruta. N = hoja de ruta; solo en filas ENTRADA. Origen: SAP AFKO.PLNTY (BW 0PLAN_TYPE).
- `ref_contador_hoja_ruta`: Contador interno de hoja de ruta. Solo en filas ENTRADA. Origen: SAP AFKO.ZAEHL (BW ZSICOUNT).
- `dte_inicio_real`: Inicio real. Fecha de inicio real de la orden. Origen: SAP AFKO.GSTRI (BW 0ACTSTARTDT).
- `dte_fin_real`: Fin real. Fecha de fin real de la orden. Origen: SAP AFKO.GLTRI (BW ZCNOT_FFI).
- `ref_ejercicio_documento`: Ejercicio del documento. Ejercicio del documento de material; solo en filas ENTRADA. Origen: SAP MSEG.MJAHR.
- `id_documento_material`: Documento de material. Documento de la entrada de mercancía; solo en filas ENTRADA. Origen: SAP MSEG.MBLNR (BW 0MAT_DOC).
- `id_posicion_documento`: Posición del documento. Solo en filas ENTRADA. Origen: SAP MSEG.ZEILE (BW 0MAT_ITEM).
- `ref_clase_movimiento`: Clase de movimiento. 101 entrada, 102 anulación; solo en filas ENTRADA. Origen: SAP MSEG.BWART (BW 0MOVETYPE).
- `qty_cantidad_orden`: Cantidad de la orden. Cantidad total de la orden; se repite en cada fila ENTRADA. Origen: SAP AFKO.GAMNG (BW 0ITEMQTY).
- `qty_cantidad_entrada`: Cantidad entrada. Cantidad de la entrada de mercancía; las anulaciones (102) en negativo; solo en filas ENTRADA. Origen: SAP MSEG.MENGE (BW 0PCONF_QTY).
- `ref_unidad`: Unidad. Unidad de qty_cantidad_orden y qty_cantidad_entrada. Origen: SAP AFKO.GMEIN (BW 0BASE_UOM).
- `qty_horas_preparacion_teorica`: Horas de preparación teóricas. De la operación 0010, solo si hay preparación real; corregido respecto a BW (ver qty_horas_preparacion_teorica_bw). Origen: SAP AFVV (actividad HPRE × cantidad / base) (BW ZTPT2).
- `qty_horas_preparacion_teorica_bw`: Horas de preparación teóricas BW. Tal como las graba el programa del ERP y las tenía BW: solo cuando no hay preparación real, en la unidad de las notificaciones. Origen: SAP ZBWUNDPRO (BW ZTPT2).
- `qty_horas_preparacion_real`: Horas de preparación reales. De la operación 0010; las anulaciones restan. Origen: SAP AFRU (actividad HPRE) (BW ZTPR2).
- `qty_horas_limpieza_teorica`: Horas de limpieza teóricas. Solo si hay horas reales. Origen: SAP AFVV (actividad HLIM) (BW ZTLT).
- `qty_horas_limpieza_real`: Horas de limpieza reales. Origen: SAP AFRU (actividad HLIM) (BW ZTLR).
- `qty_horas_maquina_teorica`: Horas de máquina teóricas. Solo si hay horas reales. Origen: SAP AFVV (actividad HMAQ) (BW ZTMT2).
- `qty_horas_maquina_real`: Horas de máquina reales. Origen: SAP AFRU (actividad HMAQ) (BW ZTMR).
- `qty_horas_mano_obra_teorica`: Horas de mano de obra teóricas. Solo si hay horas reales. Origen: SAP AFVV (actividad HMOD) (BW ZTMOT2).
- `qty_horas_mano_obra_real`: Horas de mano de obra reales. Origen: SAP AFRU (actividad HMOD) (BW ZTMOR2).
- `ref_unidad_tiempo`: Unidad de tiempo. Siempre H: los tiempos que el ERP tiene en minutos se pasan a horas (BW los sumaba sin unidad).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_copa

Tabla `gold.sap_proxy_fct_copa`. Cuenta de resultados. Líneas de CO-PA real (CE1KH01) y plan (CE2KH01), filas de botellas de los packs y ventas estimadas a partir de los pedidos (fct_pedidos_sd), con todos los campos de valor y las medidas que calcula BW. Los ratios comunes sumables están en la vista vw_fct_copa. Origen: SAP CE1KH01, CE2KH01 y CE4KH01, DSO O_BOXMAT y fct_pedidos_sd (BW cubo ZBOKCOPA).

Código → texto: `ref_version` → `dim_version`; `ref_tipo_registro` → `dim_version`; `id_sociedad` → `dim_sociedad`; `id_organizacion_ventas` → `dim_org_ventas`; `id_canal_distribucion` → `dim_org_ventas`; `id_sector` → `dim_org_ventas`; `id_cliente` → `dim_cliente`; `id_cliente_area_ventas` → `dim_cliente_area_ventas`; `id_grupo_vendedores` → `dim_cliente_area_ventas`; `id_oficina_ventas` → `dim_cliente_area_ventas`; `id_material` → `dim_material`; `id_cargo` → `dim_cargo`; `id_cliente_destinatario` → `dim_cliente`.
Se relaciona con: `dim_cargo`, `dim_cliente`, `dim_cliente_area_ventas`, `dim_material`, `dim_org_ventas`, `dim_sociedad`, `dim_tiempo`, `dim_version`.

Columnas:
- `ref_origen`: Origen de la fila. CE1KH01 = real, CE2KH01 = plan, ISDCOMERC = ventas estimadas a partir de los pedidos. No está en BW como campo.
- `ref_tipo_fila`: Tipo de fila. COPA = línea de CO-PA; PACK_BOTELLAS = fila de botellas de un pack con botellas fijas, creada como en la rutina de BW; ESTIMADO = venta estimada.
- `ref_version`: Versión Clave. # real, 000 previsión, 001 objetivo… Texto en dim_version (ámbito COPA). Origen: SAP CE1KH01 y CE2KH01.VERSI (BW 0VERSION).
- `ref_tipo_registro`: Tipo de registro Clave. Tipo de registro de CO-PA (F facturas, B rappels de finanzas…); sin el tipo 1; # = ventas estimadas. Texto en dim_version. Origen: SAP CE1KH01.VRGAR (BW ZVRGAR).
- `num_anio`: Año. De la fecha de contabilización o del periodo. Origen: SAP CE1KH01.BUDAT y CE2KH01.PERIO (BW 0CALYEAR).
- `num_mes`: Mes. De la fecha de contabilización o del periodo. Origen: SAP CE1KH01.BUDAT y CE2KH01.PERIO (BW 0CALMONTH2).
- `ref_anio_mes`: Año mes. AAAAMM. Origen: BW 0CALMONTH.
- `ref_anio_semana`: Año semana. AAAASS (ISO). Origen: BW 0CALWEEK.
- `ref_semana`: Semana. Número de semana (2 dígitos) de la fecha de contabilización o del día 1 del periodo. Origen: BW YWEEK.
- `dte_dia_mes`: Fecha del mes. Día 1 del mes de la línea. Cruza con dim_tiempo. Origen: BW 0CALDAY.
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP CE1KH01.BUKRS (BW 0COMP_CODE).
- `id_organizacion_ventas`: Organización de ventas Clave. Texto en dim_org_ventas. Origen: SAP CE1KH01.VKORG (BW 0SALESORG).
- `id_canal_distribucion`: Canal de distribución Clave. Texto en dim_org_ventas. Origen: SAP CE1KH01.VTWEG (BW 0DISTR_CHAN).
- `id_sector`: Sector Clave. Texto en dim_org_ventas. Origen: SAP CE1KH01.SPART (BW 0DIVISION).
- `id_cliente`: Cliente Clave. Texto y atributos en dim_cliente. Origen: SAP CE1KH01.KNDNR (BW 0CUSTOMER).
- `id_cliente_area_ventas`: Cliente del área de ventas Clave. El cliente; si no hay, el nivel 3, 2 o 1 de su jerarquía (regla de BW). Cruza con dim_cliente_area_ventas. Origen: regla de BW (0CUST_SALES).
- `id_grupo_vendedores`: Grupo de vendedores Clave. Del maestro del cliente en el área de ventas; texto en dim_cliente_area_ventas. Origen: SAP KNVV.VKGRP (BW 0SALES_GRP).
- `id_oficina_ventas`: Oficina de ventas Clave. Del maestro del cliente en el área de ventas; texto en dim_cliente_area_ventas. Origen: SAP KNVV.VKBUR (BW 0SALES_OFF).
- `id_grupo_vendedores_sf`: Grupo de vendedores SF Clave. Igual que id_grupo_vendedores, sin el filtro de autorizaciones de BW. Origen: SAP KNVV.VKGRP (BW ZS_GRP_SF).
- `id_oficina_ventas_sf`: Oficina de ventas SF Clave. Igual que id_oficina_ventas, sin el filtro de autorizaciones de BW. Origen: SAP KNVV.VKBUR (BW ZS_OFF_SF).
- `id_material`: Material Clave. Texto y atributos en dim_material. Origen: SAP CE1KH01.ARTNR (BW 0MATERIAL).
- `ref_ean`: Código EAN. EAN del material. Origen: SAP MARA.EAN11 (BW 0EANUPC).
- `ref_grupo_articulos`: Grupo de artículos Clave. Origen: SAP CE1KH01.MATKL (BW 0MATL_GROUP).
- `ref_grupo_materiales_embalaje`: Grupo de materiales de embalaje. Del segmento de CO-PA. Origen: SAP CE4KH01.MAGRV (BW YCOMAGRV).
- `ref_marca`: Marca Clave. Nivel 1 de la jerarquía de producto de CO-PA. Texto en las vistas de cubo: `des_marca`. Origen: SAP CE1KH01.PAPH1 (BW YCOPAPH1). No existe `ref_jerarquia_1` ni `des_jerarquia_1`.
- `ref_submarca`: Submarca Clave. Nivel 2 de la jerarquía de producto de CO-PA. Texto en las vistas de cubo: `des_submarca`. Origen: SAP CE1KH01.PAPH2 (BW YCOPAPH2).
- `ref_variedad`: Variedad Clave. Nivel 3 de la jerarquía de producto de CO-PA. Texto en las vistas de cubo: `des_variedad`. Origen: SAP CE1KH01.PAPH3 (BW YCOPAPH3).
- `ref_segmento`: Segmento Clave. Origen: SAP CE1KH01.WW002 (BW ZSEGMEN).
- `id_cargo`: Cargo Clave. Texto y tipo en dim_cargo. Origen: SAP CE1KH01.WW003 (BW ZCARGO).
- `ref_tipo_cargo`: Tipo de cargo. Origen: SAP CE1KH01.WW001 (BW ZTPCARGO).
- `ref_moneda`: Moneda. Moneda de los importes. Origen: SAP CE1KH01.REC_WAERS (BW 0CURRENCY).
- `ref_unidad_volumen`: Unidad de volumen. Unidad del volumen de CO-PA. Origen: SAP CE1KH01 (BW 0VOLUMEUNIT).
- `qty_unidades_totales`: Unidades totales (facturadas + sin cargo). Unidades de todas las líneas, pasadas a ST: facturación (tipo de registro F) y sin cargo (tipo B). Ojo: la fila «Unidades totales» de las queries de cuenta de resultados de BW solo cuenta las facturadas; para esas, usar qty_unidades_facturadas de vw_fct_copa (solo MKT_CUENTA_RESULT_C_P_OPT y MKT_CUENTA_RES_DPCT_UN suman las dos). Origen: SAP CE1KH01 y CE2KH01.VVQ00 (BW YCOVVQ00).
- `qty_litros`: Volumen en litros. Litros por unidad del material × unidades (rutina de BW). Origen: dim_material y CE1KH01 (BW ZVOL_L).
- `ref_unidad`: Unidad. ST; en las filas de botellas, la unidad de las botellas del pack. Origen: BW 0UNIT.
- `flg_pack`: Pack. X = material 50* de packs o fila de botellas de un pack. Origen: DSO O_BOXMAT de BW (BW ZPACK).
- `qty_botellas`: Botellas de packs. En los materiales 50* sin botellas fijas, −unidades; en las filas de botellas, botellas × unidades. Origen: DSO O_BOXMAT de BW (BW R_BOT2).
- `amt_salarios`: Salarios. Importe de CO-PA «Salarios» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VV001 (BW ZCOVV001).
- `amt_amortiz`: Amortizaciones. Importe de CO-PA «Amortiz» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VV002 (BW ZCOVV002).
- `amt_resto_estr`: Resto Estr. Importe de CO-PA «Resto Estr» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VV003 (BW ZCOVV003).
- `amt_venta_tarifa`: Venta tarifa. Importe de CO-PA «Venta tarifa» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC00 (BW YCOVVC00).
- `amt_dto_cabecera_unitari`: Dto cabecera unitari. Importe de CO-PA «Dto cabecera unitari» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC01 (BW YCOVVC01).
- `amt_venta_bonificada`: Venta bonificada. Importe de CO-PA «Venta bonificada» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC02 (BW YCOVVC02).
- `amt_dto_linea_porcentual`: Dto línea porcentual. Importe de CO-PA «Dto línea porcentual» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC03 (BW YCOVVC03).
- `amt_dto_linea_unitario`: Dto línea unitario. Importe de CO-PA «Dto línea unitario» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC04 (BW YCOVVC04).
- `amt_dto_comercial`: Dto comercial. Importe de CO-PA «Dto comercial» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC05 (BW YCOVVC05).
- `amt_dto_informatico`: Dto informático. Importe de CO-PA «Dto informático» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC06 (BW YCOVVC06).
- `amt_dto_publicidad`: Dto publicidad. Importe de CO-PA «Dto publicidad» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC07 (BW YCOVVC07).
- `amt_dto_gama`: Dto gama. Importe de CO-PA «Dto gama» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC08 (BW YCOVVC08).
- `amt_dto_aniversario`: Dto aniversario. Importe de CO-PA «Dto aniversario» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC09 (BW YCOVVC09).
- `amt_dto_plataforma`: Dto plataforma. Importe de CO-PA «Dto plataforma» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC10 (BW YCOVVC10).
- `amt_dto_distribucion`: Dto distribución. Importe de CO-PA «Dto distribución» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC11 (BW YCOVVC11).
- `amt_dto_referenciacion`: Dto referenciación. Importe de CO-PA «Dto referenciación» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC12 (BW YCOVVC12).
- `amt_otros_trade`: Otros Trade. Importe de CO-PA «Otros Trade» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC13 (BW YCOVVC13).
- `amt_dto_carteleria`: Dto cartelería. Importe de CO-PA «Dto cartelería» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC14 (BW YCOVVC14).
- `amt_dto_merchandising`: Dto merchandising. Importe de CO-PA «Dto merchandising» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC15 (BW YCOVVC15).
- `amt_dto_gestion_central`: Dto gestión central. Importe de CO-PA «Dto gestión central» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC16 (BW YCOVVC16).
- `amt_penalizaciones_serv_cliente`: Penalizaciones Serv Cliente. Importe de CO-PA «Penalizaciones Serv Cliente» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC17 (BW YCOVVC17).
- `amt_roturas_no_devolucio`: Roturas no devolució. Importe de CO-PA «Roturas no devolució» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC18 (BW YCOVVC18).
- `amt_rappel_en_factura`: Rappel en factura. Importe de CO-PA «Rappel en factura» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC19 (BW YCOVVC19).
- `amt_rappel_y_roturas`: Rappel + roturas. Importe de CO-PA «Rappel + roturas» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC20 (BW YCOVVC20).
- `amt_ajuste_manual_ab_car`: Ajuste manual ab/car. Importe de CO-PA «Ajuste manual ab/car» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC21 (BW YCOVVC21).
- `amt_coste_de_la_venta`: Coste de la venta. Importe de CO-PA «Coste de la venta» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC22 (BW YCOVVC22).
- `amt_punto_verde`: Punto verde. Importe de CO-PA «Punto verde» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC23 (BW YCOVVC23).
- `amt_rappel_fuera_factura`: Rappel fuera factura. Importe de CO-PA «Rappel fuera factura» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC24 (BW YCOVVC24).
- `amt_etiqueta_ecologica`: Etiqueta ecológica. Importe de CO-PA «Etiqueta ecológica» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC25 (BW YCOVVC25).
- `amt_ddp_comercial`: DDP Comercial. Importe de CO-PA «DDP Comercial» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC26 (BW YCOVVC26).
- `amt_ddp_financiero`: DDP Financiero. Importe de CO-PA «DDP Financiero» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC27 (BW YCOVVC27).
- `amt_scrap_comercial`: Scrap Comercial. Importe de CO-PA «Scrap Comercial» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVC28 (BW ZCOVVC28).
- `amt_materias_primas_ce`: Materias Primas CE. Importe de CO-PA «Materias Primas CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE10 (BW YCOVVE10).
- `amt_otros_aprov_ce`: Otros aprov CE. Importe de CO-PA «Otros aprov CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE11 (BW YCOVVE11).
- `amt_material_promoc_ce`: Material promoc CE. Importe de CO-PA «Material promoc CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE12 (BW YCOVVE12).
- `amt_ce_recargo`: CE Recargo. Importe de CO-PA «CE Recargo» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE15 (BW YCOVVE15).
- `amt_mano_obra_directa`: Mano obra directa. Importe de CO-PA «Mano obra directa» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE20 (BW YCOVVE20).
- `amt_maquina_ce`: Máquina CE. Importe de CO-PA «Máquina CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE21 (BW YCOVVE21).
- `amt_limpieza_ce`: Limpieza CE. Importe de CO-PA «Limpieza CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE22 (BW YCOVVE22).
- `amt_preparacion_ce`: Preparación CE. Importe de CO-PA «Preparación CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE23 (BW YCOVVE23).
- `amt_suministros_ce`: Suministros CE. Importe de CO-PA «Suministros CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE30 (BW YCOVVE30).
- `amt_subcontratacion_ce`: Subcontratación CE. Importe de CO-PA «Subcontratación CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE40 (BW YCOVVE40).
- `amt_almacen_ce`: Almacén CE. Importe de CO-PA «Almacén CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE50 (BW YCOVVE50).
- `amt_logistica_interna_ce`: Logística Interna CE. Importe de CO-PA «Logística Interna CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE51 (BW YCOVVE51).
- `amt_compras_ce`: Compras CE. Importe de CO-PA «Compras CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE52 (BW YCOVVE52).
- `amt_mantenimiento_ce`: Mantenimiento CE. Importe de CO-PA «Mantenimiento CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE53 (BW YCOVVE53).
- `amt_calidad_prod_ce`: Calidad Prod CE. Importe de CO-PA «Calidad Prod CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE54 (BW YCOVVE54).
- `amt_ingenieria_prod_ce`: Ingenieria Prod CE. Importe de CO-PA «Ingenieria Prod CE» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVE55 (BW YCOVVE55).
- `amt_cargo_aniversario`: Cargo Aniversario. Importe de CO-PA «Cargo Aniversario» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK00 (BW YCOVVK00).
- `amt_cargo_aperturas`: Cargo Aperturas. Importe de CO-PA «Cargo Aperturas» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK01 (BW YCOVVK01).
- `amt_cargos_dpp_cadena`: Cargos DPP Cadena. Importe de CO-PA «Cargos DPP Cadena» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK02 (BW YCOVVK02).
- `amt_cargos_varios`: Cargos Varios. Importe de CO-PA «Cargos Varios» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK03 (BW YCOVVK03).
- `amt_cargo_carteleria_fo`: Cargo Cartelería/ fo. Importe de CO-PA «Cargo Cartelería/ fo» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK06 (BW YCOVVK06).
- `amt_cargo_publicidad`: Cargo Publicidad. Importe de CO-PA «Cargo Publicidad» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK07 (BW YCOVVK07).
- `amt_cargo_exposicion`: Cargo Exposición. Importe de CO-PA «Cargo Exposición» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK08 (BW YCOVVK08).
- `amt_cargo_gama`: Cargo Gama. Importe de CO-PA «Cargo Gama» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK09 (BW YCOVVK09).
- `amt_cargo_gest_central`: Cargo gest central. Importe de CO-PA «Cargo gest central» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK10 (BW YCOVVK10).
- `amt_cargo_gest_pagare`: Cargo gest pagaré. Importe de CO-PA «Cargo gest pagaré» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK11 (BW YCOVVK11).
- `amt_cargo_introduccion`: Cargo Introducción. Importe de CO-PA «Cargo Introducción» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK12 (BW YCOVVK12).
- `amt_cargo_merchandising`: Cargo Merchandising. Importe de CO-PA «Cargo Merchandising» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK13 (BW YCOVVK13).
- `amt_cargo_referenciacion`: Cargo Referenciación. Importe de CO-PA «Cargo Referenciación» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK14 (BW YCOVVK14).
- `amt_cargo_roturas_no_dev`: Cargo Roturas no dev. Importe de CO-PA «Cargo Roturas no dev» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK15 (BW YCOVVK15).
- `amt_cargo_trade_horizont`: Cargo Trade Horizont. Importe de CO-PA «Cargo Trade Horizont» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK16 (BW YCOVVK16).
- `amt_cargo_promo_cadena`: Cargo Promo cadena. Importe de CO-PA «Cargo Promo cadena» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK17 (BW YCOVVK17).
- `amt_cargo_distribucion`: Cargo Distribución. Importe de CO-PA «Cargo Distribución» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK18 (BW YCOVVK18).
- `amt_cargo_plataforma`: Cargo Plataforma. Importe de CO-PA «Cargo Plataforma» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVK19 (BW YCOVVK19).
- `amt_c_ejerc_anteriores`: C ejerc anteriores. Importe de CO-PA «C ejerc anteriores» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVKEA (BW YCOVVKEA).
- `amt_incidencias_aceptada`: Incidencias aceptada. Importe de CO-PA «Incidencias aceptada» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVKIA (BW YCOVVKIA).
- `amt_gastos_distribucion`: Gastos distribución. Importe de CO-PA «Gastos distribución» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVL00 (BW YCOVVL00).
- `amt_gto_tpte_a_entre_ol`: Gto Tpte a/entre OL. Importe de CO-PA «Gto Tpte a/entre OL» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVL01 (BW YCOVVL01).
- `amt_otros_gastos_trnspte`: Otros gastos trnspte. Importe de CO-PA «Otros gastos trnspte» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVL02 (BW YCOVVL02).
- `amt_publicidad_y_hon`: Publicidad y hon. Importe de CO-PA «Publicidad y hon» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP00 (BW YCOVVP00).
- `amt_promociones_varias`: Promociones varias. Importe de CO-PA «Promociones varias» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP01 (BW YCOVVP01).
- `amt_relaciones_publicas`: Relaciones públicas. Importe de CO-PA «Relaciones públicas» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP02 (BW YCOVVP02).
- `amt_vales`: Vales. Importe de CO-PA «Vales» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP03 (BW YCOVVP03).
- `amt_obsequios`: Obsequios. Importe de CO-PA «Obsequios» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP04 (BW YCOVVP04).
- `amt_patrocinios`: Patrocinios. Importe de CO-PA «Patrocinios» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP05 (BW YCOVVP05).
- `amt_estudios_de_mercado`: Estudios de mercado. Importe de CO-PA «Estudios de mercado» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP06 (BW YCOVVP06).
- `amt_packaging`: Packaging. Importe de CO-PA «Packaging» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP07 (BW YCOVVP07).
- `amt_merchandising_promot`: Merchandising/promot. Importe de CO-PA «Merchandising/promot» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP08 (BW YCOVVP08).
- `amt_promocion_pa`: Promoción PA. Importe de CO-PA «Promoción PA» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP30 (BW YCOVVP30).
- `amt_promocion_mat_varios`: Promoción mat varios. Importe de CO-PA «Promoción mat varios» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP31 (BW YCOVVP31).
- `amt_promocion_cliente`: Promocion Cliente. Importe de CO-PA «Promocion Cliente» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP32 (BW YCOVVP32).
- `amt_trd_prom_pa_producto`: TRD Prom PA Producto. Importe de CO-PA «TRD Prom PA Producto» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP60 (BW YCOVVP60).
- `amt_trd_prom_pa_sampling`: TRD Prom PA Sampling. Importe de CO-PA «TRD Prom PA Sampling» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP61 (BW YCOVVP61).
- `amt_trd_promo_pa_gadget`: TRD Promo PA Gadget. Importe de CO-PA «TRD Promo PA Gadget» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP62 (BW YCOVVP62).
- `amt_trd_prom_pa_exposic`: TRD Prom PA Exposic. Importe de CO-PA «TRD Prom PA Exposic» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP63 (BW YCOVVP63).
- `amt_mkt_prom_pa_producto`: MKT Prom PA Producto. Importe de CO-PA «MKT Prom PA Producto» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP70 (BW YCOVVP70).
- `amt_mkt_prom_pa_sampling`: MKT Prom PA Sampling. Importe de CO-PA «MKT Prom PA Sampling» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP71 (BW YCOVVP71).
- `amt_mkt_prom_pa_gadget`: MKT Prom PA Gadget. Importe de CO-PA «MKT Prom PA Gadget» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP72 (BW YCOVVP72).
- `amt_promocion_ventas`: Promoción Ventas. Importe de CO-PA «Promoción Ventas» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP73 (BW YCOVVP73).
- `amt_exp_prom_pa_producto`: EXP Prom PA Producto. Importe de CO-PA «EXP Prom PA Producto» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP80 (BW YCOVVP80).
- `amt_exp_prom_pa_sampling`: EXP Prom PA Sampling. Importe de CO-PA «EXP Prom PA Sampling» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVP81 (BW YCOVVP81).
- `amt_vvp82`: Liquidación desviaciones PP. Importe de CO-PA de la liquidación de desviaciones de producción de la línea, en la moneda de ref_moneda. En BW sale con el texto «No asignado». Origen: SAP CE1KH01 y CE2KH01.VVP82 (BW YCOVVP82).
- `amt_vvp83`: Campo obsoleto. Ya no existe en las tablas de CO-PA ni se calcula: siempre 0, como en BW (texto «No asignado»). Origen: BW YCOVVP83.
- `qty_volumen_total`: Volumen total. Volumen de CO-PA de la línea, en la unidad de ref_unidad_volumen. Origen: SAP CE1KH01 y CE2KH01.VVQ01 (BW YCOVVQ01 y ZCOVVQ01).
- `qty_unidades_bonificadas`: Unidades Bonificadas. Cantidad de CO-PA «Unidades Bonificadas» de la línea. Origen: SAP CE1KH01 y CE2KH01.VVQ02 (BW YCOVVQ02).
- `amt_materias_primas_cr`: Materias Primas CR. Importe de CO-PA «Materias Primas CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR10 (BW YCOVVR10).
- `amt_otros_aprov_cr`: Otros aprov CR. Importe de CO-PA «Otros aprov CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR11 (BW YCOVVR11).
- `amt_material_promoc_cr`: Material promoc CR. Importe de CO-PA «Material promoc CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR12 (BW YCOVVR12).
- `amt_cr_recargo`: CR Recargo. Importe de CO-PA «CR Recargo» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR15 (BW YCOVVR15).
- `amt_mano_obra_directa_cr`: Mano obra directa CR. Importe de CO-PA «Mano obra directa CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR20 (BW YCOVVR20).
- `amt_maquina_cr`: Máquina CR. Importe de CO-PA «Máquina CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR21 (BW YCOVVR21).
- `amt_limpieza_cr`: Limpieza CR. Importe de CO-PA «Limpieza CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR22 (BW YCOVVR22).
- `amt_vvr23`: Costes reales de preparación. Siempre 0, como en BW (texto «No disponible»): el campo está en CO-PA, pero la transformación de BW no tiene regla para él. Origen: SAP CE1KH01 y CE2KH01.VVR23 (BW YCOVVR23).
- `amt_suministros_cr`: Suministros CR. Importe de CO-PA «Suministros CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR30 (BW YCOVVR30).
- `amt_subcontratacion_cr`: Subcontratación CR. Importe de CO-PA «Subcontratación CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR40 (BW YCOVVR40).
- `amt_almacen_cr`: Almacén CR. Importe de CO-PA «Almacén CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR50 (BW YCOVVR50).
- `amt_logistica_interna_cr`: Logística Interna CR. Importe de CO-PA «Logística Interna CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR51 (BW YCOVVR51).
- `amt_compras_cr`: Compras CR. Importe de CO-PA «Compras CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR52 (BW YCOVVR52).
- `amt_mantenimiento_cr`: Mantenimiento CR. Importe de CO-PA «Mantenimiento CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR53 (BW YCOVVR53).
- `amt_calidad_prod_cr`: Calidad Prod CR. Importe de CO-PA «Calidad Prod CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR54 (BW YCOVVR54).
- `amt_ingenieria_prod_cr`: Ingenieria Prod CR. Importe de CO-PA «Ingenieria Prod CR» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR55 (BW YCOVVR55).
- `amt_coste_real_total_pip`: Coste Real Total-PIP. Importe de CO-PA «Coste Real Total-PIP» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVR99 (BW YCOVVR99).
- `amt_gastos_estr_sig`: Gastos estr SIG. Importe de CO-PA «Gastos estr SIG» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVX00 (BW YCOVVX00).
- `amt_gastos_estr_i_y_d`: Gastos estr I+D. Importe de CO-PA «Gastos estr I+D» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVX01 (BW YCOVVX01).
- `amt_gastos_estr_ventas`: Gastos estr Ventas. Importe de CO-PA «Gastos estr Ventas» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVX02 (BW YCOVVX02).
- `amt_gastos_estr_export`: Gastos estr Export. Importe de CO-PA «Gastos estr Export» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVX03 (BW YCOVVX03).
- `amt_gtos_estr_marketing`: Gtos estr Marketing. Importe de CO-PA «Gtos estr Marketing» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVX04 (BW YCOVVX04).
- `amt_gtos_estr_trade_mkt`: Gtos estr Trade Mkt. Importe de CO-PA «Gtos estr Trade Mkt» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVX05 (BW YCOVVX05).
- `amt_gtos_est_admon_cial`: Gtos est Admón Cial. Importe de CO-PA «Gtos est Admón Cial» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVX06 (BW YCOVVX06).
- `amt_gto_est_log_externa`: Gto est Log Externa. Importe de CO-PA «Gto est Log Externa» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVX07 (BW YCOVVX07).
- `amt_gtos_estr_finanzas`: Gtos estr Finanzas. Importe de CO-PA «Gtos estr Finanzas» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVX08 (BW YCOVVX08).
- `amt_gtos_estr_dir_y_gener`: Gtos estr Dir+Gener. Importe de CO-PA «Gtos estr Dir+Gener» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVX09 (BW YCOVVX09).
- `amt_gastos_financieros`: Gastos Financieros. Importe de CO-PA «Gastos Financieros» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVY00 (BW YCOVVY00).
- `amt_gtos_ing_extraordina`: Gtos/Ing Extraordina. Importe de CO-PA «Gtos/Ing Extraordina» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVY01 (BW YCOVVY01).
- `amt_tributos`: Tributos. Importe de CO-PA «Tributos» de la línea, en la moneda de ref_moneda. Origen: SAP CE1KH01 y CE2KH01.VVY02 (BW YCOVVY02).
- `amt_venta_facturada`: Venta facturada. Venta tarifa menos los descuentos en factura. Origen: regla 16 de BW sobre los campos de valor de CO-PA (BW ZVENTFACT).
- `amt_descuentos`: Descuentos. Suma de los descuentos en factura (cabecera, línea, comercial, gama, plataforma…). Origen: regla 32 de BW (BW ZDESC).
- `amt_cargos`: Cargos. Suma de los cargos a clientes (aniversario, aperturas, cartelería, exposición, gama…). Origen: regla 34 de BW (BW ZCARG).
- `amt_coste_venta_cr`: Coste de venta CR. Coste real del producto vendido (componentes CR). Origen: regla 37 de BW (BW ZCOS_CR).
- `amt_coste_venta_ce`: Coste de venta CE. Coste estándar del producto vendido (componentes CE). Origen: regla 38 y rutina de fin de BW (BW ZCOS_CE).
- `amt_transporte`: Transporte. Gastos de distribución + transporte a entregas + otros gastos de transporte. Origen: regla 39 de BW (BW ZGAS_TRNS).
- `amt_ti_acciones_comerciales`: TI acciones comerciales. Total de inversión en acciones comerciales: marketing, promoción de ventas y trade. Origen: regla 40 de BW (BW ZTI_ACCOM).
- `amt_marketing`: Marketing. Suma de los gastos de marketing (publicidad, promociones, patrocinios, estudios de mercado…). Origen: regla 41 de BW (BW ZMARKET).
- `amt_promocion_ventas_total`: Promo ventas. Suma de los gastos de promoción de ventas. Origen: regla 42 de BW (BW ZPVENTAS).
- `amt_promo_trade`: Promo trade. Suma de las promociones de trade (TRD promo PA producto, sampling, gadget, exposición…). Origen: regla 43 de BW (BW ZPTRADE).
- `amt_total_estructura`: Total estructura. Suma de los gastos de estructura. Origen: regla 44 de BW (BW ZT_ESTR).
- `amt_acciones_comerciales_promo_trade`: Acciones comerciales promo trade. Origen: regla 46 de BW (BW ZACCCOM_T).
- `amt_estadisticas_promo_cliente`: Estadísticas promo cliente. TRD promo PA producto + sampling + gadget + exposición. Origen: regla 50 de BW (BW ZESTPROMC).
- `amt_venta_neta`: Venta neta. Venta facturada menos rappels, cargos y promoción de ventas, según la regla de BW; 0 si la línea no tiene venta facturada. Origen: regla 52 de BW (BW ZVENTAN).
- `amt_tasas_canones`: Tasas y cánones. Punto verde + etiqueta ecológica (en KH, en la práctica, el punto verde). Origen: regla 53 de BW (BW ZTASCAN).
- `amt_vfcopa`: Venta facturada CO-PA. En BW está marcada como «No utilizar». Origen: regla 143 de BW (BW ZVFCOPA).
- `id_pedido`: Pedido. Pedido de venta; solo filas de ventas estimadas. Origen: fct_pedidos_sd (BW 0DOC_NUMBER).
- `ref_clase_pedido`: Clase de pedido. Solo filas de ventas estimadas. Origen: fct_pedidos_sd (BW 0DOC_TYPE).
- `ref_motivo_rechazo`: Motivo de rechazo. Solo filas de ventas estimadas. Origen: fct_pedidos_sd (BW 0REASON_REJ).
- `id_cliente_destinatario`: Cliente destinatario Clave. Solo filas de ventas estimadas; texto en dim_cliente. Origen: fct_pedidos_sd (BW 0SHIP_TO).
- `ref_anio_mes_creacion`: Año mes de creación del pedido. AAAAMM; solo filas de ventas estimadas. Origen: fct_pedidos_sd.dte_creacion (BW Z_0CALMON).
- `ref_pedido_cliente`: Pedido del cliente. Referencia del cliente; solo filas de rechazo. Origen: fct_pedidos_sd (BW ZBSTNK).
- `ref_anio_semana_creacion`: Año semana de creación del pedido. AAAASS (ISO); solo filas de ventas estimadas. Origen: fct_pedidos_sd.dte_creacion (BW Z_0CALWK).
- `qty_pedido_sd`: Unidades pedidas. Solo filas de ventas estimadas. Origen: fct_pedidos_sd.qty_pedido (BW YSDUDPED).
- `amt_pedido_sd`: Importe pedido. Solo filas de ventas estimadas. Origen: fct_pedidos_sd.amt_pedido (BW YSDIMPPED).
- `qty_facturado_sd`: Unidades facturadas. Solo filas de ventas estimadas. Origen: fct_pedidos_sd.qty_facturado (BW YSDUDFAC).
- `amt_facturado_sd`: Importe facturado. Solo filas de ventas estimadas. Origen: fct_pedidos_sd.amt_facturado (BW YSDIMPFAC).
- `qty_rechazado_sd`: Unidades rechazadas. Solo filas de ventas estimadas. Origen: fct_pedidos_sd.qty_rechazado (BW YSDUDREP).
- `amt_rechazado_sd`: Importe rechazado. Solo filas de ventas estimadas. Origen: fct_pedidos_sd.amt_rechazado (BW YSDIMPREP).
- `qty_unidades_estimadas`: Unidades estimadas. Unidades de pedido; en las filas de botellas, botellas × unidades. Solo se utiliza para meses abiertos, si el mes está cerrado se utiliza qty_unidades_totales. Solo se suman los materiales cuyo código, sin los ceros de la izquierda, empieza por 5 (`TRIM(LEADING '0' FROM id_material) LIKE '5%'`). Los que empiezan por 3 (como el expositor 305656), por 9 o por cualquier otro dígito quedan fuera: no suman ni unidades ni venta neta. Origen: fct_pedidos_sd (BW YSDUDEST y ZVVQ00).
- `amt_venta_estimada`: Venta estimada. Importe de pedido. Origen: fct_pedidos_sd (BW YSDIMPEST).
- `amt_venta_neta_estimada`: Venta neta estimada. Importe de pedido × (100 − % del cliente) / 100, desde 2018; el % sale de la tabla de porcentajes por cliente de BW. Solo se utiliza para meses abiertos, si el mes está cerrado se utiliza amt_venta_neta. Al sumar, solo materiales cuyo código sin ceros empieza por 5 (`TRIM(LEADING '0' FROM id_material) LIKE '5%'`). Si empieza por 3, por 9 o por cualquier otro dígito, queda fuera: no suma ni venta neta ni unidades. Origen: fct_pedidos_sd y fichero ZOPEST (BW ZVNETAEST).
- `amt_venta_neta_estimada_abierta`: Venta neta estimada abierta. Venta neta estimada solo de los meses no cerrados (desde el mes siguiente al último mes cerrado); antes, 0. Mismo filtro de material: solo códigos que empiezan por 5. Si no empieza por 5, no se suma ni la venta neta ni las unidades. Origen: tabla ZTABMA de SAP (BW ZVNETESTA).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_costes_co

Tabla `gold.sap_proxy_fct_costes_co`. Costes CO. Costes reales (partidas) y plan (totales) de centros de coste y órdenes, en la moneda de la sociedad CO. Origen: SAP COEP, COBK, COSP y COSS (BW cubos 0CCA_C11 y 0COOM_C02).

Código → texto: `id_sociedad_co` → `dim_sociedad_co`; `id_sociedad` → `dim_sociedad`; `ref_version` → `dim_version`; `ref_tipo_registro` → `dim_version`; `id_centro_coste` → `dim_centro_coste`; `id_orden` → `dim_orden`; `id_clase_coste` → `dim_clase_coste`; `id_centro_coste_interlocutor` → `dim_centro_coste`; `id_orden_interlocutor` → `dim_orden`; `id_proveedor` → `dim_proveedor`; `id_cliente` → `dim_cliente`; `id_cuenta` → `dim_cuenta`; `id_material` → `dim_material`; `id_centro` → `dim_centro`.
Se relaciona con: `dim_centro`, `dim_centro_coste`, `dim_clase_coste`, `dim_cliente`, `dim_cuenta`, `dim_material`, `dim_orden`, `dim_proveedor`, `dim_sociedad`, `dim_sociedad_co`, `dim_tiempo`, `dim_version`.

Columnas:
- `cat_origen`: Real o plan. REAL = partidas de COEP; PLAN = totales de COSP y COSS. Origen: BW 0CO_OM_CCA_9 y 0CO_OM_CCA_1.
- `ref_tabla_origen`: Tabla de origen. Tabla de SAP de la fila: COEP (real), COSP (costes primarios) o COSS (secundarios).
- `id_sociedad_co`: Sociedad CO Clave. Texto en dim_sociedad_co. Origen: SAP COEP.KOKRS (BW 0CO_AREA).
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP COEP.BUKRS (BW 0COMP_CODE).
- `id_documento_co`: Documento CO. Número del documento de controlling; solo real. Origen: SAP COEP.BELNR (BW 0CO_DOC_NO).
- `id_posicion_documento_co`: Posición del documento CO. Solo real. Origen: SAP COEP.BUZEI.
- `num_ejercicio`: Ejercicio. Variante K2 = año natural. Origen: SAP COEP.GJAHR (BW 0FISCYEAR).
- `num_periodo_fiscal`: Periodo. 1 a 16; del 13 al 16 son especiales (vacíos en KH). Origen: SAP COEP.PERIO (BW 0FISCPER3).
- `ref_periodo_fiscal`: Ejercicio y periodo. AAAAPPP. Origen: BW 0FISCPER.
- `dte_periodo`: Fecha del periodo. Primer día del mes del periodo (13 a 16 → diciembre). Cruza con dim_tiempo. Calculado en Databricks.
- `dte_contabilizacion`: Fecha de contabilización. Solo real. Origen: SAP COBK.BUDAT (BW 0PSTNG_DATE).
- `dte_documento`: Fecha del documento. Solo real. Origen: SAP COBK.BLDAT (BW 0DOC_DATE).
- `ref_version`: Versión Clave. 000 real y plan, 001 objetivo, 020 tesorería… Texto en dim_version. Origen: SAP COEP.VERSN (BW 0VERSION).
- `ref_tipo_registro`: Tipo de valor Clave. 04 real, 11 real estadístico, 01 plan, 10 plan estadístico, 21 y 22 compromisos de órdenes. Texto en dim_version (ámbito CO). Origen: SAP COEP.WRTTP.
- `ref_tipo_valor_bw`: Tipo de valor BW. 010 real, 020 plan, 040 compromisos de órdenes. Origen: BW 0VTYPE.
- `ref_detalle_tipo_valor`: Detalle del tipo de valor. 01 primarios, 02 traspasos, 03 repartos, 04 imputación de actividades, 05 y 06 liquidaciones (99 = clase de coste sin datos). Origen: BW 0VTDETAIL.
- `ref_estadistico`: Estadístico. 1 = estadístico (tipos de valor 10 y 11); las queries de BW solo usan 0. Origen: BW 0VTSTAT.
- `ref_tipo_ratio`: Tipo de ratio. 001001 clases de coste de ingresos y deducciones, 001000 el resto; las queries usan 001. Origen: BW 0METYPE.
- `ref_operacion_co`: Operación CO. COIN contabilización, KSPA reparto, RKL imputación de actividades, KOAL liquidación… Origen: SAP COEP.VRGNG.
- `ref_indicador_debe_haber`: Debe o haber. S debe, H haber, A liquidación, L entrega. Origen: SAP COEP.BEKNZ.
- `ref_indicador_emisor_receptor`: Emisor o receptor. H = emisor (liquidaciones, entregas y haber de repartos e imputaciones), S = el resto; las queries ZTRD_COSTES de BW filtran S. Origen: BW 0DB_CR_IND.
- `cat_objeto_co`: Tipo de objeto CO. KS centro de coste, KL centro de coste + clase de actividad, OR orden. Origen: SAP COEP.OBJNR.
- `ref_objeto_co`: Objeto CO. Número de objeto de controlling. Origen: SAP COEP.OBJNR.
- `ref_en_0cca_c11`: En el cubo de centros de coste. true = la fila está en 0CCA_C11 y en 0COOM_C02; false = solo en 0COOM_C02 (órdenes).
- `ref_solo_moneda_sociedad_bw`: Solo en moneda de la sociedad en BW. true = plan o compromiso de órdenes: en BW solo existe en el tipo de moneda 10, así que las queries de BW (tipo 20) no lo ven.
- `id_centro_coste`: Centro de coste Clave. Centro de coste del objeto; cruza con dim_centro_coste junto con id_sociedad_co. Origen: SAP COEP.OBJNR (BW 0COSTCENTER).
- `id_orden`: Orden Clave. La orden del objeto o, en filas de centros de coste, la orden interlocutora. Texto en dim_orden. Origen: SAP COEP.OBJNR (BW 0COORDER).
- `id_clase_actividad`: Clase de actividad. Solo en objetos KL. Origen: SAP COEP.OBJNR.
- `id_clase_coste`: Clase de coste Clave. Cruza con dim_clase_coste junto con id_sociedad_co. Origen: SAP COEP.KSTAR (BW 0COSTELMNT).
- `ref_tipo_objeto_interlocutor`: Tipo de objeto interlocutor. 0CCT centro de coste, 0ATY clase de actividad, 0COR orden, 0PSG segmento CO-PA, 0REO objeto CO-PA antiguo, 0WBS elemento PEP. Origen: BW 0PIOBJSV.
- `ref_objeto_interlocutor`: Objeto interlocutor. Objeto contrario de la operación; si SAP no lo trae, el de la línea contraria del documento, como BW. Origen: SAP COEP.PAROB (BW 0PIOVALUE).
- `id_centro_coste_interlocutor`: Centro de coste interlocutor Clave. Texto en dim_centro_coste. Origen: BW 0PART_CCTR.
- `id_clase_actividad_interlocutor`: Clase de actividad interlocutora. Origen: BW 0PART_ACTTY.
- `id_orden_interlocutor`: Orden interlocutora Clave. Texto en dim_orden. Origen: BW 0PART_COORD.
- `ref_origen_coste`: Origen del coste. Origen: SAP COEP.HRKFT.
- `ref_area_funcional`: Área funcional. Vacía en KH. Origen: SAP COEP.FKBER (BW 0FUNC_AREA).
- `id_proveedor`: Proveedor Clave. Acreedor de la contrapartida o, si la contrapartida es la cuenta 400900, el proveedor del pedido. Texto en dim_proveedor. Origen: SAP COEP.GKONT y EKKO.LIFNR (BW 0CREDITOR).
- `id_cliente`: Cliente Clave. Deudor de la contrapartida. Texto en dim_cliente. Origen: SAP COEP.GKONT (BW 0DEBITOR).
- `id_cuenta`: Cuenta de mayor Clave. Cuenta de la contrapartida; cruza con dim_cuenta junto con ref_plan_cuentas. Origen: SAP COEP.GKONT (BW 0GL_ACCOUNT).
- `ref_plan_cuentas`: Plan de cuentas Clave. Plan de cuentas de la sociedad CO. Origen: SAP TKA01.KTOPL (BW 0CHRT_ACCTS).
- `id_pedido_compra`: Pedido de compra. Origen: SAP COEP.EBELN (BW 0DOC_NUM).
- `id_material`: Material Clave. Solo real; texto en dim_material. Origen: SAP COEP.MATNR (BW 0MATERIAL).
- `id_centro`: Centro Clave. Solo real; texto en dim_centro. Origen: SAP COEP.WERKS (BW 0PLANT).
- `des_responsable`: Responsable. Responsable por centro de coste y clase de coste; solo filas de centros de coste. Origen: fichero manual ZRESCECO de BW (BW ZRESPON).
- `des_area`: Área. Área por centro de coste y clase de coste; solo centros de coste. Origen: fichero manual ZO_AREA de BW, sin cambios desde 2019 (BW Z_AREA).
- `des_concepto`: Concepto. En centros de coste, por centro y clase de coste; en órdenes, por clase de coste (BW casi nunca lo encuentra en órdenes por un fallo de su rutina). Origen: fichero manual ZO_AREA de BW (BW Z_CONCEP).
- `ref_marca`: Marca Clave. Marca de la orden según CO-PA (en BW sale casi siempre vacía por fallos de su rutina). Origen: SAP CE1KH01 y CE4KH01 (BW YCOPAPH1).
- `ref_submarca`: Submarca Clave. Submarca de la orden según CO-PA. Origen: SAP CE1KH01 y CE4KH01 (BW YCOPAPH2).
- `ref_variedad`: Variedad Clave. Variedad de la orden según CO-PA. Origen: SAP CE1KH01 y CE4KH01 (BW YCOPAPH3).
- `des_texto_posicion`: Texto de la posición. Origen: SAP COEP.SGTXT.
- `des_texto_documento`: Texto del documento. Origen: SAP COBK.BLTXT.
- `ref_usuario`: Usuario. Usuario de SAP que contabilizó. Origen: SAP COBK.USNAM.
- `ref_moneda`: Moneda. Moneda de la sociedad CO, la de amt_importe. Origen: SAP TKA01.WAERS.
- `amt_importe`: Importe. En la moneda de la sociedad CO; es el que usan las queries de BW. Origen: SAP COEP.WKGBTR y COSP/COSS.WKG001-016 (BW 0AMOUNT con 0CURTYPE 20).
- `ref_moneda_transaccion`: Moneda de transacción. Solo real. Origen: SAP COEP.TWAER.
- `amt_importe_moneda_transaccion`: Importe en moneda de transacción. Solo real. Origen: SAP COEP.WTGBTR (BW 0AMOUNT con 0CURTYPE 00).
- `ref_unidad`: Unidad. Unidad de qty_cantidad. Origen: SAP COEP.MEINB.
- `qty_cantidad`: Cantidad. Origen: SAP COEP.MBGBTR y COSP/COSS.MEG001-016 (BW 0QUANTITY).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_costes_producto

Tabla `gold.sap_proxy_fct_costes_producto`. Costes de producto. Coste estándar liberado (C09), coste real del ledger de materiales (C02), coste real por componente (C07) y precio periódico (ZMMPREC), por material y periodo. cat_origen indica el cubo: no sumar C02 y C07 juntos. Origen: SAP KEKO, CKMLHD, MLDOC y CKMLCR (BW cubos 0COPC_C09, 0COPC_C02, 0COPC_C07 y DSO ZMMPREC).

Código → texto: `id_sociedad` → `dim_sociedad`; `id_sociedad_co` → `dim_sociedad_co`; `id_centro` → `dim_centro`; `id_material` → `dim_material`; `ref_estructura_componentes` → `dim_componente_coste`; `id_componente_coste` → `dim_componente_coste`.
Se relaciona con: `dim_centro`, `dim_componente_coste`, `dim_material`, `dim_sociedad`, `dim_sociedad_co`, `dim_tiempo`.

Columnas:
- `cat_origen`: Cubo de origen. C09 cálculos de coste liberados, C02 ledger de materiales, C07 ledger por componente de coste, ZMMPREC precio periódico. No sumar C02 y C07 juntos.
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP T001K por ámbito de valoración (BW 0COMP_CODE).
- `id_sociedad_co`: Sociedad CO Clave. Sociedad CO del cálculo; texto en dim_sociedad_co. Origen: SAP KEKO.KOKRS.
- `id_centro`: Centro Clave. Texto en dim_centro. Origen: SAP KEKO.WERKS y CKMLHD.BWKEY (BW 0PLANT).
- `id_material`: Material Clave. Texto en dim_material; datos por centro en dim_material_centro. Origen: SAP KEKO.MATNR y CKMLHD.MATNR (BW 0MATERIAL).
- `num_ejercicio`: Ejercicio. Variante K2 = año natural. Origen: BW 0FISCYEAR.
- `num_periodo_fiscal`: Periodo. 1 a 12. Origen: BW 0FISCPER3.
- `ref_periodo_fiscal`: Ejercicio y periodo. AAAAPPP. Origen: BW 0FISCPER.
- `dte_periodo`: Fecha del periodo. Primer día del mes del periodo. Cruza con dim_tiempo. Calculado en Databricks.
- `id_calculo_coste`: Cálculo de coste. Número del cálculo de coste; solo C09. Origen: SAP KEKO.KALNR.
- `dte_inicio_calculo`: Inicio de validez del cálculo. Solo C09. Origen: SAP KEKO.KADKY.
- `dte_fin_calculo`: Fin de validez del cálculo. Solo C09. Origen: SAP KEKO.BIDAT.
- `dte_liberacion`: Fecha de liberación. Fecha en que se liberó el cálculo; solo C09. Origen: SAP KEKO.FREIDAT.
- `ref_periodo_liberacion`: Periodo de liberación. El cálculo rige desde ese periodo hasta el siguiente cálculo liberado; solo C09. Origen: SAP KEKO.BDATJ y POPER.
- `ref_variante_calculo`: Variante de cálculo de coste. Solo ZKH1. Origen: SAP KEKO.KLVAR (BW 0COSTVAR).
- `ref_version_calculo`: Versión del cálculo. Origen: SAP KEKO.TVERS (BW 0COSTVERS).
- `ref_estado_calculo`: Estado del cálculo. Solo FR = liberado. Origen: SAP KEKO.FEH_STA (BW 0COSTSTATUS).
- `ref_con_estructura_cantidades`: Con estructura de cantidades. X = cálculo con estructura de cantidades. Origen: BW 0WITHQTYSTR.
- `ref_estructura_componentes`: Estructura de componentes Clave. Esquema de componentes de coste; cruza con dim_componente_coste. Origen: BW 0CCOMPSTRUC.
- `id_componente_coste`: Componente de coste Clave. Cruza con dim_componente_coste junto con ref_estructura_componentes. Origen: BW 0COSTCOMP.
- `ref_nivel`: Nivel de coste. S = coste de este nivel, X = coste de los niveles inferiores. Origen: BW 0CLEVEL_IND.
- `qty_tamano_lote`: Tamaño de lote. Los importes del cálculo son para esta cantidad; solo C09. Origen: SAP KEKO.LOSGR (BW 0LOTSIZE_CM).
- `qty_cantidad_plan`: Cantidad de planificación. Solo C09. Origen: SAP KEKO.PLMNG (BW 0PRDPLN_QTY).
- `ref_unidad`: Unidad. Unidad del tamaño de lote. Origen: BW 0UNIT.
- `ref_moneda`: Moneda. Moneda de la sociedad (tipo de moneda 10), la de los importes. Origen: BW 0CURRENCY.
- `amt_fijo`: Importe fijo. Parte fija del coste del componente para el tamaño de lote; solo C09. Origen: BW 0AMOUNTFX.
- `amt_variable`: Importe variable. Parte variable del coste del componente para el tamaño de lote; solo C09. Origen: BW 0AMOUNTVR.
- `amt_total`: Importe total. amt_fijo + amt_variable; solo C09. Calculado en Databricks.
- `id_objeto_ml`: Objeto del ledger de materiales. Material + centro + tipo de valoración o stock especial; solo C02. Origen: SAP CKMLHD.KALNR.
- `ref_tipo_valoracion`: Tipo de valoración. Solo C02. Origen: SAP CKMLHD.BWTAR (BW 0VAL_TYPE).
- `ref_stock_especial`: Stock especial. Indicador de stock especial; solo C02. Origen: SAP CKMLHD.SOBKZ.
- `id_pedido`: Pedido de cliente. Pedido del stock especial; solo C02. Origen: SAP CKMLHD.VBELN (BW 0DOC_NUMBER).
- `id_posicion_pedido`: Posición del pedido. Solo C02. Origen: SAP CKMLHD.POSNR (BW 0S_ORD_ITEM).
- `ref_control_precio`: Determinación de precio. 2 por transacción, 3 por periodo; solo C02. Origen: SAP CKMLHD.MLAST (BW 0STLMT_CTRL).
- `ref_categoria_ml`: Categoría del ledger. AB stock inicial, ZU entradas, PC cambio de precio, VP revalorización, ND no distribuido, KB consumo acumulado…; solo C02. Origen: SAP MLDOC.CATEG (BW 0CATEG).
- `ref_tipo_proceso`: Tipo de proceso. BB compra, BF fabricación, VK venta, VF consumo en fabricación…; solo C02. Origen: SAP MLDOC.PTYP (BW 0PROCCATEG).
- `ref_tipo_moneda`: Tipo de moneda. 10 = moneda de la sociedad; solo C02. Origen: BW 0CURTYPE.
- `qty_cantidad`: Cantidad. En la unidad base; solo C02. Origen: SAP MLDOC.QUANT (BW 0QUANTITY).
- `amt_importe`: Importe. Valor del stock o del movimiento; solo C02. Origen: SAP MLDOC.STVAL (BW 0AMOUNT).
- `amt_diferencia_precio`: Diferencia de precio. Diferencia de precio de un nivel; solo C02. Origen: SAP MLDOC.PRD (BW 0PRICDIFF_S).
- `ref_tipo_componente`: Tipo de desglose. H = principal; solo C07. Origen: SAP KEART (BW 0CCOMPTYPE).
- `amt_valor_fijo`: Valor fijo. Parte fija del valor; solo C07. Origen: BW 0PERVAL_F.
- `amt_valor_variable`: Valor variable. Parte variable del valor; solo C07. Origen: BW 0PERVAL_V.
- `amt_dif_precio_fijo`: Diferencia de precio fija. Diferencia de precio de un nivel, parte fija; solo C07. Origen: BW 0PRCDIF_S_F.
- `amt_dif_precio_variable`: Diferencia de precio variable. Diferencia de precio de un nivel, parte variable; solo C07. Origen: BW 0PRCDIF_S_V.
- `amt_dif_cambio_fijo`: Diferencia de cambio fija. Diferencia de cambio de un nivel, parte fija; solo C07. Origen: BW 0EXRDIF_S_F.
- `amt_dif_cambio_variable`: Diferencia de cambio variable. Diferencia de cambio de un nivel, parte variable; solo C07. Origen: BW 0EXRDIF_S_V.
- `qty_cantidad_categoria`: Cantidad de la categoría. Cantidad de la categoría o proceso, repetida en cada componente como en BW (no sumar entre componentes); solo C07. Origen: BW 0QUANT_CCMP.
- `ref_tipo_precio`: Tipo de precio. P02 = precio periódico; solo ZMMPREC. Origen: BW 0PRICE_TYPE.
- `ref_fuente_precio`: Fuente del precio. CKMLCR = ledger de materiales (último periodo con dato); MBEW = material sin ledger (precio actual); solo ZMMPREC.
- `amt_precio`: Precio. Precio del material por qty_base_precio unidades; solo ZMMPREC. Origen: SAP CKMLCR y MBEW (BW 0PRICE_MAT).
- `qty_base_precio`: Cantidad base del precio. Solo ZMMPREC. Origen: SAP CKMLCR.PEINH y MBEW.PEINH (BW 0PRICE_BASE).
- `num_numerador`: Numerador de conversión. Para pasar a otra unidad; solo ZMMPREC. Origen: SAP MARM.UMREZ (BW 0NUMERATOR).
- `num_denominador`: Denominador de conversión. Para pasar a otra unidad; solo ZMMPREC. Origen: SAP MARM.UMREN (BW 0DENOMINTR).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_entregas_sd

Tabla `gold.sap_proxy_fct_entregas_sd`. Entregas de ventas. Una fila por posición de entrega, con cantidades, pesos, volumen y palets. No replica ningún cubo de BW. Origen: SAP LIKP y LIPS.

Código → texto: `id_organizacion_ventas` → `dim_org_ventas`; `id_canal_distribucion` → `dim_org_ventas`; `id_sector` → `dim_org_ventas`; `id_cliente` → `dim_cliente`; `id_cliente_area_ventas` → `dim_cliente_area_ventas`; `id_cliente_destinatario` → `dim_cliente`; `id_grupo_vendedores` → `dim_cliente_area_ventas`; `id_oficina_ventas` → `dim_cliente_area_ventas`; `id_puesto_expedicion` → `dim_punto_expedicion`; `id_ruta` → `dim_ruta`; `id_centro` → `dim_centro`; `id_material` → `dim_material`.
Se relaciona con: `dim_centro`, `dim_cliente`, `dim_cliente_area_ventas`, `dim_material`, `dim_org_ventas`, `dim_punto_expedicion`, `dim_ruta`.

Columnas:
- `id_entrega`: Entrega. Número de la entrega. Origen: SAP LIPS.VBELN (BW 0DELIV_NUMB).
- `id_posicion_entrega`: Posición de la entrega. Origen: SAP LIPS.POSNR (BW 0DELIV_ITEM).
- `id_posicion_superior`: Posición superior. Posición principal de una subposición de lote; vacía si no lo es. Origen: SAP LIPS.UECHA.
- `ref_clase_entrega`: Clase de entrega. Origen: SAP LIKP.LFART.
- `ref_categoria_documento`: Categoría del documento. J entrega, T devolución. Origen: SAP LIKP.VBTYP (BW 0DOC_CATEG).
- `dte_creacion`: Fecha de creación. Origen: SAP LIKP.ERDAT.
- `dte_entrega`: Fecha de entrega. Fecha prevista de entrega al cliente. Origen: SAP LIKP.LFDAT.
- `dte_salida_mercancia_plan`: Salida de mercancías planificada. Origen: SAP LIKP.WADAT.
- `dte_salida_mercancia`: Salida de mercancías real. Vacía si aún no ha salido. Origen: SAP LIKP.WADAT_IST.
- `num_anio`: Año. De la fecha de entrega. Origen: SAP LIKP.LFDAT (BW 0CALYEAR).
- `num_mes`: Mes. De la fecha de entrega. Origen: SAP LIKP.LFDAT (BW 0CALMONTH2).
- `ref_anio_mes`: Año mes. AAAAMM de la fecha de entrega. Origen: BW 0CALMONTH.
- `ref_anio_semana`: Año semana. AAAASS (ISO) de la fecha de entrega. Origen: BW 0CALWEEK.
- `id_organizacion_ventas`: Organización de ventas Clave. Texto en dim_org_ventas. Origen: SAP LIKP.VKORG (BW 0SALESORG).
- `id_canal_distribucion`: Canal de distribución Clave. Texto en dim_org_ventas. Origen: SAP LIPS.VTWEG (BW 0DISTR_CHAN).
- `id_sector`: Sector Clave. Texto en dim_org_ventas. Origen: SAP LIPS.SPART (BW 0DIVISION).
- `id_cliente`: Cliente Clave. Solicitante; vacío en traslados (ZNL, YNL) y subcontratación (LB). Texto en dim_cliente. Origen: SAP LIKP.KUNAG (BW 0SOLD_TO).
- `id_cliente_area_ventas`: Cliente del área de ventas Clave. Cruza con dim_cliente_area_ventas junto con la organización de ventas, el canal y el sector. Origen: SAP LIKP.KUNAG (BW 0CUST_SALES).
- `id_cliente_destinatario`: Cliente destinatario Clave. Destinatario de las mercancías; texto en dim_cliente. Origen: SAP LIKP.KUNNR (BW 0SHIP_TO).
- `id_grupo_vendedores`: Grupo de vendedores Clave. Texto en dim_cliente_area_ventas. Origen: SAP LIPS.VKGRP (BW 0SALES_GRP).
- `id_oficina_ventas`: Oficina de ventas Clave. Texto en dim_cliente_area_ventas. Origen: SAP LIPS.VKBUR o LIKP.VKBUR (BW 0SALES_OFF).
- `id_puesto_expedicion`: Punto de expedición Clave. Texto en dim_punto_expedicion. Origen: SAP LIKP.VSTEL (BW 0SHIP_POINT).
- `id_ruta`: Ruta Clave. Texto en dim_ruta. Origen: SAP LIKP.ROUTE (BW 0ROUTE).
- `ref_tipo_distribucion`: Tipo de distribución. DI directa u OL operador logístico, según el punto de expedición y la ruta; vacío si la ruta no lo tiene. KH lo mantenía a mano en BW (no existe en SAP). Origen: fichero bw_pcp_route.csv (BW CP_ROUTE__CTIP_DIS).
- `ref_incoterm`: Incoterms. Condiciones de entrega pactadas. Origen: SAP LIKP.INCO1.
- `ref_bloqueo_entrega`: Bloqueo de entrega. Origen: SAP LIKP.LIFSK.
- `id_centro`: Centro Clave. Texto en dim_centro. Origen: SAP LIPS.WERKS (BW 0PLANT).
- `id_almacen`: Almacén. Origen: SAP LIPS.LGORT.
- `id_material`: Material Clave. Texto y atributos en dim_material. Origen: SAP LIPS.MATNR (BW 0MATERIAL).
- `ref_grupo_articulos`: Grupo de artículos Clave. Origen: SAP LIPS.MATKL (BW 0MATL_GROUP).
- `ref_jerarquia_producto`: Jerarquía de producto. Origen: SAP LIPS.PRODH.
- `id_lote`: Lote. Origen: SAP LIPS.CHARG.
- `ref_tipo_posicion`: Tipo de posición. Origen: SAP LIPS.PSTYV (BW 0ITEM_CATEG).
- `id_pedido`: Pedido. Documento de referencia: pedido de venta; en traslados y subcontratación, pedido de compra. Origen: SAP LIPS.VGBEL.
- `id_posicion_pedido`: Posición del pedido. Origen: SAP LIPS.VGPOS.
- `ref_status_salida_mercancia`: Estado de la salida de mercancías. A sin salida, B parcial, C completa. Origen: SAP LIKP.WBSTK.
- `ref_status_facturacion`: Estado de la facturación. A sin facturar, B parcial, C completa. Origen: SAP LIKP.FKSTK.
- `ref_status_global`: Estado global de la entrega. Origen: SAP LIKP.GBSTK.
- `ref_clase_posicion`: Clase de posición. C = posición de embalaje (cantidad a 0, como BW). Origen: SAP LIPS.POSAR (BW 0ITM_TYPE).
- `ref_unidad`: Unidad de venta. Unidad de qty_entregada. Origen: SAP LIPS.VRKME.
- `ref_unidad_base`: Unidad base. Unidad de qty_entregada_unidad_base. Origen: SAP LIPS.MEINS.
- `ref_unidad_peso`: Unidad de peso. Unidad de los pesos de la posición. Origen: SAP LIPS.GEWEI.
- `ref_unidad_volumen`: Unidad de volumen. Unidad de qty_volumen. Origen: SAP LIPS.VOLEH.
- `ref_unidad_peso_cabecera`: Unidad de peso de la entrega. Unidad de qty_peso_total_cabecera. Origen: SAP LIKP.GEWEI.
- `qty_entregada`: Cantidad entregada. En la unidad de venta, con signo; 0 en embalajes. Origen: SAP LIPS.LFIMG (BW 0DLV_QTY).
- `qty_entregada_unidad_base`: Cantidad entregada en unidad base. Con signo; 0 en embalajes. Origen: SAP LIPS.LGMNG (BW 0ACT_DL_QTY).
- `qty_peso_bruto`: Peso bruto. Peso bruto de la posición, con signo. Origen: SAP LIPS.BRGEW.
- `qty_peso_neto`: Peso neto. Peso neto de la posición, con signo. Origen: SAP LIPS.NTGEW.
- `qty_volumen`: Volumen. Volumen de la posición, con signo. Origen: SAP LIPS.VOLUM.
- `qty_peso_total_cabecera`: Peso total de la entrega. Peso de toda la entrega, repetido en cada posición: no sumar por posición. Origen: SAP LIKP.BTGEW.
- `ref_unidad_paletizacion`: Unidad de paletización. Unidad de las cantidades en palet completo y por picking. Origen: SAP MLGN.LHME1.
- `qty_unidades_palet_completo`: Unidades en palets completos. Unidades que salen en palets completos, con signo. Origen: función Z_PICKING_SI_NO (BW ZZCANTENT).
- `qty_unidades_picking`: Unidades por picking. Unidades que se preparan por picking, con signo. Origen: función Z_PICKING_SI_NO (BW ZZCANTPCK).
- `num_palets_completos`: Palets completos. Número de palets completos de la posición, con signo. Origen: función Z_PICKING_SI_NO (BW RNUM_PALC).
- `num_palets_entrega`: Palets de la entrega. Número de palets de toda la entrega, solo en la primera posición: se puede sumar. Origen: SAP LIKP.ANZPK o función Z_NUMPALETS (BW RNUM_PAL).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_facturas_sd

Tabla `gold.sap_proxy_fct_facturas_sd`. Facturas de ventas. Una fila por posición de factura, con importes y subtotales con signo y los datos del transporte de la entrega. Origen: SAP VBRK, VBRP, VBPA y transportes VTTK, VTTP y VFKP (BW cubo ZFACT_SD).

Código → texto: `id_sociedad` → `dim_sociedad`; `id_organizacion_ventas` → `dim_org_ventas`; `id_canal_distribucion` → `dim_org_ventas`; `id_sector` → `dim_org_ventas`; `id_cliente` → `dim_cliente`; `id_cliente_area_ventas` → `dim_cliente_area_ventas`; `id_cliente_destinatario` → `dim_cliente`; `id_cliente_receptor_factura` → `dim_cliente`; `id_cliente_pagador` → `dim_cliente`; `id_grupo_vendedores` → `dim_cliente_area_ventas`; `id_oficina_ventas` → `dim_cliente_area_ventas`; `id_centro` → `dim_centro`; `id_puesto_expedicion` → `dim_punto_expedicion`; `id_material` → `dim_material`; `id_transportista` → `dim_proveedor`.
Se relaciona con: `dim_centro`, `dim_cliente`, `dim_cliente_area_ventas`, `dim_material`, `dim_org_ventas`, `dim_proveedor`, `dim_punto_expedicion`, `dim_sociedad`, `dim_tiempo`.

Columnas:
- `id_factura`: Factura. Número de la factura. Origen: SAP VBRP.VBELN (BW 0BILL_NUM).
- `id_posicion_factura`: Posición de la factura. Origen: SAP VBRP.POSNR (BW 0BILL_ITEM).
- `ref_clase_factura`: Clase de factura. Origen: SAP VBRK.FKART (BW 0BILL_TYPE).
- `ref_categoria_documento`: Categoría del documento. M factura, N anulación, O abono, P cargo. Origen: SAP VBRK.VBTYP (BW 0DOC_CATEG).
- `dte_factura`: Fecha de factura. Cruza con dim_tiempo. Origen: SAP VBRK.FKDAT (BW 0BILL_DATE y 0CALDAY).
- `num_anio`: Año. De la fecha de factura. Origen: BW 0CALYEAR.
- `num_mes`: Mes. De la fecha de factura. Origen: BW 0CALMONTH2.
- `ref_anio_mes`: Año mes. AAAAMM. Origen: BW 0CALMONTH.
- `ref_periodo_fiscal`: Ejercicio y periodo. AAAA0MM (variante K4, año natural). Origen: BW 0FISCPER.
- `ref_anio_semana`: Año semana. AAAASS (ISO). Origen: BW 0CALWEEK.
- `num_fecha`: Fecha en número. Fecha de factura como número AAAAMMDD. Origen: BW ZNUMFECHA.
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP VBRK.BUKRS (BW 0COMP_CODE).
- `id_organizacion_ventas`: Organización de ventas Clave. Texto en dim_org_ventas. Origen: SAP VBRK.VKORG (BW 0SALESORG).
- `id_canal_distribucion`: Canal de distribución Clave. Texto en dim_org_ventas. Origen: SAP VBRK.VTWEG (BW 0DISTR_CHAN).
- `id_sector`: Sector Clave. Texto en dim_org_ventas. Origen: SAP VBRP.SPART (BW 0DIVISION).
- `id_cliente`: Cliente Clave. Solicitante; texto en dim_cliente. Origen: SAP VBRK.KUNAG (BW 0SOLD_TO).
- `id_cliente_area_ventas`: Cliente del área de ventas Clave. Cruza con dim_cliente_area_ventas. Origen: SAP VBRK.KUNAG (BW 0CUST_SALES).
- `id_cliente_destinatario`: Cliente destinatario Clave. Destinatario de la posición; si no hay, el de la cabecera. Texto en dim_cliente. Origen: SAP VBPA función WE (BW 0SHIP_TO).
- `id_cliente_receptor_factura`: Cliente receptor de factura Clave. De la posición; si no hay, el de la cabecera. Texto en dim_cliente. Origen: SAP VBPA función RE (BW 0BILLTOPRTY).
- `id_cliente_pagador`: Cliente pagador Clave. Texto en dim_cliente. Origen: SAP VBRK.KUNRG (BW 0PAYER).
- `id_grupo_vendedores`: Grupo de vendedores Clave. Texto en dim_cliente_area_ventas. Origen: SAP VBRP.VKGRP (BW 0SALES_GRP).
- `id_oficina_ventas`: Oficina de ventas Clave. Texto en dim_cliente_area_ventas. Origen: SAP VBRP.VKBUR (BW 0SALES_OFF).
- `id_centro`: Centro Clave. Texto en dim_centro. Origen: SAP VBRP.WERKS (BW 0PLANT).
- `id_puesto_expedicion`: Punto de expedición Clave. Texto en dim_punto_expedicion. Origen: SAP VBRP.VSTEL (BW 0SHIP_POINT).
- `id_material`: Material Clave. Texto y atributos en dim_material. Origen: SAP VBRP.MATNR (BW 0MATERIAL).
- `ref_grupo_articulos`: Grupo de artículos Clave. Origen: SAP VBRP.MATKL (BW 0MATL_GROUP).
- `ref_tipo_posicion`: Tipo de posición. Origen: SAP VBRP.PSTYV (BW 0ITEM_CATEG).
- `id_pedido`: Pedido. Pedido de venta de la posición. Origen: SAP VBRP.AUBEL (BW 0DOC_NUMBER).
- `id_posicion_pedido`: Posición del pedido. Origen: SAP VBRP.AUPOS (BW 0DOC_ITEM).
- `id_entrega`: Entrega. Entrega de la posición. Origen: SAP VBRP.VGBEL (BW 0DELIV_NUMB).
- `id_posicion_entrega`: Posición de la entrega. Origen: SAP VBRP.VGPOS (BW 0DELIV_ITEM).
- `id_transporte`: Transporte. Transporte de la entrega (no llega al cubo de BW). Origen: SAP VTTP.TKNUM.
- `id_transportista`: Transportista Clave. Transportista del transporte de la entrega; texto en dim_proveedor. Origen: SAP VTTK.TDLNR (BW 0FORWAGENT).
- `ref_tipo_transporte`: Clase de transporte. Del transporte de la entrega. Origen: SAP VTTK.SHTYP (BW 0SHTYP).
- `id_doc_costes_transporte`: Documento de costes de transporte. Origen: SAP VFKP.FKNUM (BW YDOCNOGAS).
- `id_posicion_costes_transporte`: Posición de costes de transporte. Origen: SAP VFKP.FKPOS (BW YGTOTRITE).
- `ref_moneda`: Moneda. Moneda del documento. Origen: SAP VBRK.WAERK (BW 0CURRENCY y 0DOC_CURRCY).
- `ref_moneda_estadistica`: Moneda estadística. Origen: SAP VBRK.STWAE (BW 0STAT_CURR).
- `ref_unidad`: Unidad de venta. Unidad de qty_facturado. Origen: SAP VBRP.VRKME (BW 0UNIT).
- `qty_facturado`: Cantidad facturada. En la unidad de venta, con signo. Origen: SAP VBRP.FKIMG (BW YSDUDFAC).
- `amt_facturado`: Importe facturado. Valor neto menos el subtotal 4 (NETWR − KZWI4), con signo; es la venta facturada de los informes comerciales. Origen: SAP VBRP.NETWR y KZWI4 (BW YSDIMPFAC).
- `amt_valor_neto`: Valor neto. Valor neto de la posición, con signo. Origen: SAP VBRP.NETWR (BW 0NET_VAL_S).
- `amt_subtotal_1`: Subtotal 1. Subtotal 1 del esquema de precios, con signo. Origen: SAP VBRP.KZWI1 (BW 0SUBTOT_1S).
- `amt_subtotal_2`: Subtotal 2. Subtotal 2 del esquema de precios, con signo. Origen: SAP VBRP.KZWI2 (BW 0SUBTOT_2S).
- `amt_subtotal_3`: Subtotal 3. Subtotal 3 del esquema de precios, con signo. Origen: SAP VBRP.KZWI3 (BW 0SUBTOT_3S).
- `amt_subtotal_4`: Subtotal 4. Subtotal 4 del esquema de precios, con signo; se resta para calcular amt_facturado. Origen: SAP VBRP.KZWI4 (BW 0SUBTOT_4S).
- `amt_subtotal_5`: Subtotal 5. Subtotal 5 del esquema de precios, con signo. Origen: SAP VBRP.KZWI5 (BW 0SUBTOT_5S).
- `amt_subtotal_6`: Subtotal 6. Subtotal 6 del esquema de precios, con signo. Origen: SAP VBRP.KZWI6 (BW 0SUBTOT_6S).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_historico_ean

Tabla `gold.sap_proxy_fct_historico_ean`. Histórico de EAN. Cambios del código EAN de los materiales (EAN nuevo y anterior) y EAN actual de cada material con su fecha de alta. Origen: SAP CDPOS, CDHDR y MARA (BW DSO ZKH_EANH).

Código → texto: `id_material` → `dim_material`.
Se relaciona con: `dim_material`.

Columnas:
- `id_material`: Material Clave. Texto en dim_material. Origen: SAP CDPOS.OBJECTID y MARA.MATNR (BW 0MATERIAL).
- `id_documento_cambio`: Documento de cambio. Número del documento de modificación; vacío en las filas MAESTRO. Origen: SAP CDPOS.CHANGENR (BW ZCHNGNR).
- `ref_tipo_registro`: Tipo de registro. CAMBIO = un cambio del EAN en el maestro; MAESTRO = EAN actual del material.
- `dte_desde`: Fecha desde. CAMBIO: fecha del cambio; MAESTRO: fecha de alta del material. Origen: SAP CDHDR.UDATE y MARA.ERSDA (BW 0DATEFROM).
- `ref_hora_cambio`: Hora del cambio. HHMMSS; ordena varios cambios del mismo día. Vacía en MAESTRO. No está en BW. Origen: SAP CDHDR.UTIME.
- `ref_ean_nuevo`: EAN nuevo. CAMBIO: EAN después del cambio; MAESTRO: EAN actual. Origen: SAP CDPOS.VALUE_NEW y MARA.EAN11 (BW 0EANUPC).
- `ref_ean_anterior`: EAN anterior. EAN antes del cambio; BW quería guardarlo pero, por un descuido, guarda el nuevo. Origen: SAP CDPOS.VALUE_OLD.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_incremento_precios_producto

Tabla `gold.sap_proxy_fct_incremento_precios_producto`. Incremento de precios por producto. Porcentaje de incremento de precio por tipo de cuenta y producto, en texto (incluye competencia). No cruza con dimensiones. Origen: tabla Z de SAP ZTMAT_INCREMENT (BW cubo ZMATINCR).

Columnas:
- `id_contador`: Línea. Número de línea de la tabla; clave. Origen: SAP ZTMAT_INCREMENT.CONT (BW ZCONTADOR).
- `ref_tipo_cuenta`: Oficina de ventas Texto. TOP ACCOUNTS, MAYOR&DIY, SUPER REGIONAL o RESTO, en texto. Origen: SAP ZTMAT_INCREMENT.OFVTA (BW ZOFVTA).
- `ref_marca`: Marca Texto. Nivel 1 de la jerarquía de producto, en texto; incluye competencia. Origen: SAP ZTMAT_INCREMENT.PRDHA_1 (BW ZHIER1).
- `ref_familia`: Submarca Texto. Nivel 2 de la jerarquía de producto, en texto. Origen: SAP ZTMAT_INCREMENT.PRDHA_2 (BW ZHIER2).
- `ref_variedad`: Variedad Texto. Nivel 3 de la jerarquía de producto, en texto. Origen: SAP ZTMAT_INCREMENT.PRDHA_3 (BW ZHIER3).
- `ref_grupo_articulos`: Grupo de artículos Texto. En texto; no es el código de SAP. Origen: SAP ZTMAT_INCREMENT.MATKL (BW ZMATKL).
- `ref_segmento`: Segmento Texto. NACIONAL o DISTRIBUCIÓN. Origen: SAP ZTMAT_INCREMENT.SEGMENTO (BW ZSEGMENT).
- `pct_incremento`: Incremento unidades. Porcentaje de incremento, en puntos (-24,5 = -24,5 %). Origen: SAP ZTMAT_INCREMENT.INCREMENTO (BW ZINCREMT).
- `pct_incremento_2`: Incremento venta neta. Porcentaje de incremento, en puntos. Origen: SAP ZTMAT_INCREMENT.INCREMENTO2 (BW ZINCREMT2).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_inventario

Tabla `gold.sap_proxy_fct_inventario`. Inventario. Stock inicial, movimientos de material y revalorizaciones; el stock y su valor en una fecha son la suma de las filas hasta esa fecha. Corrige los errores de BW. Origen: SAP MSEG, MKPF, MLDOC y MBEWH (BW cubo 0IC_C03).

Código → texto: `id_centro` → `dim_centro`; `id_material` → `dim_material`; `id_organizacion_ventas` → `dim_org_ventas`; `id_canal_distribucion` → `dim_org_ventas`; `id_proveedor` → `dim_proveedor`; `id_orden` → `dim_orden`; `id_centro_coste` → `dim_centro_coste`; `id_centro_destino` → `dim_centro`; `id_material_destino` → `dim_material`.
Se relaciona con: `dim_centro`, `dim_centro_coste`, `dim_material`, `dim_orden`, `dim_org_ventas`, `dim_proveedor`, `dim_tiempo`.

Columnas:
- `cat_origen`: Origen de la fila. STOCK_INICIAL = stock al día anterior al inicio; MOVIMIENTO = posición de documento de material; REVALORIZACION = cambio de valor sin movimiento. Origen: BW 2LIS_03_BX, 2LIS_03_BF y 2LIS_03_UM.
- `ref_tipo_registro`: Tipo de registro. L registro principal; K segundo registro (salida del stock en tránsito o en traslado entre centros); M línea del ledger de materiales; A ajuste del mes para cuadrar con MBEWH; I stock inicial.
- `ref_clave`: Clave de la fila. Identificador único dentro de cat_origen (documento y posición, referencia del ledger…). Calculado en Databricks.
- `dte_fecha`: Fecha. Fecha de contabilización; último día del mes en los ajustes; día anterior al inicio en el stock inicial. Cruza con dim_tiempo. Origen: SAP MSEG.BUDAT_MKPF y MLDOC.BUDAT (BW 0CALDAY).
- `ref_ejercicio_documento`: Ejercicio del documento. Del documento de material o del documento del ledger. Origen: SAP MSEG.MJAHR y MLDOC.KJAHR.
- `id_documento_material`: Documento de material. Documento de material o del ledger de materiales; no está en el cubo de BW. Origen: SAP MSEG.MBLNR y MLDOC.BELNR.
- `id_posicion_documento`: Posición del documento. Origen: SAP MSEG.ZEILE y MLDOC.POSNR.
- `dte_registro`: Fecha de registro. Fecha en que se registró el documento en SAP. Origen: SAP MKPF.CPUDT.
- `ref_hora_registro`: Hora de registro. Hora en que se registró el documento en SAP. Origen: SAP MKPF.CPUTM.
- `ref_clase_movimiento`: Clase de movimiento. Origen: SAP MSEG.BWART y MLDOC.BWART (BW 0MOVETYPE).
- `ref_debe_haber`: Debe o haber. Origen: SAP MSEG.SHKZG.
- `ref_stock_especial`: Stock especial. O = material en proveedor. Origen: SAP MSEG.SOBKZ.
- `ref_indicador_movimiento`: Indicador de movimiento. B pedido, F orden, L entrega. Origen: SAP MSEG.KZBEW.
- `id_centro`: Centro Clave. Texto en dim_centro. Origen: SAP MSEG.WERKS (BW 0PLANT).
- `ref_almacen`: Almacén. Vacío en stock en tránsito, en traslado entre centros, en proveedor y en las filas de valor, como BW. Origen: SAP MSEG.LGORT (BW 0STOR_LOC).
- `ref_lote`: Lote. Origen: SAP MSEG.CHARG, MCHB y MSLB (BW 0BATCH).
- `id_material`: Material Clave. Cruza con dim_material, dim_material_centro y dim_material_area_ventas. Origen: SAP MSEG.MATNR (BW 0MATERIAL).
- `ref_grupo_articulos`: Grupo de artículos Clave. El vigente en la fecha de la fila (historial de cambios); si no hay, el actual. Origen: SAP ZBWHGRART y MARA.MATKL (BW 0MATL_GROUP).
- `id_organizacion_ventas`: Organización de ventas Clave. Siempre ES10, como BW. Texto en dim_org_ventas. Origen: constante (BW 0SALESORG).
- `id_canal_distribucion`: Canal de distribución Clave. Siempre 10, como BW. Texto en dim_org_ventas. Origen: constante (BW 0DISTR_CHAN).
- `ref_tipo_stock`: Tipo de stock. A libre, B calidad, D bloqueado, C devoluciones, E restringido, F en traslado, H en tránsito, Q, R y S en proveedor, T vacíos; vacío en las filas de solo valor. Origen: SAP T156M y T156C (BW 0STOCKTYPE).
- `ref_categoria_stock`: Categoría de stock. U = la línea mueve cantidad sin valor (sobre todo traslados entre almacenes); vacía en el resto. No es un stock aparte: para el stock, sumar las dos. Origen: BW 0STOCKCAT.
- `id_proveedor`: Proveedor Clave. Proveedor del stock en proveedor (tipos Q, R y S); texto en dim_proveedor. Origen: SAP MSEG.LIFNR y MSLB.LIFNR (BW 0GN_VENDOR).
- `flg_entrada`: Es entrada. true = entrada, false = salida, según el debe o haber y si es anulación, como SAP. Origen: SAP T156.XSTBW.
- `qty_entrada`: Cantidad de entrada. En unidad base; las anulaciones de entradas en negativo. Origen: SAP MSEG.MENGE (BW 0RECTOTSTCK).
- `qty_salida`: Cantidad de salida. En unidad base; las anulaciones de salidas en negativo. Origen: SAP MSEG.MENGE (BW 0ISSTOTSTCK).
- `qty_variacion_stock`: Variación de stock. qty_entrada − qty_salida; sumando las filas hasta una fecha se obtiene el stock en esa fecha. Origen: BW 0TOTALSTCK.
- `amt_valor_entrada`: Valor de entrada. En la moneda de la sociedad. Origen: SAP MSEG.DMBTR y MLDOC.STVAL (BW 0RECVS_VAL).
- `amt_valor_salida`: Valor de salida. En la moneda de la sociedad. Origen: SAP MSEG.DMBTR y MLDOC.STVAL (BW 0ISSVS_VAL).
- `amt_variacion_valor`: Variación de valor. amt_valor_entrada − amt_valor_salida; sumando las filas hasta una fecha se obtiene el valor del stock por material y centro. Origen: BW 0VALSTCKVAL.
- `ref_unidad`: Unidad base. Unidad de las cantidades. Origen: SAP MSEG.MEINS y MARA.MEINS (BW 0BASE_UOM).
- `ref_moneda`: Moneda. Moneda de la sociedad (EUR). Origen: BW 0LOC_CURRCY.
- `id_orden`: Orden Clave. Orden de fabricación u orden interna del movimiento; texto en dim_orden. Origen: SAP MSEG.AUFNR y MLDOC.AUFNR.
- `id_centro_coste`: Centro de coste Clave. Centro de coste del consumo; texto en dim_centro_coste. Origen: SAP MSEG.KOSTL.
- `id_pedido_compra`: Pedido de compra. Origen: SAP MSEG.EBELN.
- `id_posicion_pedido_compra`: Posición del pedido de compra. Origen: SAP MSEG.EBELP.
- `id_pedido_cliente`: Pedido de cliente. Origen: SAP MSEG.KDAUF.
- `id_posicion_pedido_cliente`: Posición del pedido de cliente. Origen: SAP MSEG.KDPOS.
- `id_centro_destino`: Centro destino Clave. Centro receptor o emisor del traslado; texto en dim_centro. Origen: SAP MSEG.UMWRK.
- `ref_almacen_destino`: Almacén destino. Almacén receptor o emisor del traslado. Origen: SAP MSEG.UMLGO.
- `id_material_destino`: Material destino Clave. Material receptor o emisor del traspaso; texto en dim_material. Origen: SAP MSEG.UMMAT.
- `id_documento_anulado`: Documento anulado. Documento de material que anula esta posición. Origen: SAP MSEG.SMBLN.
- `ref_tipo_referencia_ml`: Origen de la revalorización. PRCHG cambio de precio, MLHD cierre, RMRP factura, AFRU o COBK notificación…; solo revalorizaciones. Origen: SAP MLDOC.AWTYP.
- `ref_categoria_ml`: Categoría del ledger. Solo revalorizaciones. Origen: SAP MLDOC.CATEG.
- `ref_proceso_ml`: Tipo de proceso del ledger. Solo revalorizaciones. Origen: SAP MLDOC.PTYP.
- `ref_documento_ml`: Referencia del ledger. Referencia de la línea del ledger de materiales; solo revalorizaciones. Origen: SAP MLDOC.DOCREF.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_libro_mayor

Tabla `gold.sap_proxy_fct_libro_mayor`. Libro mayor. Saldos por sociedad, cuenta, división y periodo (origen 0FIGL_C01, parado en BW desde 2020) y partidas de compras con pedido (origen ZFIGL_O2). No sumar los dos orígenes juntos. Origen: SAP FAGLFLEXT, BKPF y BSEG (BW cubo 0FIGL_C01 y DSO ZFIGL_O2).

Código → texto: `id_sociedad` → `dim_sociedad`; `id_cuenta` → `dim_cuenta`; `id_material` → `dim_material`; `id_proveedor` → `dim_proveedor`.
Se relaciona con: `dim_cuenta`, `dim_material`, `dim_proveedor`, `dim_sociedad`, `dim_tiempo`.

Columnas:
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP FAGLFLEXT.RBUKRS (BW 0COMP_CODE).
- `ref_plan_cuentas`: Plan de cuentas Clave. Plan de cuentas de la sociedad (PCKH). Origen: SAP T001.KTOPL (BW 0CHRT_ACCTS).
- `id_cuenta`: Cuenta de mayor Clave. Cruza con dim_cuenta junto con ref_plan_cuentas. Origen: SAP FAGLFLEXT.RACCT (BW 0GL_ACCOUNT).
- `ref_division`: División. Vacía = sin división. Origen: SAP FAGLFLEXT.RBUSA (BW 0BUS_AREA).
- `num_ejercicio`: Ejercicio. Variante K2 = año natural. Origen: SAP FAGLFLEXT.RYEAR (BW 0FISCYEAR).
- `num_periodo_fiscal`: Periodo. 1 a 14; el 13 y el 14 son especiales (el 15 y el 16 de SAP se suman al 14). Origen: BW 0FISCPER3.
- `ref_periodo_fiscal`: Ejercicio y periodo. AAAAPPP. Origen: BW 0FISCPER.
- `dte_periodo`: Fecha del periodo. Primer día del mes del periodo (13 y 14 → diciembre). Cruza con dim_tiempo. Calculado en Databricks.
- `ref_version`: Versión del mayor. 001. Origen: SAP FAGLFLEXT.RVERS (BW 0VERSION).
- `ref_tipo_valor_bw`: Tipo de valor BW. 010 = real. Origen: BW 0VTYPE.
- `ref_tipo_moneda`: Tipo de moneda. 10 = moneda de la sociedad. Origen: BW 0CURTYPE.
- `ref_moneda`: Moneda. Moneda de la sociedad. Origen: SAP T001.WAERS (BW 0CURRENCY).
- `amt_debe`: Debe. Importe al debe del periodo. Origen: SAP FAGLFLEXT.HSLnn con DRCRK S (BW 0DEBIT).
- `amt_haber`: Haber. Importe al haber del periodo, en positivo. Origen: SAP FAGLFLEXT.HSLnn con DRCRK H (BW 0CREDIT).
- `amt_saldo_periodo`: Saldo del periodo. Debe − haber del periodo; no es medida de BW. Calculado en Databricks.
- `amt_saldo_arrastre`: Saldo de arrastre. Saldo de apertura del ejercicio (arrastre del año anterior); no es medida de BW. Origen: SAP FAGLFLEXT.HSLVT.
- `amt_saldo_acumulado`: Saldo acumulado. Saldo al final del periodo, con el arrastre. No sumar entre periodos. Origen: BW 0BALANCE.
- `cat_origen`: Origen de la fila. 0FIGL_C01 = saldos de cuentas; ZFIGL_O2 = partidas de compras con pedido. No sumar los dos juntos.
- `id_documento`: Documento contable. Solo ZFIGL_O2. Origen: SAP BSEG.BELNR (BW 0AC_DOC_NO).
- `id_posicion_documento`: Posición del documento. Solo ZFIGL_O2. Origen: SAP BSEG.BUZEI (BW 0ITEM_NUM).
- `ref_clase_documento`: Clase de documento. WE entrada de mercancía, RE factura, WA salida; solo ZFIGL_O2. Origen: SAP BKPF.BLART (BW 0AC_DOC_TYP).
- `dte_contabilizacion`: Fecha de contabilización. Solo ZFIGL_O2. Origen: SAP BKPF.BUDAT (BW 0PSTNG_DATE).
- `ref_clase_cuenta`: Clase de cuenta. S mayor, M material, A activo; solo ZFIGL_O2. Origen: SAP BSEG.KOART (BW 0ACCT_TYPE).
- `id_pedido_compra`: Pedido de compra. Solo ZFIGL_O2. Origen: SAP BSEG.EBELN (BW 0OI_EBELN).
- `id_posicion_pedido_compra`: Posición del pedido. Solo ZFIGL_O2. Origen: SAP BSEG.EBELP (BW 0OI_EBELP).
- `id_material`: Material Clave. Material del pedido; solo ZFIGL_O2. Texto en dim_material. Origen: SAP EKPO.MATNR (BW 0MATERIAL).
- `ref_grupo_articulos`: Grupo de artículos Clave. Del pedido; solo ZFIGL_O2. Origen: SAP EKPO.MATKL (BW 0MATL_GROUP).
- `id_proveedor`: Proveedor Clave. Proveedor del pedido; solo ZFIGL_O2. Texto en dim_proveedor. Origen: SAP EKKO.LIFNR (BW 0VENDOR).
- `amt_importe`: Importe. En la moneda de la sociedad, haber en negativo; solo ZFIGL_O2. Origen: SAP BSEG.DMBTR (BW 0AMOUNT).
- `qty_cantidad`: Cantidad. Con signo, solo en la línea de la operación EIN; solo ZFIGL_O2. Origen: SAP BSEG.ERFMG (BW 0QUANTITY).
- `ref_unidad`: Unidad. Unidad de qty_cantidad; solo ZFIGL_O2. Origen: SAP BSEG.ERFME (BW 0UNIT).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_materiales_peligrosos

Tabla `gold.sap_proxy_fct_materiales_peligrosos`. Materiales peligrosos. Toneladas almacenadas por día, material y almacén (ESME y WM01), por categoría APQ, Seveso e irritantes. Es un stock: no sumar días. Origen: foto diaria de la tabla Z de SAP ZMM_ISI; histórico de BW hasta la primera foto propia (BW cubos ZMM_ISI y ZMM_ISIBI).

Código → texto: `id_centro` → `dim_centro`; `id_material` → `dim_material`.
Se relaciona con: `dim_centro`, `dim_material`, `dim_tiempo`.

Columnas:
- `dte_fecha`: Fecha de la foto. Día en que se leyó la tabla del ERP (hora de Madrid). Cruza con dim_tiempo. Origen: BW 0CALDAY (día de la carga).
- `ref_origen`: Origen de la foto. BW = foto histórica del cubo de BW; ERP = foto de la tabla tomada en Databricks; CALCULADO = día sin foto, calculado con la lógica del programa desde el stock y el maestro actuales.
- `id_centro`: Centro Clave. ES10, el único que mira el programa. Texto en dim_centro.
- `ref_almacen`: Almacén. ESME o WM01. Origen: SAP ZMM_ISI.LGORT (BW LGORT).
- `id_material`: Material Clave. Texto en dim_material. Origen: SAP ZMM_ISI.MATNR (BW 0MATERIAL).
- `ref_tipo_material`: Tipo de material. Origen: SAP MARA.MTART (BW 0MATL_TYPE).
- `qty_toneladas`: Toneladas. Toneladas totales del material en el almacén ese día. Origen: SAP ZMM_ISI.
- `ref_unidad_toneladas`: Unidad. TO; si el material no tiene un peso convertible, su unidad base, como el programa. Origen: BW 0BASE_UOM.
- `qty_toneladas_apq1`: Toneladas APQ1. Solo WM01. Origen: SAP ZMM_ISI, característica APQ1_APQ (BW ZAPQ1).
- `qty_toneladas_apq6`: Toneladas APQ6. Solo WM01. Origen: SAP ZMM_ISI, característica APQ6_APQ (BW ZAPQ6).
- `qty_toneladas_apq10`: Toneladas APQ10. Solo ESME. Origen: SAP ZMM_ISI, característica APQ10_APQ (BW ZAPQ10).
- `qty_toneladas_e1_apq`: Toneladas E1 APQ. Solo WM01. Origen: SAP ZMM_ISI, característica E1_APQ (BW ZE1APQ).
- `qty_toneladas_e2_apq`: Toneladas E2 APQ. Solo WM01. Origen: SAP ZMM_ISI, característica E2_APQ (BW ZE2APQ).
- `qty_toneladas_irritantes`: Toneladas de irritantes. Solo WM01. Origen: SAP ZMM_ISI, característica IRRITANTE_APQ (BW ZIRR).
- `qty_toneladas_seveso_e1`: Toneladas Seveso E1. Origen: SAP ZMM_ISI, característica E1_SEVESO (BW ZE1).
- `qty_toneladas_seveso_e2`: Toneladas Seveso E2. Origen: SAP ZMM_ISI, característica E2_SEVESO (BW ZE2).
- `qty_toneladas_seveso_p5c`: Toneladas Seveso P5c. Solo ESME. Origen: SAP ZMM_ISI, característica P5C_SEVESO (BW ZP5C).
- `qty_toneladas_seveso_p3a`: Toneladas Seveso P3a. Solo WM01. Origen: SAP ZMM_ISI, característica P3A_SEVESO (BW ZP3A).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_necesidades_mrp

Tabla `gold.sap_proxy_fct_necesidades_mrp`. Necesidades MRP. Lista de necesidades y stock (transacción MD04) recalculada desde las tablas del ERP: una fila por elemento MRP con su cantidad y el disponible acumulado. Foto del día: se rehace entera cada día. Origen: SAP MARD, MARC, PBED, PLAF, AFPO, RESB, EBAN, EKET, EKES y VBBE (BW aDSO ZMD04, cubo ZPRODPLANIF).

Código → texto: `id_material` → `dim_material`; `id_centro` → `dim_centro`; `id_cliente` → `dim_cliente`; `id_proveedor` → `dim_proveedor`.
Se relaciona con: `dim_centro`, `dim_cliente`, `dim_material`, `dim_proveedor`.

Columnas:
- `id_material`: Material Clave. Texto en dim_material. Origen: BW 0MATERIAL.
- `id_centro`: Centro Clave. Centro de planificación; texto en dim_centro. Origen: BW 0PLANT.
- `num_linea`: Línea. Orden de la línea en la lista, como la MD04: stock, stock de seguridad y después los elementos por fecha. Origen: BW R_ALINE.
- `ref_tipo_elemento`: Tipo de elemento MRP. WB stock, SH stock de seguridad, PP previsión, SB necesidad secundaria, BB subcontratación, AR reserva de orden, VC pedido de cliente, VJ entrega, FE orden de fabricación, PA orden previsional, BA solicitud de pedido, BE reparto de pedido, LA confirmación, RP devolución. Origen: BW Z_MRPIND.
- `des_elemento`: Tipo de elemento MRP Texto. Abreviatura como en la MD04 (Stock, StocSg, NecPPl, OrdFab…). Origen: SAP T457T.
- `dte_fecha`: Fecha del elemento. Fecha de necesidad, entrega o disponibilidad; hoy para el stock y el stock de seguridad. Origen: BW 0CALDAY.
- `qty_cantidad`: Cantidad. En unidad base: entradas en positivo (stock, órdenes, pedidos, confirmaciones), necesidades en negativo (previsiones, reservas, pedidos de cliente, entregas, stock de seguridad, devoluciones). Origen: BW Z_REQQTY.
- `qty_disponible`: Disponible acumulado. Suma de qty_cantidad hasta esta línea, por material y centro, en el orden de num_linea. No se suma. Origen: BW Z_SCRQTY.
- `ref_unidad`: Unidad base. Origen: SAP MARA.MEINS.
- `id_documento`: Documento. Pedido de cliente o entrega, orden previsional, solicitud, pedido de compra, orden de fabricación, reserva u orden, según el tipo de elemento. Origen: SAP VBBE, PLAF, EBAN, EKET, EKES, AFPO y RESB.
- `ref_posicion`: Posición. Posición del documento.
- `ref_reparto`: Reparto. Reparto o confirmación del documento. Origen: SAP VBBE.ETENR, EKET.ETENR y EKES.ETENS.
- `ref_almacen`: Almacén. Almacén del elemento.
- `id_cliente`: Cliente Clave. En pedidos de cliente y entregas; texto en dim_cliente.
- `id_proveedor`: Proveedor Clave. En pedidos de compra, confirmaciones y solicitudes; texto en dim_proveedor.
- `ref_detalle`: Detalle. En previsiones, el tipo de necesidad; en necesidades secundarias, el material de la orden previsional que la genera; en órdenes previsionales, la clase. Aproximado a BW. Origen: SAP PBED.BEDAE, PLAF.PAART (BW Z_MRPELM).
- `dte_foto`: Fecha de la foto. Día de la carga; la tabla se rehace entera cada día, como el aDSO de BW.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_partidas_deudores

Tabla `gold.sap_proxy_fct_partidas_deudores`. Partidas de deudores. Partidas abiertas de clientes (foto del día, todas las clases de documento) con vencimiento neto e importe con signo. Los días vencidos y los tramos están en vw_cubo_z_deudor. Origen: SAP BSID (BW DSO Z_DEUDOR, InfoSet KH_DEUDORES, query ZFI_IMP_Q002).

Código → texto: `id_sociedad` → `dim_sociedad`; `id_cliente` → `dim_cliente`; `id_pagador` → `dim_cliente`; `id_cuenta` → `dim_cuenta`.
Se relaciona con: `dim_cliente`, `dim_cuenta`, `dim_sociedad`.

Columnas:
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP BSID.BUKRS (BW 0COMP_CODE).
- `num_ejercicio`: Ejercicio. Ejercicio del documento. Origen: SAP BSID.GJAHR (BW 0FISCYEAR).
- `id_documento`: Documento contable. Origen: SAP BSID.BELNR (BW 0BILL_NUM).
- `id_posicion`: Posición del documento. BW no la tiene en la clave y se queda con una sola línea por documento. Origen: SAP BSID.BUZEI.
- `id_cliente`: Cliente Clave. Cliente deudor; texto en dim_cliente. Origen: SAP BSID.KUNNR (BW 0CUSTOMER).
- `id_pagador`: Cliente pagador Clave. Pagador alternativo del cliente («Cadena» en la query de BW); texto en dim_cliente. Origen: SAP KNA1.KNRZA (BW 0PAYER).
- `ref_clase_documento`: Clase de documento. RF factura, CC efecto, AB compensación, RD y RP abono… Origen: SAP BSID.BLART (BW 0BILL_TYPE).
- `ref_indicador_cme`: Indicador de libro mayor especial. C y W efectos, D, V, I…; vacío = partida normal. Origen: SAP BSID.UMSKZ (BW 0FLAG).
- `ref_debe_haber`: Debe o haber. S debe, H haber. Origen: SAP BSID.SHKZG.
- `dte_documento`: Fecha del documento. Fecha de emisión de la factura. Origen: SAP BSID.BLDAT (BW 0BILL_DATE).
- `dte_contabilizacion`: Fecha de contabilización. Origen: SAP BSID.BUDAT (BW 0PSTNG_DATE).
- `num_periodo`: Periodo contable. Origen: SAP BSID.MONAT (BW 0FISCPER3).
- `dte_fecha_base`: Fecha base. Fecha desde la que se calcula el vencimiento. Origen: SAP BSID.ZFBDT.
- `ref_condicion_pago`: Condición de pago. Origen: SAP BSID.ZTERM (BW 0PMNTTRMS).
- `dte_vencimiento`: Vencimiento neto. Fecha base + días de la condición de pago, como SAP; en los abonos sin factura de referencia, la fecha base. Origen: SAP BSID.ZFBDT y ZBD1T-ZBD3T (BW ZSIFPREV).
- `amt_importe`: Importe. En la moneda de la sociedad, haber en negativo. Origen: SAP BSID.DMBTR (BW 0AMOUNT).
- `ref_moneda`: Moneda. Moneda de la sociedad. Origen: SAP T001.WAERS (BW 0CURRENCY).
- `amt_importe_moneda_documento`: Importe en moneda del documento. Con signo. No está en BW. Origen: SAP BSID.WRBTR.
- `ref_moneda_documento`: Moneda del documento. Origen: SAP BSID.WAERS.
- `ref_referencia`: Referencia. Referencia del documento. Origen: SAP BSID.XBLNR (BW 0REF_DOC_NO).
- `ref_factura_colectiva`: Factura colectiva. Número completo; BW solo guarda el primer dígito. Origen: SAP BSID.SAMNR (BW ZSICMULT).
- `ref_texto`: Texto. Texto de la posición. Origen: SAP BSID.SGTXT (BW ZTXT1).
- `id_pedido_cliente`: Pedido de cliente. Origen: SAP BSID.VBEL2 (BW 0DOC_NUMBER).
- `id_factura_sd`: Factura de ventas. No está en BW. Origen: SAP BSID.VBELN.
- `id_documento_compensacion`: Documento de compensación. En partidas abiertas casi siempre vacío. Origen: SAP BSID.AUGBL (BW 0CLR_DOC_NO).
- `ref_asignacion`: Asignación. No está en BW. Origen: SAP BSID.ZUONR.
- `id_cuenta`: Cuenta de mayor Clave. Cuenta asociada; texto en dim_cuenta. No está en BW. Origen: SAP BSID.HKONT.
- `ref_clave_contabilizacion`: Clave de contabilización. No está en BW. Origen: SAP BSID.BSCHL.
- `ref_via_pago`: Vía de pago. No está en BW. Origen: SAP BSID.ZLSCH.
- `ref_bloqueo_pago`: Bloqueo de pago. No está en BW. Origen: SAP BSID.ZLSPR.
- `num_nivel_reclamacion`: Nivel de reclamación. No está en BW. Origen: SAP BSID.MANST.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_pedidos_sd

Tabla `gold.sap_proxy_fct_pedidos_sd`. Pedidos de ventas. Pedidos, entregas, facturas y rechazos de ventas por posición de pedido, como el cubo comercial de BW; histórico desde 2015. Origen: SAP VBAK, VBAP, LIKP, LIPS, VBRK y VBRP (BW cubo ISDCOMERC, extractores ZBWSD_DOCUMENTO y ZSDDOCUMENTOS_RECH).

Código → texto: `id_organizacion_ventas` → `dim_org_ventas`; `id_canal_distribucion` → `dim_org_ventas`; `id_sector` → `dim_org_ventas`; `id_grupo_vendedores` → `dim_cliente_area_ventas`; `id_oficina_ventas` → `dim_cliente_area_ventas`; `id_cliente` → `dim_cliente`; `id_cliente_area_ventas` → `dim_cliente_area_ventas`; `id_cliente_destinatario` → `dim_cliente`; `id_material` → `dim_material`.
Se relaciona con: `dim_cliente`, `dim_cliente_area_ventas`, `dim_material`, `dim_org_ventas`, `dim_tiempo`.

Columnas:
- `ref_tipo_fila`: Tipo de fila. Rama del extractor de BW: A2_PEDIDO pedido sin entregas, B y C_ENTREGA entrega sin facturar, B y C_FACTURA factura, A1_FACTURA factura directa, MM_* pedidos de compra ZNB, RECHAZO posición rechazada. No está en BW.
- `id_pedido`: Pedido. Número del pedido de venta. Origen: SAP VBAK.VBELN (BW 0DOC_NUMBER).
- `id_posicion_pedido`: Posición del pedido. Origen: SAP VBAP.POSNR (BW 0S_ORD_ITEM).
- `id_entrega`: Entrega. En filas de entrega o factura; no está en BW. Origen: SAP LIPS.VBELN.
- `id_posicion_entrega`: Posición de la entrega. No está en BW. Origen: SAP LIPS.POSNR.
- `id_factura`: Factura. En filas de factura; no está en BW. Origen: SAP VBRP.VBELN.
- `id_posicion_factura`: Posición de la factura. No está en BW. Origen: SAP VBRP.POSNR.
- `ref_clase_factura`: Clase de factura. Decide el signo de la factura; no está en BW. Origen: SAP VBRK.FKART.
- `dte_fecha`: Fecha. Fecha preferente de entrega en pedidos y rechazos, salida de mercancías planificada en entregas y fecha de factura en facturas. Cruza con dim_tiempo. Origen: SAP VBAK.VDATU, LIKP.WADAT y VBRK.FKDAT (BW 0CALDAY).
- `num_anio`: Año. De dte_fecha. Origen: BW 0CALYEAR.
- `num_mes`: Mes. De dte_fecha. Origen: BW 0CALMONTH2.
- `ref_anio_mes`: Año mes. AAAAMM. Origen: BW 0CALMONTH.
- `ref_anio_semana`: Año semana. AAAASS (ISO). Origen: BW 0CALWEEK.
- `ref_clase_pedido`: Clase de pedido. ZTA, Z1B, ZRE… Origen: SAP VBAK.AUART (BW 0DOC_TYPE).
- `dte_creacion`: Fecha de creación del pedido. Origen: SAP VBAK.ERDAT (BW 0CPR_CREATE).
- `dte_entrega_preferente`: Fecha preferente de entrega. Origen: SAP VBAK.VDATU (BW 0DSDEL_DATE).
- `dte_salida_mercancia_plan`: Salida de mercancías planificada. De la entrega. Origen: SAP LIKP.WADAT (BW 0GI_DATE).
- `dte_salida_mercancia_real`: Salida de mercancías real. De la entrega. Origen: SAP LIKP.WADAT_IST (BW 0ACT_GI_DTE).
- `dte_reparto`: Fecha de reparto. Del primer reparto; solo en rechazos (la fuente principal de BW no la pasa al cubo). Origen: SAP VBEP.EDATU (BW 0SCHED_DATE).
- `dte_disponibilidad`: Fecha de disponibilidad. Solo en rechazos. Origen: SAP LIPS.MBDAT (BW 0MATAV_DATE).
- `ref_pedido_cliente`: Pedido del cliente. Referencia que pone el cliente; solo en rechazos. Origen: SAP VBAK.BSTNK (BW ZBSTNK).
- `id_organizacion_ventas`: Organización de ventas Clave. Texto en dim_org_ventas. Origen: SAP VBAK.VKORG (BW 0SALESORG).
- `id_canal_distribucion`: Canal de distribución Clave. Texto en dim_org_ventas. Origen: SAP VBAK.VTWEG (BW 0DISTR_CHAN).
- `id_sector`: Sector Clave. Texto en dim_org_ventas. Origen: SAP VBAK.SPART (BW 0DIVISION).
- `id_grupo_vendedores`: Grupo de vendedores Clave. Del pedido; texto en dim_cliente_area_ventas. Origen: SAP VBAK.VKGRP (BW 0SALES_GRP).
- `id_oficina_ventas`: Oficina de ventas Clave. Del pedido; texto en dim_cliente_area_ventas. Origen: SAP VBAK.VKBUR (BW 0SALES_OFF).
- `id_cliente`: Cliente Clave. Solicitante; texto en dim_cliente. Origen: SAP VBAK.KUNNR (BW 0CUSTOMER).
- `id_cliente_area_ventas`: Cliente del área de ventas Clave. Cruza con dim_cliente_area_ventas junto con la organización de ventas, el canal y el sector. Origen: SAP VBAK.KUNNR (BW 0CUST_SALES).
- `id_cliente_destinatario`: Cliente destinatario Clave. Destinatario de la posición; si no hay, el de la cabecera. Texto en dim_cliente. Origen: SAP VBPA función WE (BW 0SHIP_TO).
- `id_grupo_vendedores_sf`: Grupo de vendedores SF Clave. Grupo de vendedores del maestro del cliente, no el del pedido. Origen: SAP KNVV.VKGRP (BW ZS_GRP_SF).
- `id_oficina_ventas_sf`: Oficina de ventas SF Clave. Oficina de ventas del maestro del cliente, no la del pedido. Origen: SAP KNVV.VKBUR (BW ZS_OFF_SF).
- `id_material`: Material Clave. Texto y atributos en dim_material. Origen: SAP VBAP.MATNR (BW 0MATERIAL).
- `ref_grupo_articulos`: Grupo de artículos Clave. Origen: SAP MARA.MATKL (BW 0MATL_GROUP).
- `ref_tipo_posicion`: Tipo de posición. Vacío en rechazos. Origen: SAP VBAP.PSTYV (BW 0ITEM_CATEG).
- `ref_motivo_pedido`: Motivo del pedido. Origen: SAP VBAK.AUGRU (BW 0ORD_REASON).
- `ref_motivo_rechazo`: Motivo de rechazo. Origen: SAP VBAP.ABGRU (BW 0REASON_REJ).
- `ref_indicador_bonificacion`: Indicador de bonificación. 0 si el tipo de posición es ZANN, ZKLN, ZNAN o ZRNN (sin cargo); si no, 1; vacío en rechazos. Origen: regla de BW (YSDBONIF).
- `id_pedido_posicion`: Pedido y posición. Número de pedido + posición en un solo campo. Origen: BW YSDPEDPOS.
- `ref_semana`: Semana. Número de semana (2 dígitos) de dte_fecha. Origen: BW YWEEK.
- `ref_indicador_fechas`: Indicador de fechas. 0 si la fecha preferente de entrega es anterior a la salida real de mercancías (entrega tarde); si no, 1. Origen: regla de BW (ZFECHAS1).
- `ref_moneda`: Moneda. Moneda del pedido; en filas de factura, la de la factura; en rechazos, EUR. Origen: SAP VBAK.WAERK y VBRK.WAERK (BW 0CURRENCY).
- `ref_unidad`: Unidad. Siempre ST: todas las cantidades se pasan a unidades. Origen: BW 0UNIT.
- `qty_pedido`: Unidades pedidas. Cantidad del pedido; su significado depende del tipo de fila. Origen: BW YSDUDPED.
- `amt_pedido`: Importe pedido. Valor neto menos el subtotal 4 (NETWR − KZWI4). Origen: SAP VBAP (BW YSDIMPPED).
- `qty_entregado`: Unidades entregadas. Origen: SAP LIPS (BW YSDUDENT).
- `amt_entregado`: Importe entregado. Precio del pedido × cantidad entregada, o el de la factura. Origen: BW YSDIMPENT.
- `qty_facturado`: Unidades facturadas. Origen: SAP VBRP (BW YSDUDFAC).
- `amt_facturado`: Importe facturado. Valor neto menos el subtotal 4, con el signo de la clase de factura. Origen: SAP VBRP (BW YSDIMPFAC).
- `qty_rechazado`: Unidades rechazadas. Pedido − entregado; también en los pedidos gratuitos Z1B y Z2B, que BW no resta (corregido). Origen: BW YSDUDREP.
- `amt_rechazado`: Importe rechazado. Valor neto − facturado. Origen: BW YSDIMPREP.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_pedidos_sd_fotos

Tabla `gold.sap_proxy_fct_pedidos_sd_fotos`. Fotos diarias de pedidos de ventas. Copia completa de fct_pedidos_sd de cada día, con su fecha; se guardan los 3 últimos días para ver cómo cambia la cartera. Origen: fct_pedidos_sd (BW cubo COMERC_D y multicubo ISSEGPED).

Código → texto: `id_organizacion_ventas` → `dim_org_ventas`; `id_canal_distribucion` → `dim_org_ventas`; `id_sector` → `dim_org_ventas`; `id_grupo_vendedores` → `dim_cliente_area_ventas`; `id_oficina_ventas` → `dim_cliente_area_ventas`; `id_cliente` → `dim_cliente`; `id_cliente_area_ventas` → `dim_cliente_area_ventas`; `id_cliente_destinatario` → `dim_cliente`; `id_material` → `dim_material`.
Se relaciona con: `dim_cliente`, `dim_cliente_area_ventas`, `dim_material`, `dim_org_ventas`, `dim_tiempo`.

Columnas:
- `dte_foto`: Fecha de la foto. Día en que se hizo la copia de fct_pedidos_sd.
- `ref_tipo_fila`: Tipo de fila. Rama del extractor de BW: A2_PEDIDO pedido sin entregas, B y C_ENTREGA entrega sin facturar, B y C_FACTURA factura, A1_FACTURA factura directa, MM_* pedidos de compra ZNB, RECHAZO posición rechazada. No está en BW.
- `id_pedido`: Pedido. Número del pedido de venta. Origen: SAP VBAK.VBELN (BW 0DOC_NUMBER).
- `id_posicion_pedido`: Posición del pedido. Origen: SAP VBAP.POSNR (BW 0S_ORD_ITEM).
- `id_entrega`: Entrega. En filas de entrega o factura; no está en BW. Origen: SAP LIPS.VBELN.
- `id_posicion_entrega`: Posición de la entrega. No está en BW. Origen: SAP LIPS.POSNR.
- `id_factura`: Factura. En filas de factura; no está en BW. Origen: SAP VBRP.VBELN.
- `id_posicion_factura`: Posición de la factura. No está en BW. Origen: SAP VBRP.POSNR.
- `ref_clase_factura`: Clase de factura. Decide el signo de la factura; no está en BW. Origen: SAP VBRK.FKART.
- `dte_fecha`: Fecha. Fecha preferente de entrega en pedidos y rechazos, salida de mercancías planificada en entregas y fecha de factura en facturas. Cruza con dim_tiempo. Origen: SAP VBAK.VDATU, LIKP.WADAT y VBRK.FKDAT (BW 0CALDAY).
- `num_anio`: Año. De dte_fecha. Origen: BW 0CALYEAR.
- `num_mes`: Mes. De dte_fecha. Origen: BW 0CALMONTH2.
- `ref_anio_mes`: Año mes. AAAAMM. Origen: BW 0CALMONTH.
- `ref_anio_semana`: Año semana. AAAASS (ISO). Origen: BW 0CALWEEK.
- `ref_clase_pedido`: Clase de pedido. ZTA, Z1B, ZRE… Origen: SAP VBAK.AUART (BW 0DOC_TYPE).
- `dte_creacion`: Fecha de creación del pedido. Origen: SAP VBAK.ERDAT (BW 0CPR_CREATE).
- `dte_entrega_preferente`: Fecha preferente de entrega. Origen: SAP VBAK.VDATU (BW 0DSDEL_DATE).
- `dte_salida_mercancia_plan`: Salida de mercancías planificada. De la entrega. Origen: SAP LIKP.WADAT (BW 0GI_DATE).
- `dte_salida_mercancia_real`: Salida de mercancías real. De la entrega. Origen: SAP LIKP.WADAT_IST (BW 0ACT_GI_DTE).
- `dte_reparto`: Fecha de reparto. Del primer reparto; solo en rechazos (la fuente principal de BW no la pasa al cubo). Origen: SAP VBEP.EDATU (BW 0SCHED_DATE).
- `dte_disponibilidad`: Fecha de disponibilidad. Solo en rechazos. Origen: SAP LIPS.MBDAT (BW 0MATAV_DATE).
- `ref_pedido_cliente`: Pedido del cliente. Referencia que pone el cliente; solo en rechazos. Origen: SAP VBAK.BSTNK (BW ZBSTNK).
- `id_organizacion_ventas`: Organización de ventas Clave. Texto en dim_org_ventas. Origen: SAP VBAK.VKORG (BW 0SALESORG).
- `id_canal_distribucion`: Canal de distribución Clave. Texto en dim_org_ventas. Origen: SAP VBAK.VTWEG (BW 0DISTR_CHAN).
- `id_sector`: Sector Clave. Texto en dim_org_ventas. Origen: SAP VBAK.SPART (BW 0DIVISION).
- `id_grupo_vendedores`: Grupo de vendedores Clave. Del pedido; texto en dim_cliente_area_ventas. Origen: SAP VBAK.VKGRP (BW 0SALES_GRP).
- `id_oficina_ventas`: Oficina de ventas Clave. Del pedido; texto en dim_cliente_area_ventas. Origen: SAP VBAK.VKBUR (BW 0SALES_OFF).
- `id_cliente`: Cliente Clave. Solicitante; texto en dim_cliente. Origen: SAP VBAK.KUNNR (BW 0CUSTOMER).
- `id_cliente_area_ventas`: Cliente del área de ventas Clave. Cruza con dim_cliente_area_ventas junto con la organización de ventas, el canal y el sector. Origen: SAP VBAK.KUNNR (BW 0CUST_SALES).
- `id_cliente_destinatario`: Cliente destinatario Clave. Destinatario de la posición; si no hay, el de la cabecera. Texto en dim_cliente. Origen: SAP VBPA función WE (BW 0SHIP_TO).
- `id_grupo_vendedores_sf`: Grupo de vendedores SF Clave. Grupo de vendedores del maestro del cliente, no el del pedido. Origen: SAP KNVV.VKGRP (BW ZS_GRP_SF).
- `id_oficina_ventas_sf`: Oficina de ventas SF Clave. Oficina de ventas del maestro del cliente, no la del pedido. Origen: SAP KNVV.VKBUR (BW ZS_OFF_SF).
- `id_material`: Material Clave. Texto y atributos en dim_material. Origen: SAP VBAP.MATNR (BW 0MATERIAL).
- `ref_grupo_articulos`: Grupo de artículos Clave. Origen: SAP MARA.MATKL (BW 0MATL_GROUP).
- `ref_tipo_posicion`: Tipo de posición. Vacío en rechazos. Origen: SAP VBAP.PSTYV (BW 0ITEM_CATEG).
- `ref_motivo_pedido`: Motivo del pedido. Origen: SAP VBAK.AUGRU (BW 0ORD_REASON).
- `ref_motivo_rechazo`: Motivo de rechazo. Origen: SAP VBAP.ABGRU (BW 0REASON_REJ).
- `ref_indicador_bonificacion`: Indicador de bonificación. 0 si el tipo de posición es ZANN, ZKLN, ZNAN o ZRNN (sin cargo); si no, 1; vacío en rechazos. Origen: regla de BW (YSDBONIF).
- `ref_indicador_fechas`: Indicador de fechas. 0 si la fecha preferente de entrega es anterior a la salida real de mercancías (entrega tarde); si no, 1. Origen: regla de BW (ZFECHAS1).
- `ref_moneda`: Moneda. Moneda del pedido; en filas de factura, la de la factura; en rechazos, EUR. Origen: SAP VBAK.WAERK y VBRK.WAERK (BW 0CURRENCY).
- `ref_unidad`: Unidad. Siempre ST: todas las cantidades se pasan a unidades. Origen: BW 0UNIT.
- `qty_pedido`: Unidades pedidas. Cantidad del pedido; su significado depende del tipo de fila. Origen: BW YSDUDPED.
- `amt_pedido`: Importe pedido. Valor neto menos el subtotal 4 (NETWR − KZWI4). Origen: SAP VBAP (BW YSDIMPPED).
- `qty_entregado`: Unidades entregadas. Origen: SAP LIPS (BW YSDUDENT).
- `amt_entregado`: Importe entregado. Precio del pedido × cantidad entregada, o el de la factura. Origen: BW YSDIMPENT.
- `qty_facturado`: Unidades facturadas. Origen: SAP VBRP (BW YSDUDFAC).
- `amt_facturado`: Importe facturado. Valor neto menos el subtotal 4, con el signo de la clase de factura. Origen: SAP VBRP (BW YSDIMPFAC).
- `qty_rechazado`: Unidades rechazadas. Pedido − entregado; también en los pedidos gratuitos Z1B y Z2B, que BW no resta (corregido). Origen: BW YSDUDREP.
- `amt_rechazado`: Importe rechazado. Valor neto − facturado. Origen: BW YSDIMPREP.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.
- `id_pedido_posicion`: Pedido y posición. Número de pedido + posición en un solo campo. Origen: BW YSDPEDPOS.
- `ref_semana`: Semana. Número de semana (2 dígitos) de dte_fecha. Origen: BW YWEEK.

## fct_precios_material

Tabla `gold.sap_proxy_fct_precios_material`. Precios de material por componente de coste. Entradas del ledger de materiales con las cantidades de fabricación y traspasos (origen ZDSOANPR) y desglose del precio estándar o periódico por componente (origen ZMATCOST). Juntos son el multicubo ZMCANPR; no sumar los dos orígenes juntos. Origen: SAP CKMLHD, MLDOC, MLDOCCCS, AFPO y CKMLPRKEPH (BW DSO ZDSOANPR y ZMATCOST).

Código → texto: `id_sociedad` → `dim_sociedad`; `id_centro` → `dim_centro`; `id_material` → `dim_material`; `ref_estructura_componentes` → `dim_componente_coste`; `id_componente_coste` → `dim_componente_coste`.
Se relaciona con: `dim_centro`, `dim_componente_coste`, `dim_material`, `dim_sociedad`, `dim_tiempo`.

Columnas:
- `cat_origen`: Origen de la fila. ZDSOANPR = entradas del ledger por componente; ZMATCOST = desglose del precio por componente. No sumar los dos juntos.
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP T001K por ámbito de valoración.
- `id_centro`: Centro Clave. Ámbito de valoración; texto en dim_centro. Origen: SAP CKMLHD.BWKEY.
- `id_material`: Material Clave. Texto en dim_material. Origen: SAP CKMLHD.MATNR (BW 0MATERIAL).
- `num_ejercicio`: Ejercicio. Variante K2 = año natural. Origen: BW 0FISCYEAR.
- `num_periodo_fiscal`: Periodo. 1 a 12. Origen: BW 0FISCPER3.
- `ref_periodo_fiscal`: Ejercicio y periodo. AAAAPPP. Origen: BW 0FISCPER.
- `dte_periodo`: Fecha del periodo. Primer día del mes del periodo. Cruza con dim_tiempo. Calculado en Databricks.
- `ref_estructura_componentes`: Estructura de componentes Clave. 01; cruza con dim_componente_coste. Origen: BW 0CCOMPSTRUC.
- `id_componente_coste`: Componente de coste Clave. Cruza con dim_componente_coste junto con ref_estructura_componentes. Origen: BW 0COSTCOMP.
- `ref_tipo_moneda`: Tipo de moneda. 10 = moneda de la sociedad.
- `ref_moneda`: Moneda. Origen: BW 0CURRENCY.
- `amt_importe_entradas`: Importe de las entradas. Importe de las entradas del periodo en el componente; solo ZDSOANPR. Origen: SAP MLDOCCCS.TOT de MLDOC con categoría ZU (BW ZIMP).
- `qty_entregada_fabricacion`: Cantidad entregada de fabricación. Entregado por las órdenes de fabricación del material en el mes; repetida en cada componente (no sumar entre componentes); solo ZDSOANPR. Origen: SAP AFPO.WEMNG por mes de AFKO.GLTRI.
- `ref_unidad_base`: Unidad base. Unidad de qty_entregada_fabricacion; solo ZDSOANPR. Origen: SAP AFPO.MEINS (BW 0BASE_UOM).
- `qty_traspasos`: Cantidad de traspasos. Traspasos del material en el periodo; repetida en cada componente (no sumar entre componentes); solo ZDSOANPR. Origen: SAP MLDOC.QUANT de entradas de tipo de proceso BU.
- `ref_unidad`: Unidad. Unidad de qty_traspasos; solo ZDSOANPR. Origen: SAP MLDOC.MEINS (BW 0UNIT).
- `id_objeto_ml`: Objeto del ledger de materiales. Uno por material y centro en KH; solo ZMATCOST. Origen: SAP CKMLHD.KALNR.
- `ref_tipo_componente`: Tipo de desglose. H = principal; solo ZMATCOST. Origen: SAP KEART (BW 0REC_TYPE).
- `ref_tipo_precio`: Tipo de precio. S estándar, V periódico; solo ZMATCOST. Origen: SAP CKMLPRKEPH.PRTYP (BW 0PRICE_TYPE).
- `ref_nivel_coste`: Nivel de coste. Vacío = coste total, X = coste de los niveles inferiores; solo ZMATCOST. Origen: SAP CKMLPRKEPH.KKZST (BW 0COSTLEVEL).
- `amt_precio_componente`: Precio del componente. Parte del precio del material que corresponde al componente; solo ZMATCOST. Origen: SAP CKMLPRKEPH.KSTnnn (BW 0AMOUNT).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_produccion

Tabla `gold.sap_proxy_fct_produccion`. Producción. Órdenes de fabricación y órdenes previsionales, una fila por orden, con cantidades, valor de entrada y horas reales y teóricas. Corrige el arrastre de valores del extractor de BW. Origen: SAP AFKO, AFPO, AFVV, AUFK y PLAF (BW cubo ZBW_AFKO).

Código → texto: `id_material` → `dim_material`; `id_centro` → `dim_centro`; `id_centro_planificacion` → `dim_centro`; `id_version_fabricacion` → `dim_version_fabricacion`; `id_puesto_trabajo` → `dim_puesto_trabajo`.
Se relaciona con: `dim_centro`, `dim_material`, `dim_puesto_trabajo`, `dim_tiempo`, `dim_version_fabricacion`.

Columnas:
- `cat_origen`: Tipo de orden. ORDEN = orden de fabricación; PREVISIONAL = orden previsional. Origen: BW ZBW_AFKO y ZBW_PLAF.
- `id_orden_produccion`: Orden de fabricación Clave. En las previsionales, el número de orden previsional con 12 dígitos. Atributos en dim_orden_produccion. Origen: SAP AFKO.AUFNR y PLAF.PLNUM (BW 0PRODORDER).
- `dte_fecha`: Fecha. Fin programado de la orden o inicio extremo de la previsional. Cruza con dim_tiempo. Origen: SAP AFKO.GLTRS y PLAF.PSTTR (BW 0CALDAY).
- `id_material`: Material Clave. Material a fabricar; texto en dim_material. Origen: SAP AFKO.PLNBEZ y PLAF.MATNR (BW 0MATERIAL).
- `id_centro`: Centro Clave. Texto en dim_centro. Origen: SAP AFPO.DWERK y PLAF.PWWRK (BW 0PLANT).
- `id_centro_planificacion`: Centro de planificación Clave. Texto en dim_centro. Origen: SAP AFPO.PWERK y PLAF.PLWRK (BW 0P_PLANT).
- `ref_almacen`: Almacén de entrada. Solo órdenes. Origen: SAP AFPO.LGORT (BW 0STOR_LOC).
- `id_version_fabricacion`: Versión de fabricación Clave. Solo órdenes; cruza con dim_version_fabricacion junto con el material y el centro. Origen: SAP AFPO.VERID (BW 0PRODVERS).
- `id_lote_inspeccion`: Lote de inspección Clave. Solo órdenes; atributos en dim_lote_inspeccion. Origen: SAP AFKO.PRUEFLOS (BW 0INSP_LOT).
- `id_puesto_trabajo`: Puesto de trabajo Clave. Puesto de la primera operación; LIN_C si no tiene y su clave de control es ZP04. Solo órdenes. Texto en dim_puesto_trabajo. Origen: SAP CRHD.ARBPL (BW 0WORKCENTER).
- `ref_escenario_planificacion`: Escenario de planificación. 000 = operativo; solo previsionales. Origen: SAP PLAF.PLSCN (BW ZESCPL).
- `qty_cantidad_orden`: Cantidad de la orden. Origen: SAP AFPO.PGMNG y PLAF.GSMNG (BW ZCANTORD).
- `ref_unidad`: Unidad. Unidad de qty_cantidad_orden. Origen: SAP AFPO.MEINS y PLAF.MEINS (BW 0BASE_UOM).
- `qty_cantidad_base`: Cantidad total de la orden. Solo órdenes. Origen: SAP AFKO.GAMNG (BW ZCANBASE).
- `ref_unidad_base`: Unidad base. Unidad de qty_cantidad_base, qty_cantidad_notificada y qty_rechazo_notificado. Origen: SAP AFKO.GMEIN (BW 0BASE_UOM).
- `qty_cantidad_entregada`: Cantidad entregada. Cantidad que ha entrado en almacén; solo órdenes. Origen: SAP AFPO.WEMNG (BW 0PDLV_QTY).
- `ref_unidad_entrada`: Unidad de entrada. Unidad de qty_cantidad_entregada y qty_desviacion_entrada. Origen: SAP AFPO.AMEIN (BW 0BASE_UOM).
- `qty_cantidad_confirmada`: Cantidad confirmada. Origen: SAP AFPO.VFMNG y PLAF.VFMNG (BW 0PCONF_QTY).
- `qty_cantidad_notificada`: Cantidad buena notificada. Solo órdenes. Origen: SAP AFKO.IGMNG (BW ZIGMNG).
- `qty_rechazo_notificado`: Rechazo notificado. Cantidad rechazada notificada en planta; solo órdenes. Origen: SAP AFKO.IASMG (BW ZIASMG).
- `qty_desviacion_entrada`: Desviación de la entrada. Diferencia de la cantidad de entrada respecto a la prevista; solo órdenes. Origen: SAP AFPO.IAMNG (BW ZDESVCANT).
- `amt_valor_entrada`: Valor de la entrada. Valor de la entrada de mercancías; solo órdenes. Origen: SAP AFPO.WEWRT (BW 0LIV_GRVHIC).
- `ref_moneda`: Moneda. Moneda de amt_valor_entrada. Origen: SAP AUFK.WAERS (BW 0INV_CURR).
- `qty_tamano_lote_desde`: Tamaño de lote desde. De la hoja de ruta; solo órdenes. Origen: SAP AFKO.PLSVB (BW 0LOTSIZE).
- `ref_unidad_hoja_ruta`: Unidad de la hoja de ruta. Unidad de qty_tamano_lote_desde. Origen: SAP AFKO.PLNME (BW 0UNIT).
- `qty_horas_preparacion_real`: Horas de preparación reales. De la operación ZP02; solo órdenes. Origen: SAP AFVV.ISM01 (BW ZHPRENT).
- `ref_unidad_preparacion_real`: Unidad de horas de preparación reales. Siempre H: los minutos se pasan a horas (en BW había una sola unidad para las cuatro horas). Origen: SAP AFVV.ILE01.
- `qty_horas_limpieza_real`: Horas de limpieza reales. De la operación ZP02; solo órdenes. Origen: SAP AFVV.ISM02 (BW ZHLIMNT).
- `ref_unidad_limpieza_real`: Unidad de horas de limpieza reales. Siempre H: los minutos se pasan a horas (en BW había una sola unidad para las cuatro horas). Origen: SAP AFVV.ILE02.
- `qty_horas_maquina_real`: Horas de máquina reales. De la operación ZP02; solo órdenes. Origen: SAP AFVV.ISM03 (BW ZHMAQNT).
- `ref_unidad_maquina_real`: Unidad de horas de máquina reales. Siempre H: los minutos se pasan a horas (en BW había una sola unidad para las cuatro horas). Origen: SAP AFVV.ILE03.
- `qty_horas_mano_obra_real`: Horas de mano de obra reales. De la operación ZP02; solo órdenes. Origen: SAP AFVV.ISM04 (BW ZHMODNT).
- `ref_unidad_mano_obra_real`: Unidad de horas de mano de obra reales. Siempre H: los minutos se pasan a horas (en BW había una sola unidad para las cuatro horas). Origen: SAP AFVV.ILE04.
- `qty_horas_preparacion_teorica`: Horas de preparación teóricas. Tiempo estándar × cantidad de la operación / base; solo órdenes. Origen: SAP AFVV.VGW01, MGVRG y BMSCH (BW ZHPREAN).
- `ref_unidad_preparacion_teorica`: Unidad de horas de preparación teóricas. Siempre H: los minutos se pasan a horas (en BW había una sola unidad para las cuatro horas). Origen: SAP AFVV.VGE01.
- `qty_horas_limpieza_teorica`: Horas de limpieza teóricas. Tiempo estándar × cantidad de la operación / base; solo órdenes. Origen: SAP AFVV.VGW02, MGVRG y BMSCH (BW ZHLIMAN).
- `ref_unidad_limpieza_teorica`: Unidad de horas de limpieza teóricas. Siempre H: los minutos se pasan a horas (en BW había una sola unidad para las cuatro horas). Origen: SAP AFVV.VGE02.
- `qty_horas_maquina_teorica`: Horas de máquina teóricas. Tiempo estándar × cantidad de la operación / base; solo órdenes. Origen: SAP AFVV.VGW03, MGVRG y BMSCH (BW ZHMAQAN).
- `ref_unidad_maquina_teorica`: Unidad de horas de máquina teóricas. Siempre H: los minutos se pasan a horas (en BW había una sola unidad para las cuatro horas). Origen: SAP AFVV.VGE03.
- `qty_horas_mano_obra_teorica`: Horas de mano de obra teóricas. Tiempo estándar × cantidad de la operación / base; solo órdenes. Origen: SAP AFVV.VGW04, MGVRG y BMSCH (BW ZHMODAN).
- `ref_unidad_mano_obra_teorica`: Unidad de horas de mano de obra teóricas. Siempre H: los minutos se pasan a horas (en BW había una sola unidad para las cuatro horas). Origen: SAP AFVV.VGE04.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_reservas_pp

Tabla `gold.sap_proxy_fct_reservas_pp`. Reservas de producción. Reservas de material para las órdenes (componentes necesarios y tomados), una fila por línea de reserva, sin las cargas repetidas de BW. Origen: SAP RESB (BW cubo ZBW_RESB y DSO ZDSORESB).

Código → texto: `id_material` → `dim_material`; `id_material_causante` → `dim_material`; `id_centro` → `dim_centro`; `id_sociedad` → `dim_sociedad`; `id_cuenta` → `dim_cuenta`.
Se relaciona con: `dim_centro`, `dim_cuenta`, `dim_material`, `dim_sociedad`, `dim_tiempo`.

Columnas:
- `id_reserva`: Reserva. Número de reserva. Origen: SAP RESB.RSNUM (BW ZRSNUM).
- `id_posicion_reserva`: Posición de la reserva. Origen: SAP RESB.RSPOS (BW ZRSPOS).
- `ref_tipo_reserva`: Tipo de registro de la reserva. Parte de la clave en SAP. Origen: SAP RESB.RSART.
- `dte_fecha`: Fecha de necesidad. Día en que se necesita el componente. Cruza con dim_tiempo. Origen: SAP RESB.BDTER (BW 0CALDAY).
- `id_orden_produccion`: Orden de fabricación Clave. Vacía en reservas sin orden (clase BB). Atributos en dim_orden_produccion. Origen: SAP RESB.AUFNR (BW 0PRODORDER).
- `id_orden_previsional`: Orden previsional. Orden de las necesidades secundarias (clase SB); no está en BW. Origen: SAP RESB.PLNUM.
- `id_material`: Material Clave. Componente reservado; texto en dim_material. Origen: SAP RESB.MATNR (BW 0MATERIAL).
- `id_material_causante`: Material causante Clave. Material que fabrica la orden (conjunto superior); texto en dim_material. Origen: SAP RESB.BAUGR (BW ZCAUSANTE).
- `ref_material_no_almacen`: Material no de almacén. Vacío en KH (en BW solo lo tiene una carga errónea de 2021). Origen: SAP RESB.NOMAT (BW ZMATANT).
- `id_centro`: Centro Clave. Texto en dim_centro. Origen: SAP RESB.WERKS (BW WERKS).
- `id_sociedad`: Sociedad Clave. Sociedad del centro; texto en dim_sociedad. Origen: SAP T001K.BUKRS.
- `ref_plan_cuentas`: Plan de cuentas Clave. Para cruzar con dim_cuenta. Origen: SAP T001.KTOPL.
- `id_cuenta`: Cuenta de mayor Clave. Cruza con dim_cuenta junto con ref_plan_cuentas. Origen: SAP RESB.SAKNR (BW 0GL_ACCOUNT).
- `ref_division`: División. Vacía en KH. Origen: SAP RESB.GSBER (BW 0BUS_AREA).
- `ref_almacen`: Almacén. Origen: SAP RESB.LGORT (BW LGORT).
- `ref_lote`: Lote. Origen: SAP RESB.CHARG (BW 0BATCH).
- `ref_clase_necesidad`: Clase de necesidad. AR reserva de orden, BB reserva sin orden, SB necesidad secundaria de orden previsional. Origen: SAP RESB.BDART (BW ZCLNEC).
- `ref_clase_movimiento`: Clase de movimiento. Origen: SAP RESB.BWART (BW 0MOVETYPE).
- `ref_debe_haber`: Debe o haber. Origen: SAP RESB.SHKZG (BW 0DCINDIC).
- `ref_stock_especial`: Stock especial. Vacío en KH. Origen: SAP RESB.SOBKZ (BW 0INDSPECSTK).
- `flg_borrado`: Posición borrada. La llevan las reservas de órdenes con cierre técnico. Origen: SAP RESB.XLOEK (BW 0ME_DEL_IND).
- `flg_salida_final`: Salida final. Ya no se tomará más cantidad de la reserva; no está en BW. Origen: SAP RESB.KZEAR.
- `id_pedido_cliente`: Pedido de cliente. Vacío en KH. Origen: SAP RESB.KDAUF (BW ZKAUFN).
- `id_posicion_pedido_cliente`: Posición del pedido de cliente. Vacía en KH. Origen: SAP RESB.KDPOS (BW 0SORD_ITEM).
- `id_solicitud_pedido`: Solicitud de pedido. Vacía en KH. Origen: SAP RESB.BANFN (BW ZSICBANFN).
- `ref_numero_serie`: Número de serie. Vacío en KH. Origen: SAP RESB.SERNR (BW 0RPA_SNU).
- `id_centro_destino`: Centro destino Clave. Centro receptor; vacío en KH. Origen: SAP RESB.UMWRK (BW 0MOVE_PLANT).
- `ref_almacen_destino`: Almacén destino. Almacén receptor; vacío en KH. Origen: SAP RESB.UMLGO (BW YALMACEN).
- `ref_posicion_lista`: Posición de la lista de materiales. Sin el «+» inicial, como la rutina de BW. Origen: SAP RESB.POSNR (BW 0AB_POSNR_L).
- `id_lista_materiales`: Lista de materiales. Origen: SAP RESB.STLNR (BW ZLISTAMAT).
- `des_texto_1`: Texto de la posición 1. Primera línea del texto. Origen: SAP RESB.POTX1 (BW ZTXT1).
- `des_texto_2`: Texto de la posición 2. Segunda línea del texto. Origen: SAP RESB.POTX2 (BW ZTXT2).
- `qty_necesaria`: Cantidad necesaria. Origen: SAP RESB.BDMNG (BW 0REQ_QTY).
- `ref_unidad`: Unidad. Unidad de qty_necesaria y qty_tomada. Origen: SAP RESB.MEINS (BW 0BASE_UOM).
- `qty_tomada`: Cantidad tomada. Salida de mercancías ya hecha contra la reserva. Origen: SAP RESB.ENMNG (BW ZCTOMA).
- `qty_entrada`: Cantidad en unidad de entrada. Origen: SAP RESB.ERFMG (BW 0OI_ERFMG).
- `ref_unidad_entrada`: Unidad de entrada. Unidad de qty_entrada. Origen: SAP RESB.ERFME (BW 0UNIT).
- `qty_lmeng`: Cantidad LMENG. Vacía en KH; en BW va a una característica y siempre vale 0. Origen: SAP RESB.LMENG.
- `amt_valor_tomado`: Valor tomado. Valor de la cantidad tomada. Origen: SAP RESB.ENWRT (BW 0VAL_STOCK).
- `ref_moneda`: Moneda. Moneda de amt_valor_tomado. Origen: SAP RESB.WAERS (BW 0CURRENCY).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## fct_transporte

Tabla `gold.sap_proxy_fct_transporte`. Transporte. Pesos y costes de transporte por posición de entrega: filas ENTREGA con el peso y filas COSTE con el importe, en filas distintas. Origen: SAP LIKP, LIPS, VTTK, VTTS, VFKP y VFKN (BW cubo GTRANS).

Código → texto: `id_material` → `dim_material`; `id_cliente_destinatario` → `dim_cliente`; `id_cliente_solicitante` → `dim_cliente`; `id_organizacion_ventas` → `dim_org_ventas`; `id_canal_distribucion` → `dim_org_ventas`; `id_sector` → `dim_org_ventas`; `id_punto_expedicion` → `dim_punto_expedicion`; `id_ruta` → `dim_ruta`; `id_transportista` → `dim_proveedor`; `id_agente` → `dim_proveedor`.
Se relaciona con: `dim_cliente`, `dim_material`, `dim_org_ventas`, `dim_proveedor`, `dim_punto_expedicion`, `dim_ruta`, `dim_tiempo`.

Columnas:
- `cat_origen`: Tipo de fila. ENTREGA = posición de entrega con peso; COSTE = reparto de un coste de transporte a una posición de entrega. Origen: BW ODS_TRAN y 2LIS_08TRFKP.
- `id_entrega`: Entrega. Origen: SAP LIKP.VBELN y VFKN.REBEL (BW 0DELIV_NUMB).
- `id_posicion_entrega`: Posición de la entrega. Origen: SAP LIPS.POSNR y VFKN.REPOS.
- `id_documento_coste`: Documento de costes de transporte. Vacío en filas ENTREGA. Origen: SAP VFKP.FKNUM.
- `id_posicion_coste`: Posición del documento de costes. Vacía en filas ENTREGA. Origen: SAP VFKP.FKPOS.
- `ref_linea_reparto`: Línea de reparto. Línea del reparto del coste a la entrega; vacía en filas ENTREGA. Origen: SAP VFKN.LFNKN.
- `dte_fecha`: Fecha. Salida de mercancías planificada de la entrega. Cruza con dim_tiempo. Origen: SAP LIKP.WADAT (BW 0GI_DATE).
- `id_material`: Material Clave. Material de la posición de entrega; texto en dim_material. Origen: SAP LIPS.MATNR (BW 0MATERIAL).
- `id_cliente_destinatario`: Cliente destinatario Clave. Destinatario de la mercancía; texto en dim_cliente. Origen: SAP LIKP.KUNNR (BW 0SHIP_TO).
- `id_cliente_solicitante`: Cliente solicitante Clave. Texto en dim_cliente y dim_cliente_area_ventas. Origen: SAP LIKP.KUNAG (BW 0CUST_SALES).
- `id_organizacion_ventas`: Organización de ventas Clave. Texto en dim_org_ventas. Origen: SAP LIKP.VKORG (BW 0SALESORG).
- `id_canal_distribucion`: Canal de distribución Clave. En filas COSTE, el de la primera posición de la entrega, como BW. Texto en dim_org_ventas. Origen: SAP LIPS.VTWEG (BW 0DISTR_CHAN).
- `id_sector`: Sector Clave. En filas COSTE, el de la primera posición de la entrega, como BW. Texto en dim_org_ventas. Origen: SAP LIPS.SPART (BW 0DIVISION).
- `ref_clase_entrega`: Clase de entrega. Origen: SAP LIKP.LFART (BW 0DEL_TYPE).
- `ref_categoria_documento`: Categoría del documento. J entrega, T devolución. Origen: SAP LIKP.VBTYP (BW 0DOC_CATEG).
- `id_punto_expedicion`: Punto de expedición Clave. Texto en dim_punto_expedicion. Origen: SAP LIKP.VSTEL (BW 0SHIP_POINT).
- `id_ruta`: Ruta Clave. Texto en dim_ruta. Origen: SAP LIKP.ROUTE (BW 0ROUTE).
- `ref_punto_expedicion_ruta`: Punto de expedición y ruta. Punto de expedición + ruta en un solo campo. Origen: rutina de BW (CP_ROUTE).
- `ref_tipo_distribucion`: Tipo de distribución. DI directa u OL operador logístico, según el punto de expedición y la ruta; vacío si la ruta no lo tiene. KH lo mantenía a mano en BW (no existe en SAP). Origen: fichero bw_pcp_route.csv (BW CP_ROUTE__CTIP_DIS).
- `ref_entrega_posicion`: Entrega y posición. Entrega + posición en un solo campo. Origen: rutina de BW (CENTR_POS).
- `id_transportista`: Transportista Clave. Transportista del transporte; en filas ENTREGA, el del último transporte de la entrega. Texto en dim_proveedor. Origen: SAP VTTK.TDLNR (BW 0FORWAGENT).
- `ref_clase_transporte`: Clase de transporte. Origen: SAP VTTK.SHTYP (BW 0SHTYP).
- `ref_tipo_posicion_coste`: Tipo de posición de coste. Tras la reclasificación de KH: Z001 pasa a Y001, Y002 o Y003 según el punto de salida de la etapa. Origen: user exit de KH sobre SAP VFKP.FKPTY (BW 0FCITEMTYP).
- `ref_tipo_posicion_coste_sap`: Tipo de posición de coste en SAP. Antes de la reclasificación de KH. Origen: SAP VFKP.FKPTY.
- `ref_interlocutor`: Función de interlocutor. Y000 → TR; Y001, Y002 e Y003 → OP; Z001 según la etapa (reclasificación de KH). Origen: SAP VFKP.PARVW (BW 0FCPARTNER).
- `ref_tipo_coste`: Tipo de coste. A = cabecera de transporte, B = tramo de transporte. Origen: SAP VFKP.KOSTY (BW CKOSTY).
- `id_agente`: Agente Clave. Agente de servicios de la posición de coste; texto en dim_proveedor. Origen: SAP VFKP.TDLNR (BW CAGENTETR).
- `ref_punto_salida`: Punto de salida. Punto de salida de la etapa; solo costes por etapa. Origen: SAP VTTS.KNOTA (BW 0DEPPOINT).
- `ref_punto_destino`: Punto de destino. Punto de destino de la etapa; solo costes por etapa. Origen: SAP VTTS.KNOTZ (BW 0DESTPOINT).
- `qty_peso_bruto_kg`: Peso bruto en kilos. Devoluciones en negativo; solo filas ENTREGA. Origen: SAP LIPS.BRGEW convertido a KG (BW 0GRS_WGT_DL).
- `num_posiciones_entrega`: Posiciones de entrega. 1 por posición de entrega (no cuenta los repartos de lote); solo filas ENTREGA. Origen: BW 0NO_DEL_IT.
- `amt_coste`: Coste de transporte. Coste repartido a la posición de entrega; solo filas COSTE. Origen: SAP VFKN.NETWR (BW 0FCNETVALUE).
- `ref_moneda`: Moneda. Moneda del coste. Origen: SAP VFKP.WAERS (BW 0FCDOCCRNCY).
- `num_costes`: Número de costes. 1 por fila de coste (en BW se cuentan además las anulaciones). Origen: BW RCONTAD.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## Vistas de cubo (una por cubo de BW)

- `vw_cubo_zcar_c01`: Cubo ZCAR_C01 de BW (provisión e imputación de cargos) = fct_cargos.
- `vw_cubo_zbokcopa`: Cubo ZBOKCOPA de BW (cuenta de resultados: CO-PA, packs y ventas estimadas) = vw_fct_copa (fct_copa + importes calculados de las queries).
- `vw_cubo_zcopacar`: Multicubo ZCOPACAR de BW (COPA + Cargos) = ZBOKCOPA (vw_fct_copa) + ZCAR_C01.
- `vw_cubo_isdancom`: Multicubo ISDANCOM de BW (Análisis Comercial) = ISDCOMERC + líneas de CO-PA de ZBOKCOPA (en BW ZKCOPA02, no replicado; ZKCOPA_HT vacío en BW).
- `vw_cubo_isdan_sf`: Multicubo ISDAN_SF de BW (Análisis Comercial SF) = ISDCOMERC + líneas de CO-PA de ZBOKCOPA, como ISDANCOM.
- `vw_cubo_comerc_d`: Cubo COMERC_D de BW (comercial diario) = fotos diarias de fct_pedidos_sd (3 últimos días).
- `vw_cubo_issegped`: Multicubo ISSEGPED de BW (seguimiento de pedidos) = COMERC_D.
- `vw_cubo_zmscopa`: Multicubo ZMSCOPA de BW (MC cuenta de resultados) = ZBOKCOPA (vw_fct_copa) + DSO ZDSBCOPA (altas de plan cargadas a mano, solo unidades: con botellas y marcas de material restringido).
- `vw_cubo_zfact_sd`: Cubo ZFACT_SD de BW (posiciones de factura, 2LIS_13_VDITM) = fct_facturas_sd.
- `vw_cubo_zci_mc01`: Multicubo ZCI_MC01 de BW (Controlling Industrial) = ISDCOMERC + líneas de CO-PA de ZBOKCOPA (en BW ZKCOPA02, no replicado). Falta ZKHPLMAT (planificación de materiales), pendiente de confirmar que no se usa.
- `vw_cubo_zisdcomd`: Multicubo ZISDCOMD de BW (pedidos diarios) = ISDCOMERC + ZDAYS (un día por fila como fecha de creación, de dim_tiempo).
- `vw_cubo_0cca_c11`: Cubo 0CCA_C11 de BW (centros de coste: costes y asignaciones) = fct_costes_co solo centros de coste y clases de actividad.
- `vw_cubo_0coom_c02`: Cubo 0COOM_C02 de BW (CO-OM: centros de coste + órdenes) = fct_costes_co. Plan y compromisos de órdenes solo en tipo de moneda 10 en BW (ref_solo_moneda_sociedad_bw).
- `vw_cubo_zcoomopa`: Multicubo ZCOOMOPA de BW (costes, órdenes e imputaciones) = 0COOM_C02. Su otra parte, el InfoSet ZIFCOPA, no aporta ninguna métrica.
- `vw_cubo_zcoompa2`: Multicubo ZCOOMPA2 de BW (CO: órdenes e imputaciones) = 0COOM_C02. Su otra parte, ZCOIMOR, no aporta ninguna métrica.
- `vw_cubo_0figl_c01`: Cubo 0FIGL_C01 de BW (libro mayor: debe, haber y saldo acumulado por cuenta y periodo) = fct_libro_mayor. En BW parado desde 2020; aquí con los datos de SAP.
- `vw_cubo_mcomp`: Multicubo MCOMP de BW (compras de componentes) = partidas de compras con pedido (ZFIGL_O2, de fct_libro_mayor) + coste real por componente (0COPC_C07, de fct_costes_producto). Sin el presupuesto de compras (PRESCOM): fue una prueba y no se usa.
- `vw_cubo_zmcanpr`: Multicubo ZMCANPR de BW (análisis de precios de material) = entradas del ledger por componente (ZDSOANPR) + desglose del precio por componente (ZMATCOST), de fct_precios_material. Cada parte tiene sus propias medidas.
- `vw_cubo_0figl_vc1`: Cubo virtual 0FIGL_VC1 de BW (libro mayor: balance y PyG) = fct_libro_mayor con valor stock (= saldo acumulado, como BW en KH) y posición de la estructura de balance KH02. Las cuentas con posición según saldo van a la de saldo deudor o acreedor (en BW quedan sin posición).
- `vw_cubo_zbw_afko`: Cubo ZBW_AFKO de BW (producción diaria: órdenes de fabricación + previsionales del escenario 000, una fila por orden) = fct_produccion. Atributos de la orden en dim_orden_produccion.
- `vw_cubo_zbw_resb`: Cubo ZBW_RESB de BW (reservas de material) = fct_reservas_pp. En BW está inflado (cargas completas del año sumadas ~6 veces al día); aquí, RESB tal cual.
- `vw_cubo_zbwrespbi`: Cubo ZBWRESPBI de BW (reservas para Power BI) = reservas (fct_reservas_pp; en BW, DSO ZDSORESB) + cantidad entregada y base de cada orden (fct_produccion), con el material de la orden como material causante.
- `vw_cubo_mp_ckpi`: Multicubo MP_CKPI de BW (KPI de compras) = por material, centro, año y mes del pedido: cantidad entregada (fct_compras) y precio periódico de cada mes (ZMMPREC de fct_costes_producto), con el valor de lo entregado en el año a cada precio mensual. Sin los errores de BW.
- `vw_cubo_0ic_c03`: Cubo 0IC_C03 de BW (stock y movimientos de material) = fct_inventario: entradas y salidas por día (ref_tipo_fila MOVIMIENTOS) y stock y valor al cierre de cada mes (STOCK_CIERRE_MES). La categoría U (traslados sin valor) no es un stock aparte: el stock la incluye. Sin los errores de BW (stock inflado por la carga histórica de 2021, documentos duplicados y perdidos).
- `vw_cubo_zcundpro`: Cubo ZCUNDPRO de BW (unidades producidas y tiempos por orden) = fct_confirmaciones_pp: filas ORDEN (0FLAG C) y ENTRADA (0FLAG P), no sumarlas juntas. En BW parado desde el 22-08-2023; aquí todos los años. Tiempos en horas y teórico de preparación corregido.
- `vw_cubo_gtrans`: Cubo GTRANS de BW (gastos de transporte: pesos y costes por posición de entrega) = fct_transporte. Filas ENTREGA (peso, posiciones) y COSTE (importe); coste y peso en filas distintas.
- `vw_cubo_zmm_isi`: Cubo ZMM_ISI de BW (materiales peligrosos: toneladas por día, material y almacén ESME/WM01, por categoría APQ / Seveso / irritantes) = fct_materiales_peligrosos: una foto por día de la tabla ZMM_ISI del ERP, como BW (histórico de BW desde el 20-10-2022). Es un stock: no sumar días.
- `vw_cubo_zmm_isibi`: Cubo ZMM_ISIBI de BW (materiales peligrosos para Power BI) = fct_materiales_peligrosos con las categorías en filas (ref_categoria = ZTEXT_ISI), sumado por material entre almacenes (en el ERP el segundo almacén pisa al primero: corregido). En BW empieza en 2023; aquí desde el 20-10-2022. Es un stock: no sumar días.
- `vw_cubo_zlistmat`: Cubo ZLISTMAT de BW (lista de materiales logística: EAN, medidas, pesos, palet y tarifas por material; tabla Z ZMM_LISTA_MAT) = dim_material_logistica. No es la lista de materiales de fabricación.
- `vw_cubo_zmatincr`: Cubo ZMATINCR de BW (% de incremento de precio por tipo de cuenta y producto en texto; tabla Z ZTMAT_INCREMENT) = fct_incremento_precios_producto. No cruza con dimensiones.
- `vw_cubo_zprodper`: CompositeProvider ZCP_ZPRODPER de BW (producción semanal por periodo; query ZPRODPER_Q01) = DSO ZPRODPER = fct_produccion_semanal_periodo: tabla Z ZPRODPERIOD repartida en semanas ISO con el calendario de fábrica KH.
- `vw_cubo_zkh_eanh`: DSO ZKH_EANH de BW (histórico de EAN; query MM_EAN_Q001) = fct_historico_ean con la forma de BW: una fila por EAN con FLAG X (EAN nuevo de un cambio o EAN actual del maestro) o FLAG vacío (EAN anterior de un cambio; en BW, por un descuido, sale el nuevo), más el grupo de artículos.
- `vw_cubo_z_deudor`: DSO Z_DEUDOR de BW (deudores e impagados; query ZFI_IMP_Q002) = fct_partidas_deudores con las clases de documento de la InfoSet KH_DEUDORES (RF, CC, RP, RD, AB, DF, RC, RA), días desde el vencimiento y tramo de antigüedad (MIN = no vencido, 030, 060, 090, 120, MAX = más de 120 o sin vencimiento) calculados con la fecha de hoy; al pagador 0000001512 se le suman 30 días, como en BW.
- `vw_cubo_zprodplanif`: Cubo ZPRODPLANIF de BW (evolución de stocks; query DS_EVSTOCK_001) = lista de necesidades MRP recalculada (ZMD04: fct_necesidades_mrp, foto del día) + inventario (0IC_C03: fct_inventario) + producción diaria (ZBW_AFKO: fct_produccion). Cada parte tiene sus propias medidas.
