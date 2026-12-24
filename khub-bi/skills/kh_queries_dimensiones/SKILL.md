---
name: kh_queries_dimensiones
description: >-
  Cada tabla dim_: clave, columnas y parejas código-texto. Cargar para saber qué columna de texto acompaña a un código.
metadata:
  category: data
  agent: null
  display-name: "Dimensiones KH"
---

# Dimensiones

> Generado a partir de la documentación del modelo (descripciones acordadas con KH, metric views y queries de BW validadas). 

Cada `dim_` se une a los hechos por su clave (la descripción de la columna de código del hecho dice «Texto en dim_…» o «Cruza con dim_…»).

Cada pareja «Código → texto» es un solo campo en la query publicada: la clave y esa columna van juntas (`text_column`). El resultado trae las dos columnas y quien lo consume elige si muestra la clave, el texto o los dos.

## dim_cargo

Tabla `gold.sap_proxy_dim_cargo`. Cargos. Cargos comerciales de la sociedad ES10 con su tipo (fijo o porcentaje). Origen: tabla Z de SAP ZCADM002 (BW ZCARGO).

Clave (una fila por): `id_cargo`.
Código → texto: `id_cargo` → `des_cargo`.

Columnas:
- `id_cargo`: Cargo Clave. Código del cargo comercial. Origen: SAP ZCADM002.CARGO (BW ZCARGO).
- `des_cargo`: Cargo Texto. Nombre del cargo comercial. Origen: SAP ZCADM002.TEXTO (BW ZCARGO).
- `typ_cargo`: Tipo de cargo. F fijo, P porcentaje, M mixto. Origen: SAP ZCADM002.FIJO_PORC (BW ZTPCARGO).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_centro

Tabla `gold.sap_proxy_dim_centro`. Centros. Centros de SAP con su país y su organización de ventas. Origen: SAP T001W (BW 0PLANT).

Clave (una fila por): `id_centro`.
Código → texto: `id_centro` → `nam_centro`; `id_pais` → `dim_pais`; `id_organizacion_ventas` → `dim_org_ventas`.
Se relaciona con: `dim_org_ventas`, `dim_pais`.

Columnas:
- `id_centro`: Centro Clave. Código del centro (ES10, PT10…). El único en vigor es ES10: no sirve para identificar países. Origen: SAP T001W.WERKS (BW 0PLANT).
- `nam_centro`: Centro Texto. Nombre del centro. Origen: SAP T001W.NAME1.
- `id_pais`: País Clave. Texto en dim_pais. Origen: SAP T001W.LAND1.
- `nam_poblacion`: Población. Población donde está el centro. Origen: SAP T001W.ORT01.
- `id_organizacion_ventas`: Organización de ventas Clave. Texto en dim_org_ventas. Origen: SAP T001W.VKORG (BW 0SALESORG).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_centro_beneficio

Tabla `gold.sap_proxy_dim_centro_beneficio`. Centros de beneficio. Una fila por sociedad CO y centro de beneficio, con los datos del último tramo de validez. Origen: SAP CEPC + textos CEPCT (BW 0PROFIT_CTR).

Clave (una fila por): `id_sociedad_co`, `id_centro_beneficio`.
Código → texto: `id_sociedad_co` → `dim_sociedad_co`; `id_centro_beneficio` → `nam_centro_beneficio`; `id_sociedad` → `dim_sociedad`.
Se relaciona con: `dim_sociedad`, `dim_sociedad_co`.

Columnas:
- `id_sociedad_co`: Sociedad CO Clave. Texto en dim_sociedad_co. Origen: SAP CEPC.KOKRS (BW 0CO_AREA).
- `id_centro_beneficio`: Centro de beneficio Clave. Código del centro de beneficio, la unidad con la que se analiza el resultado. Origen: SAP CEPC.PRCTR (BW 0PROFIT_CTR).
- `nam_centro_beneficio`: Centro de beneficio Texto. Texto largo; si está vacío, el corto. En BW está vacío. Origen: SAP CEPCT.LTEXT y KTEXT.
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP CEPC.BUKRS.
- `ref_segmento`: Segmento. Segmento de negocio al que pertenece; hoy está vacío en todos. Origen: SAP CEPC.SEGMENT.
- `nam_responsable`: Responsable. Nombre del responsable, escrito a mano en SAP (texto libre). Origen: SAP CEPC.VERAK.
- `ref_moneda`: Moneda. Moneda del centro de beneficio. Origen: SAP CEPC.WAERS.
- `ref_area_jerarquia`: Nodo de la jerarquía estándar. Nodo de la jerarquía estándar de centros de beneficio al que cuelga. Origen: SAP CEPC.KHINR.
- `dte_valido_desde`: Válido desde. Inicio de validez del último tramo. Origen: SAP CEPC.DATAB.
- `dte_valido_hasta`: Válido hasta. Fin de validez del último tramo; 31-12-9999 = vigente. Origen: SAP CEPC.DATBI.
- `ref_vigente`: Vigente. X = vigente hoy. Calculado en Databricks.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_centro_coste

Tabla `gold.sap_proxy_dim_centro_coste`. Centros de coste. Una fila por sociedad CO y centro de coste, con los datos del último tramo de validez. Origen: SAP CSKS + textos CSKT (BW 0COSTCENTER).

Clave (una fila por): `id_sociedad_co`, `id_centro_coste`.
Código → texto: `id_sociedad_co` → `dim_sociedad_co`; `id_centro_coste` → `nam_centro_coste`; `id_sociedad` → `dim_sociedad`; `id_centro_beneficio` → `dim_centro_beneficio`; `id_centro` → `dim_centro`.
Se relaciona con: `dim_centro`, `dim_centro_beneficio`, `dim_sociedad`, `dim_sociedad_co`.

Columnas:
- `id_sociedad_co`: Sociedad CO Clave. Texto en dim_sociedad_co. Origen: SAP CSKS.KOKRS (BW 0CO_AREA).
- `id_centro_coste`: Centro de coste Clave. Código del centro de coste, la unidad a la que se imputan los costes. Origen: SAP CSKS.KOSTL (BW 0COSTCENTER).
- `nam_centro_coste`: Centro de coste Texto. Texto largo; si está vacío, el corto. Origen: SAP CSKT.LTEXT y KTEXT (BW 0COSTCENTER).
- `nam_centro_coste_corto`: Centro de coste Texto corto. Nombre abreviado del centro de coste. Origen: SAP CSKT.KTEXT.
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP CSKS.BUKRS (BW 0COMP_CODE).
- `ref_division`: División Clave. División del centro de coste; hoy solo 0001 o vacío. Origen: SAP CSKS.GSBER (BW 0BUS_AREA).
- `id_centro_beneficio`: Centro de beneficio Clave. Texto en dim_centro_beneficio. Origen: SAP CSKS.PRCTR (BW 0PROFIT_CTR).
- `ref_moneda`: Moneda. Moneda del centro de coste. Origen: SAP CSKS.WAERS (BW 0OBJ_CURR).
- `nam_responsable`: Responsable. Nombre del responsable, escrito a mano en SAP (texto libre: a veces un nombre, a veces un usuario). Origen: SAP CSKS.VERAK (BW 0RESP_PERS).
- `ref_usuario_responsable`: Usuario responsable. Usuario de SAP del responsable. Origen: SAP CSKS.VERAK_USER (BW 0RESP_USER).
- `cat_centro_coste`: Clase de centro de coste. No está en BW. Origen: SAP CSKS.KOSAR.
- `id_centro`: Centro Clave. Texto en dim_centro. No está en BW. Origen: SAP CSKS.WERKS.
- `ref_departamento`: Departamento. No está en BW. Origen: SAP CSKS.ABTEI.
- `ref_area_jerarquia`: Nodo de la jerarquía estándar. No está en BW. Origen: SAP CSKS.KHINR.
- `dte_valido_desde`: Válido desde. Inicio de validez del último tramo. Origen: SAP CSKS.DATAB.
- `dte_valido_hasta`: Válido hasta. Fin de validez del último tramo; 31-12-9999 = vigente. Origen: SAP CSKS.DATBI.
- `ref_vigente`: Vigente. X = vigente hoy (último tramo hasta el 31-12-9999). Calculado en Databricks.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_clase_coste

Tabla `gold.sap_proxy_dim_clase_coste`. Clases de coste. Una fila por sociedad CO y clase de coste. Origen: SAP CSKB + textos CSKU (BW 0COSTELMNT).

Clave (una fila por): `id_sociedad_co`, `id_clase_coste`.
Código → texto: `id_sociedad_co` → `dim_sociedad_co`; `id_clase_coste` → `des_clase_coste`; `ref_plan_cuentas` → `dim_cuenta`.
Se relaciona con: `dim_cuenta`, `dim_sociedad_co`.

Columnas:
- `id_sociedad_co`: Sociedad CO Clave. Texto en dim_sociedad_co. Origen: SAP CSKB.KOKRS (BW 0CO_AREA).
- `id_clase_coste`: Clase de coste Clave. Código de la clase de coste, el concepto con el que se clasifican costes e ingresos en controlling. Origen: SAP CSKB.KSTAR (BW 0COSTELMNT).
- `des_clase_coste`: Clase de coste Texto. Texto largo; si está vacío, el corto. Origen: SAP CSKU.LTEXT y KTEXT.
- `des_clase_coste_corta`: Clase de coste Texto corto. Nombre abreviado de la clase de coste. Origen: SAP CSKU.KTEXT.
- `cat_clase_coste`: Categoría de clase de coste. 01 primaria, 11 ingresos, 31 a 43 secundarias. Origen: SAP CSKB.KATYP (BW 0CSTELMNTYP).
- `ref_plan_cuentas`: Plan de cuentas Clave. Plan de cuentas de la sociedad CO; cruza con dim_cuenta. Origen: SAP TKA01.KTOPL.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_cliente

Tabla `gold.sap_proxy_dim_cliente`. Clientes. Datos generales del cliente, una fila por cliente. Los hechos cruzan una vez por rol (cliente, destinatario, solicitante, pagador, receptor de factura, deudor). Los datos por área de ventas están en dim_cliente_area_ventas. Origen: SAP KNA1 (BW 0CUSTOMER).

Clave (una fila por): `id_cliente`.
Código → texto: `id_cliente` → `nam_cliente`; `id_pais` → `dim_pais`.
Se relaciona con: `dim_pais`.

Columnas:
- `id_cliente`: Cliente Clave. Cruza con todos los roles de cliente de los hechos. Origen: SAP KNA1.KUNNR (BW 0CUSTOMER).
- `nam_cliente`: Cliente Texto. Nombre del cliente. Origen: SAP KNA1.NAME1.
- `id_pais`: País Clave. Texto en dim_pais. Origen: SAP KNA1.LAND1 (BW 0COUNTRY).
- `ref_region`: Región. Región o provincia del cliente. Origen: SAP KNA1.REGIO (BW 0REGION).
- `ref_codigo_postal`: Código postal. Código postal del cliente. Origen: SAP KNA1.PSTLZ (BW 0POSTAL_CD).
- `nam_poblacion`: Población. Población del cliente. Origen: SAP KNA1.ORT01.
- `ref_clave_ramo`: Ramo. Ramo o sector de actividad del cliente (Z1, Z11…). Origen: SAP KNA1.BRSCH (BW 0INDUSTRY).
- `ref_canal_vta`: Canal de venta. Canal de venta del cliente (Z0 a Z9). Origen: SAP KNA1.BRAN1 (BW 0IND_CODE_1).
- `ref_asignacion_jerarquia`: Nivel cliente en jerarquía. Nivel del cliente en la jerarquía estándar de clientes (00 a 03). Nivel 01=Cadena, Nivel 02 = Grupo, nivel 03 = Cliente. Origen: SAP KNA1.HZUOR (BW ZHZUOR).
- `ref_atributo_5`: Relevancia presupuesto. Atributo libre del cliente; X o vacío. Origen: SAP KNA1.KATR5 (BW ZKATR5).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_cliente_area_ventas

Tabla `gold.sap_proxy_dim_cliente_area_ventas`. Clientes por área de ventas. Una fila por cliente, organización de ventas, canal y sector, con la jerarquía de clientes A, la jerarquía plan y los campos Z de BW. Los datos generales están en dim_cliente. Origen: SAP KNVV + jerarquía KNVH (BW 0CUST_SALES).

Clave (una fila por): `id_cliente`, `id_organizacion_ventas`, `id_canal_distribucion`, `id_sector`.
Código → texto: `id_cliente` → `dim_cliente`; `id_organizacion_ventas` → `dim_org_ventas`; `id_canal_distribucion` → `dim_org_ventas`; `id_sector` → `dim_org_ventas`; `id_oficina_ventas` → `des_oficina_ventas`; `id_grupo_vendedores` → `des_grupo_vendedores`; `gru_clientes` → `des_grupo_clientes`; `id_centro_suministrador` → `dim_centro`.
Se relaciona con: `dim_centro`, `dim_cliente`, `dim_org_ventas`.

Columnas:
- `id_cliente`: Cliente Clave. Cruza con dim_cliente para los datos generales. Origen: SAP KNVV.KUNNR.
- `id_organizacion_ventas`: Organización de ventas Clave. Texto en dim_org_ventas. Origen: SAP KNVV.VKORG (BW 0SALESORG).
- `id_canal_distribucion`: Canal de distribución Clave. Texto en dim_org_ventas. Origen: SAP KNVV.VTWEG (BW 0DISTR_CHAN).
- `id_sector`: Sector Clave. Texto en dim_org_ventas. Origen: SAP KNVV.SPART (BW 0DIVISION).
- `id_cliente_superior`: Cliente superior Clave. Padre directo en la jerarquía de clientes A vigente. Origen: SAP KNVH.HKUNNR.
- `id_oficina_ventas`: Oficina de ventas Clave. Texto en des_oficina_ventas. Origen: SAP KNVV.VKBUR (BW 0SALES_OFF).
- `id_grupo_vendedores`: Grupo de vendedores Clave. Texto en des_grupo_vendedores. Origen: SAP KNVV.VKGRP (BW 0SALES_GRP).
- `gru_clientes`: Grupo de clientes Clave. Texto en des_grupo_clientes. Origen: SAP KNVV.KDGRP (BW 0CUST_GROUP).
- `cat_clientes_analisis_abc`: Clasificación ABC del cliente. Clasificación ABC del cliente según su importancia. Origen: SAP KNVV.KLABC (BW 0CUST_CLA).
- `ref_zona_ventas`: Zona de ventas. Zona de ventas a la que pertenece el cliente (Z1, Z2, CENTRE…). Origen: SAP KNVV.BZIRK.
- `gru_precio_cliente`: Grupo de precios del cliente. Grupo de precios del cliente; se usa para asignar condiciones de precio. Origen: SAP KNVV.KONDA.
- `typ_lista_precios`: Tipo de lista de precios. Lista de precios que se aplica al cliente. Origen: SAP KNVV.PLTYP.
- `ref_moneda`: Moneda. Moneda del cliente en el área de ventas. Origen: SAP KNVV.WAERS.
- `gru_clientes_1`: Vía de transporte. Grupo libre del cliente; en KH vale AIR = Aéreo, SEA = Marítimo o TIR = Terrestre. Origen: SAP KNVV.KVGR1.
- `gru_clientes_2`: Requiere texto. Requiere texto = X o Sin texto asociado = vacío. Origen: SAP KNVV.KVGR2.
- `gru_clientes_3`: Grupo de clientes 3. Grupo libre del cliente; X o vacío (Si/No). Origen: SAP KNVV.KVGR3
- `gru_clientes_4`: Grupo de clientes 4. Grupo libre del cliente; X o vacío (Si/No). Origen: SAP KNVV.KVGR4.
- `gru_clientes_5`: Scrap comercial. En KH vale NO = sin scrap comercial; vacío = con scrap comercial. Origen: SAP KNVV.KVGR5.
- `ref_condiciones_expedicion`: Condiciones de expedición. Forma de envío habitual del cliente. Origen: SAP KNVV.VSBED.
- `id_centro_suministrador`: Centro suministrador Clave. Texto en dim_centro. Origen: SAP KNVV.VWERK.
- `ref_incoterms`: Incoterms. Condiciones de entrega pactadas con el cliente (quién paga el transporte y el seguro). Origen: SAP KNVV.INCO1.
- `ref_incoterms_parte_2`: Incoterms parte 2. Lugar de los incoterms. Origen: SAP KNVV.INCO2.
- `ref_condiciones_pago`: Condiciones de pago. Plazo y forma de pago del cliente. Origen: SAP KNVV.ZTERM.
- `gru_imputacion_cliente`: Grupo de imputación del cliente. Grupo que determina las cuentas contables en las que se registran las ventas del cliente. Origen: SAP KNVV.KTGRD.
- `ref_bloqueo_pedido_area_ventas`: Bloqueo de pedidos. Bloqueo de pedidos en el área de ventas. Origen: SAP KNVV.AUFSD.
- `ref_bloqueo_entrega_area_ventas`: Bloqueo de entregas. Bloqueo de entregas en el área de ventas. Origen: SAP KNVV.LIFSD.
- `ref_bloqueo_factura_area_ventas`: Bloqueo de facturas. Bloqueo de facturación en el área de ventas. Origen: SAP KNVV.FAKSD.
- `ref_petic_borrado_area_ventas`: Petición de borrado. Cliente marcado para borrar en el área de ventas. Origen: SAP KNVV.LOEVM.
- `aud_dte_creacion`: Fecha de creación. Alta del cliente en el área de ventas. Origen: SAP KNVV.ERDAT.
- `aud_usr_creacion`: Creado por. Usuario que dio de alta el cliente en el área de ventas. Origen: SAP KNVV.ERNAM.
- `gru_estadistica_cliente`: Grupo de estadística del cliente. Grupo que indica si el cliente se tiene en cuenta en las estadísticas de ventas. Origen: SAP KNVV.VERSG.
- `ref_esquema_cliente`: Esquema de cálculo del cliente. Esquema de cálculo de precios que se aplica al cliente. Origen: SAP KNVV.KALKS.
- `rat_probabilidad_pedido`: Probabilidad de pedido. Probabilidad de que una oferta acabe en pedido. En %. Origen: SAP KNVV.AWAHR.
- `qty_maximo_entregas_parciales`: Máximo de entregas parciales. Número máximo de entregas parciales permitidas por posición. Origen: SAP KNVV.ANTLF.
- `ref_entrega_parcial_pos`: Entrega parcial por posición. Si se permiten entregas parciales de una posición y cómo. Origen: SAP KNVV.KZTLF.
- `ref_agrupamiento_pedidos`: Agrupación de pedidos. Indicador para agrupar pedidos en una entrega. Origen: SAP KNVV.KZAZU.
- `ref_prioridad_entrega`: Prioridad de entrega. Prioridad del cliente al repartir el stock entre pedidos. Origen: SAP KNVV.LPRIO.
- `ref_cuenta_deudor`: Cuenta en el cliente. Nuestro número de cuenta en el cliente. Origen: SAP KNVV.EIKTO.
- `ref_rappel`: Rappel. Indicador de cliente con rappel. Origen: SAP KNVV.BOKRE.
- `dte_indice_rappel`: Fecha índice de rappel. Fecha que se usa para calcular el rappel del cliente. Origen: SAP KNVV.BOIDT.
- `ref_determinacion_precio`: Determinación de precios. Indicador de redeterminación de precios. Origen: SAP KNVV.PRFRE.
- `des_oficina_ventas`: Oficina de ventas Texto. Nombre de la oficina de ventas. Origen: SAP TVKBT.BEZEI (BW 0SALES_OFF).
- `des_grupo_vendedores`: Grupo de vendedores Texto. Nombre del grupo de vendedores. En nacional es el nombre del vendedor; en exportación es el país. No hay otra dimensión de país: para listar solo países, filtra el segmento a exportación (`des_segmento`). Origen: SAP TVGRT.BEZEI (BW 0SALES_GRP).
- `des_grupo_clientes`: Grupo de clientes Texto. En castellano. Origen: SAP T151T.KTEXT (BW 0CUST_GROUP).
- `id_cliente_nivel_1`: Cliente nivel 1 Clave. Raíz de la jerarquía de clientes A. Origen: jerarquía SAP KNVH, regla de BW (ZCUSTLV1).
- `id_cliente_nivel_2`: Cliente nivel 2 Clave. Nivel 2 de la jerarquía de clientes A. Origen: jerarquía SAP KNVH, regla de BW (ZCUSTLV2).
- `id_cliente_nivel_3`: Cliente nivel 3 Clave. Nivel 3 de la jerarquía de clientes A. Origen: jerarquía SAP KNVH, regla de BW (ZCUSTLV3).
- `id_cliente_plan_padre`: Padre en la jerarquía plan. Cliente del que cuelga; vacío si cuelga de la raíz o no está en la jerarquía. Origen: jerarquía JERARQUIA PLAN de 0CUST_SALES en BW (manual, la mantiene KH).
- `id_cliente_plan_nivel_1`: Jerarquía plan nivel 1 Clave. Agrupación (primer nivel bajo la raíz); da poca información por sí sola. Vacío si el cliente no está en la jerarquía plan. Origen: JERARQUIA PLAN de BW.
- `nam_cliente_plan_nivel_1`: Jerarquía plan nivel 1 Texto. Origen: KNA1.NAME1.
- `id_cliente_plan_nivel_2`: Jerarquía plan nivel 2 Clave. Si la rama es corta, puede ser el propio cliente. Origen: JERARQUIA PLAN de BW.
- `nam_cliente_plan_nivel_2`: Jerarquía plan nivel 2 Texto. Origen: KNA1.NAME1.
- `id_cliente_plan_nivel_3`: Jerarquía plan nivel 3 Clave. Si la rama es corta, puede ser el propio cliente. El nivel 4 (máximo) es el propio cliente, `id_cliente`. Origen: JERARQUIA PLAN de BW.
- `nam_cliente_plan_nivel_3`: Jerarquía plan nivel 3 Texto. Origen: KNA1.NAME1.
- `ref_titulo`: Central de compras. Según el nivel 1 de la jerarquía de clientes. Origen: regla de BW (ZTITULO).
- `id_canal_cliente`: Canal de cliente Clave. Del fichero manual de BW; vacío si el cliente no está, como en BW. Origen: fichero bw_pcust_sales.csv (BW ZCANAL).
- `ref_clasificacion_fiscal`: Clasificación fiscal. País ES, impuesto ZMWS. Origen: SAP KNVI.TAXKD (BW ZZTAXKD).
- `num_dso`: DSO. Días de cobro del último periodo; si no hay, el del nivel superior o la central. El nivel 2 hereda de la central (corregido respecto a BW). Origen: SAP ZTFI_DSO_HIST.ZZDSO (BW ZZDSO).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_componente_coste

Tabla `gold.sap_proxy_dim_componente_coste`. Componentes de coste. Componentes de la estructura de costes de KH con sus grupos. Origen: SAP TCKH3 + textos TCKH1 (BW 0COSTCOMP).

Clave (una fila por): `ref_estructura_componentes`, `id_componente_coste`.
Código → texto: `id_componente_coste` → `des_componente_coste`.

Columnas:
- `ref_estructura_componentes`: Estructura de componentes de coste. KH, 01. Origen: SAP TCKH3.ELEHK (BW 0CCOMPSTRUC).
- `id_componente_coste`: Componente de coste Clave. Código del componente de coste (materia prima, envase, mano de obra…) en que se desglosa el coste de un producto. Origen: SAP TCKH3.ELEMT (BW 0COSTCOMP).
- `des_componente_coste`: Componente de coste Texto. Nombre del componente de coste. Origen: SAP TCKH1.TXELE.
- `gru_componentes_1`: Grupo de componentes 1. Primera agrupación de componentes para informes de costes. Origen: SAP TCKH3.EGRUP (BW 0CCOMPGRP_1).
- `gru_componentes_2`: Grupo de componentes 2. Segunda agrupación de componentes para informes de costes. Origen: SAP TCKH3.EGRUP_2 (BW 0CCOMPGRP_2).
- `ref_coste_fijo_variable`: Coste total o fijo. Indicador de componente para coste total o fijo. No está en BW. Origen: SAP TCKH3.EL_HV.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_cuenta

Tabla `gold.sap_proxy_dim_cuenta`. Cuentas de mayor. Cuentas del plan de cuentas PCKH con sus textos e indicadores de balance y de resultados. Origen: SAP SKA1 + textos SKAT (BW 0GL_ACCOUNT).

Clave (una fila por): `ref_plan_cuentas`, `id_cuenta`.
Código → texto: `id_cuenta` → `des_cuenta`.

Columnas:
- `ref_plan_cuentas`: Plan de cuentas Clave. PCKH = KH. Origen: SAP SKA1.KTOPL (BW 0CHRT_ACCTS).
- `id_cuenta`: Cuenta de mayor Clave. Número de la cuenta contable. Origen: SAP SKA1.SAKNR (BW 0GL_ACCOUNT).
- `des_cuenta`: Cuenta de mayor Texto. Texto largo. Origen: SAP SKAT.TXT50.
- `des_cuenta_corta`: Cuenta de mayor Texto corto. Nombre abreviado de la cuenta. Origen: SAP SKAT.TXT20.
- `ref_cuenta_balance`: Cuenta de balance. X = cuenta de balance. Origen: SAP SKA1.XBILK (BW 0BAL_FLAG).
- `ref_cuenta_pyg`: Cuenta de pérdidas y ganancias. X si tiene tipo de cuenta de resultados. Origen: SAP SKA1.GVTYP (BW 0INCST_FLAG).
- `typ_resultado`: Tipo de cuenta de resultados. No está en BW. Origen: SAP SKA1.GVTYP.
- `typ_cuenta`: Tipo de cuenta. X balance, N no operativa, P coste o ingreso primario, S coste secundario. No está en BW. Origen: SAP SKA1.GLACCOUNT_TYPE.
- `gru_cuentas`: Grupo de cuentas. No está en BW. Origen: SAP SKA1.KTOKS.
- `ref_borrada`: Marcada para borrar. X = marcada. No está en BW. Origen: SAP SKA1.XLOEV.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_lote_inspeccion

Tabla `gold.sap_proxy_dim_lote_inspeccion`. Lotes de inspección. Lotes de calidad con sus atributos, que en BW están vacíos. Origen: SAP QALS (BW 0INSP_LOT).

Clave (una fila por): `id_lote_inspeccion`.
Código → texto: `id_lote_inspeccion` → `des_lote_inspeccion`; `id_centro` → `dim_centro`; `id_proveedor` → `dim_proveedor`; `id_material` → `dim_material`; `id_orden_produccion` → `dim_orden_produccion`.
Se relaciona con: `dim_centro`, `dim_material`, `dim_orden_produccion`, `dim_proveedor`.

Columnas:
- `id_lote_inspeccion`: Lote de inspección Clave. Número del lote de inspección de calidad. Origen: SAP QALS.PRUEFLOS (BW 0INSP_LOT).
- `typ_inspeccion`: Clase de inspección. Tipo de inspección (de entrada, de fabricación, de entrega…). Origen: SAP QALS.ART (BW 0INSPTYPE).
- `ref_origen_lote`: Origen del lote. 01 entrada de mercancías, 03 fabricación, 04 entrega… Origen: SAP QALS.HERKUNFT.
- `id_centro`: Centro Clave. Texto en dim_centro. Origen: SAP QALS.WERK (BW 0PLANT).
- `ref_almacen`: Almacén. Almacén del lote. Origen: SAP QALS.LAGORTCHRG (BW 0STOR_LOC).
- `ref_organizacion_compras`: Organización de compras. Organización de compras del pedido que origina el lote. Origen: SAP QALS.EKORG (BW 0PURCH_ORG).
- `id_proveedor`: Proveedor Clave. Texto en dim_proveedor. Origen: SAP QALS.LIFNR (BW 0VENDOR).
- `id_material`: Material Clave. Material inspeccionado; texto en dim_material. Origen: SAP QALS.MATNR.
- `ref_lote_material`: Lote del material. Lote del material inspeccionado. Origen: SAP QALS.CHARG.
- `id_orden_produccion`: Orden de fabricación Clave. Orden del lote; cruza con dim_orden_produccion. Origen: SAP QALS.AUFNR.
- `dte_creacion_lote`: Fecha de creación del lote. Fecha en que se creó el lote de inspección. Origen: SAP QALS.ENSTEHDAT.
- `qty_cantidad_lote`: Cantidad del lote. En la unidad de ref_unidad. Origen: SAP QALS.LOSMENGE.
- `ref_unidad`: Unidad. Unidad de qty_cantidad_lote. Origen: SAP QALS.MENGENEINH.
- `des_lote_inspeccion`: Lote de inspección Texto. Texto descriptivo del lote de inspección. Origen: SAP QALS.KTEXTLOS.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_material

Tabla `gold.sap_proxy_dim_material`. Materiales. Maestro de materiales de KH: una fila por material, con nombre, tipo, grupo y jerarquía de producto (marca, submarca y variedad). Sin filtros: están todos los materiales de MARA, como en BW; textos en castellano. Los datos por organización de ventas están en dim_material_area_ventas y por centro en dim_material_centro. Origen: SAP MARA + textos MAKT, T023T, T134T y T179T (BW 0MATERIAL).

Clave (una fila por): `id_material`.
Código → texto: `id_material` → `des_material`; `typ_material` → `des_tipo_material`; `gru_articulos` → `des_grupo_articulos`; `id_marca` → `des_marca`; `id_submarca` → `des_submarca`; `id_variedad` → `des_variedad`; `ref_submarca_reporting` → `des_submarca_reporting`.

Columnas:
- `id_material`: Material Clave. Código de material (18 caracteres, con ceros a la izquierda). Clave de la tabla; cruza con todos los hechos que llevan material. Origen: SAP MARA.MATNR (BW 0MATERIAL).
- `des_material`: Material Texto. Nombre del material en castellano. Origen: SAP MAKT.MAKTX (idioma S).
- `typ_material`: Tipo de material Clave. FERT producto terminado, HAWA mercadería, LEER envases, ROH materia prima, HALB semielaborado, ZPR promocional, ERSA recambios… Texto en des_tipo_material. Origen: SAP MARA.MTART (BW 0MATL_TYPE).
- `gru_articulos`: Grupo de artículos Clave. Texto en des_grupo_articulos. Origen: SAP MARA.MATKL (BW 0MATL_GROUP).
- `id_jerarquia_productos`: Jerarquía de producto Clave. Jerarquía completa: marca (5 primeros caracteres) + submarca (10) + variedad (18). Origen: SAP MARA.PRDHA (BW 0PROD_HIER).
- `ref_unidad_medida_base`: Unidad de medida base. Unidad en la que se expresan las cantidades del material en los hechos. Origen: SAP MARA.MEINS (BW 0BASE_UOM).
- `id_sector`: Sector de ventas Clave. Solo informado en una parte de los materiales (10); el resto, vacío. Origen: SAP MARA.SPART (BW 0DIVISION).
- `num_articulo_europeo_codigo_upc`: Código EAN. EAN actual del material; los cambios de EAN están en fct_historico_ean. Origen: SAP MARA.EAN11 (BW 0EANUPC).
- `gru_articulos_externo`: Familia comercial. QUITAGRASAS, MULTIUSOS, QUITAMANCHAS, ANTICAL… Vacío en los materiales que no se venden. Origen: SAP MARA.EXTWG (BW 0EXTMATLGRP).
- `ref_laboratorio`: Laboratorio. Laboratorio u oficina de proyectos (clave de la oficina técnica, laboratorio o analista). En producto terminado KH guarda aquí las botellas por unidad (001, 002, 003); en otros materiales, códigos como SL, CJ o ADH. Valor tal cual; el número está en num_botellas_unidad. Origen: SAP MARA.LABOR (BW ZZ_LABOR).
- `ref_status_material`: Estado del material Clave. Estado para todos los centros (01, K0, K2, K5, K8, K9, KT). Origen: SAP MARA.MSTAE (BW ZMSTAE).
- `num_material_anterior`: Código anterior del material. Codificación antigua. Origen: SAP MARA.BISMT (BW ZMATANT).
- `ref_ramo`: Ramo. Casi todos los materiales tienen K; sin uso en informes. Origen: SAP MARA.MBRSH (BW 0IND_SECTOR).
- `ref_formato_din`: Formato DIN. Unidades por caja. BW lo rellena con ceros a 4 posiciones (12 → 0012); aquí va sin ceros. Origen: SAP MARA.FORMT (BW ZFORMATO).
- `des_denominacion_estandar`: Denominación estándar. Denominación normalizada del material en SAP. Origen: SAP MARA.NORMT (BW 0STD_DESCR).
- `qty_peso_bruto`: Peso bruto. Peso de una unidad base, en la unidad de ref_unidad_peso. Origen: SAP MARA.BRGEW.
- `qty_peso_neto`: Peso neto. Peso de una unidad base, en la unidad de ref_unidad_peso. Origen: SAP MARA.NTGEW.
- `ref_unidad_peso`: Unidad de peso. Unidad de qty_peso_bruto y qty_peso_neto. Origen: SAP MARA.GEWEI.
- `qty_volumen`: Volumen. Volumen de una unidad base en la unidad de ref_unidad_volumen (ML, CCM, CDM, HL…), sin convertir. Para litros, usar qty_volumen_litros. Origen: SAP MARA.VOLUM.
- `ref_unidad_volumen`: Unidad de volumen. Unidad de qty_volumen. Origen: SAP MARA.VOLEH.
- `aud_dte_creacion`: Fecha de alta. Alta del material en SAP. Origen: SAP MARA.ERSDA.
- `ref_unidad_medida_pedido`: Unidad de medida de pedido. Unidad de los pedidos de compra. Origen: SAP MARA.BSTME.
- `des_tamano_dimension`: Tamaño o dimensiones. Campo de texto libre. Origen: SAP MARA.GROES.
- `des_materia`: Material básico. Campo de texto libre. Origen: SAP MARA.WRKST.
- `ref_unidad_dimension`: Unidad de dimensiones. Unidad de longitud de las dimensiones (MM, CM). Origen: SAP MARA.MEABM.
- `id_marca`: Marca Clave. 5 primeros caracteres de la jerarquía de producto. Texto en des_marca. Origen: SAP MARA.PRDHA, regla de BW (YCOPAPH1).
- `id_submarca`: Submarca Clave. 10 primeros caracteres de la jerarquía. Si el material solo tiene marca, vale la marca (como en BW). Texto en des_submarca. Origen: SAP MARA.PRDHA, regla de BW (YCOPAPH2).
- `id_variedad`: Variedad Clave. Jerarquía completa. Si es más corta, vale la submarca o la marca (como en BW). Texto en des_variedad. Origen: SAP MARA.PRDHA, regla de BW (YCOPAPH3).
- `qty_volumen_litros`: Volumen en litros. Volumen de una unidad base en litros, calculado en Databricks desde qty_volumen y su unidad (ML y CCM ÷ 1000, L y CDM × 1, HL × 100, M3 × 1000). Origen: SAP MARA.VOLUM y VOLEH.
- `des_grupo_articulos`: Grupo de artículos Texto. En castellano. Origen: SAP T023T.WGBEZ.
- `des_tipo_material`: Tipo de material Texto. En castellano (por ejemplo, «KH: Producto terminado»). Origen: SAP T134T.MTBEZ.
- `des_marca`: Marca Texto. Nombre de la marca. Origen: SAP T179T.VTEXT del código id_marca (BW YCOPAPH1).
- `des_submarca`: Submarca Texto. Nombre de la submarca. Origen: SAP T179T.VTEXT del código id_submarca (BW YCOPAPH2).
- `des_variedad`: Variedad Texto. Nombre de la variedad. Origen: SAP T179T.VTEXT del código id_variedad (BW YCOPAPH3).
- `ref_submarca_reporting`: Presubmarca Clave. Submarca con la que se agrupa en los informes: 12 variedades se agrupan como ESSENTIALS; el resto, la propia variedad. Origen: tabla ZPR_SUBMARCA de BW (fichero que mantiene KH), BW PYCOPAPH2.
- `des_submarca_reporting`: Presubmarca Texto. ESSENTIALS o el texto de la variedad. Origen: ZPR_SUBMARCA y SAP T179T.
- `num_botellas_unidad`: Botellas por unidad. ref_laboratorio en número (002 → 2); vacío si no es un número. Botellas = num_botellas_unidad × unidades. Origen: SAP MARA.LABOR (BW ZZLABORKF).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_material_area_ventas

Tabla `gold.sap_proxy_dim_material_area_ventas`. Materiales por área de ventas. Una fila por material, organización de ventas y canal. Los datos generales están en dim_material. Origen: SAP MVKE + MBEW + textos TVM1T a TVM5T (BW 0MAT_SALES).

Clave (una fila por): `id_material`, `id_organizacion_ventas`, `id_canal_distribucion`.
Código → texto: `id_material` → `dim_material`; `id_organizacion_ventas` → `dim_org_ventas`; `id_canal_distribucion` → `dim_org_ventas`; `gru_materiales_1` → `des_grupo_materiales_1`; `gru_materiales_2` → `des_grupo_materiales_2`; `gru_materiales_3` → `des_grupo_materiales_3`; `gru_materiales_4` → `des_grupo_materiales_4`; `gru_materiales_5` → `des_grupo_materiales_5`; `id_centro_suministrador` → `dim_centro`.
Se relaciona con: `dim_centro`, `dim_material`, `dim_org_ventas`.

Columnas:
- `id_material`: Material Clave. Cruza con dim_material para los datos generales. Origen: SAP MVKE.MATNR (BW 0MAT_SALES).
- `id_organizacion_ventas`: Organización de ventas Clave. Texto en dim_org_ventas. Origen: SAP MVKE.VKORG (BW 0SALESORG).
- `id_canal_distribucion`: Canal de distribución Clave. Texto en dim_org_ventas. Origen: SAP MVKE.VTWEG (BW 0DISTR_CHAN).
- `gru_materiales_1`: Mercado Clave. Mercado o país de venta del material (ESP, POR, AMZ = Amazon, INT = nuevos países…). Texto en des_grupo_materiales_1. Origen: SAP MVKE.MVGR1 (BW 0MATL_GRP_1).
- `gru_materiales_2`: Volumen o tamaño Clave. Volumen del envase en ml (500 ml, 750 ml…) o tamaño (toallitas, pastillas). Texto en des_grupo_materiales_2. Origen: SAP MVKE.MVGR2 (BW 0MATL_GRP_2).
- `gru_materiales_3`: Formato Clave. Formato del envase (pulverizador, recambio, duplo…). Texto en des_grupo_materiales_3. Origen: SAP MVKE.MVGR3 (BW 0MATL_GRP_3).
- `gru_materiales_4`: Detalle formato Clave. Detalle del formato (estándar, estándar + gadget, caja mixta…). Texto en des_grupo_materiales_4. Origen: SAP MVKE.MVGR4 (BW 0MATL_GRP_4).
- `gru_materiales_5`: STD/PROMO Clave. Formato del material: Estándar (STD) o Promo (PRO). Texto en des_grupo_materiales_5. Origen: SAP MVKE.MVGR5 (BW 0MATL_GRP_5).
- `id_jerarquia_productos_ventas`: Jerarquía de producto Clave. Jerarquía de producto en el área de ventas. Origen: SAP MVKE.PRODH.
- `ref_unidad_medida_venta`: Unidad de medida de venta. Unidad en la que se vende el material (caja, unidad…). Origen: SAP MVKE.VRKME.
- `id_centro_suministrador`: Centro suministrador Clave. Texto en dim_centro. Origen: SAP MVKE.DWERK.
- `gru_estadistica_material`: Grupo de estadística del material. Grupo que indica si el material se tiene en cuenta en las estadísticas de ventas. Origen: SAP MVKE.VERSG.
- `ref_ghs08`: GHS08. X = el material lleva el pictograma de peligro GHS08 (peligro para la salud). Campo Z de KH. Origen: SAP MVKE.ZZPRATB.
- `ref_ghs09`: GHS09. X = el material lleva el pictograma de peligro GHS09 (peligro para el medio ambiente). Campo Z de KH. Origen: SAP MVKE.ZZPRATC.
- `cat_valoracion`: Categoría de valoración. Categoría que determina las cuentas contables en las que se valora el stock del material. Origen: SAP MBEW.BKLAS (BW ZBKLAS).
- `des_grupo_materiales_5`: STD/PROMO Texto. Estándar o Promo. Origen: SAP TVM5T.BEZEI.
- `ref_petic_borrado_area_ventas`: Petición de borrado. Material marcado para borrar en el área de ventas. Origen: SAP MVKE.LVORM (BW 0DEL_FLAG).
- `des_grupo_materiales_1`: Mercado Texto. Nombre del mercado o país de venta. Origen: SAP TVM1T.BEZEI.
- `des_grupo_materiales_2`: Volumen o tamaño Texto. Volumen o tamaño del envase (500ml, 750ml, 10 PASTILLAS…). Origen: SAP TVM2T.BEZEI.
- `des_grupo_materiales_3`: Formato Texto. Nombre del formato del envase. Origen: SAP TVM3T.BEZEI.
- `des_grupo_materiales_4`: Detalle formato Texto. Nombre del detalle del formato. Origen: SAP TVM4T.BEZEI.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_material_centro

Tabla `gold.sap_proxy_dim_material_centro`. Materiales por centro. Una fila por material y centro, con los datos de planificación de necesidades y de compras. En BW estos atributos no se actualizan desde 2022; aquí salen del ERP actual. Los datos generales están en dim_material. Origen: SAP MARC (BW 0MAT_PLANT).

Clave (una fila por): `id_material`, `id_centro`.
Código → texto: `id_material` → `dim_material`; `id_centro` → `dim_centro`; `id_planificador_necesidades` → `des_planificador_necesidades`; `id_responsable_produccion` → `des_responsable_produccion`; `id_grupo_compras` → `des_grupo_compras`.
Se relaciona con: `dim_centro`, `dim_material`.

Columnas:
- `id_material`: Material Clave. Cruza con dim_material. Origen: SAP MARC.MATNR (BW 0MAT_PLANT).
- `id_centro`: Centro Clave. Texto en dim_centro. Origen: SAP MARC.WERKS (BW 0PLANT).
- `cat_analisis_abc`: Indicador ABC. Clasificación ABC del material en el centro según su importancia (A, B, C). Origen: SAP MARC.MAABC (BW 0ABCKEY).
- `ref_petic_borrado_centro`: Petición de borrado. Material marcado para borrar en el centro. Origen: SAP MARC.LVORM (BW 0DEL_FLAG).
- `typ_planificacion_necesidades`: Característica de planificación. Cómo se planifica el material en el centro (M0, ND, PD, VB). Origen: SAP MARC.DISMM (BW 0DISMM).
- `id_planificador_necesidades`: Planificador de necesidades Clave. Texto en des_planificador_necesidades. Origen: SAP MARC.DISPO (BW 0MRP_CONTRL).
- `des_planificador_necesidades`: Planificador de necesidades Texto. Nombre del planificador de necesidades. Origen: SAP T024D.DSNAM.
- `id_responsable_produccion`: Responsable de producción Clave. Responsable de control de producción. Origen: SAP MARC.FEVOR (BW 0PRODSCHED).
- `des_responsable_produccion`: Responsable de producción Texto. Nombre del responsable de control de producción. Origen: SAP T024F.TXT.
- `id_grupo_compras`: Grupo de compras Clave. Texto en des_grupo_compras. Origen: SAP MARC.EKGRP (BW 0PUR_GROUP).
- `des_grupo_compras`: Grupo de compras Texto. Nombre del grupo de compras. Origen: SAP T024.EKNAM.
- `num_dias_tratamiento_entrada`: Días de tratamiento de la entrada. Tiempo de tratamiento de la entrada de mercancías, en días. Origen: SAP MARC.WEBAZ (BW 0GR_PR_TIME).
- `num_dias_fabricacion_propia`: Días de fabricación propia. Días que se tarda en fabricar el material en el centro. Origen: SAP MARC.DZEIT (BW 0INHSEPRODT).
- `num_dias_plazo_entrega`: Plazo de entrega previsto. Días que tarda el proveedor en entregar el material. En días. Origen: SAP MARC.PLIFZ (BW 0PLND_DELRY).
- `num_dias_reaprovisionamiento`: Tiempo de reaprovisionamiento. Tiempo global, en días. Origen: SAP MARC.WZEIT (BW 0REPLENTIME).
- `qty_stock_seguridad`: Stock de seguridad. Cantidad mínima que se quiere tener siempre en stock. Origen: SAP MARC.EISBE (BW ZSTKLIM).
- `qty_lote_minimo`: Tamaño de lote mínimo. Cantidad mínima por pedido o por orden de fabricación. Origen: SAP MARC.BSTMI (BW ZLOTMIN y ZBSTMI).
- `qty_lote_fijo`: Tamaño de lote fijo. Cantidad fija por pedido o por orden de fabricación. Origen: SAP MARC.BSTFE (BW ZLOTMPA y ZBSTFE).
- `qty_lote_maximo`: Tamaño de lote máximo. Cantidad máxima por pedido o por orden de fabricación. Origen: SAP MARC.BSTMA (BW ZBSTMA).
- `qty_valor_redondeo`: Valor de redondeo. Múltiplo al que se redondea la cantidad de cada pedido. Origen: SAP MARC.BSTRF (BW ZBSTRF).
- `qty_stock_maximo`: Stock máximo. Stock máximo que se quiere tener. Origen: SAP MARC.MABST (BW ZMAXSTK).
- `ref_calculo_tamano_lote`: Tamaño de lote de planificación. Procedimiento de cálculo del tamaño de lote. Origen: SAP MARC.DISLS (BW ZDISLS).
- `ref_perfil_cobertura`: Perfil de cobertura. Perfil con el que se calcula el stock de seguridad según los días de cobertura. Origen: SAP MARC.RWPRO (BW ZRWPRO).
- `qty_lote_calculo_costes`: Lote de cálculo de costes. Cantidad que se toma como base para calcular el coste del material. Origen: SAP MARC.LOSGR (BW RLOSGR).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_material_logistica

Tabla `gold.sap_proxy_dim_material_logistica`. Datos logísticos del material. EAN, medidas y pesos de la unidad, la caja y el palet, composición del palet y tarifas. Medidas sin convertir, en la unidad de cada ref_unidad_*. Origen: tabla Z de SAP ZMM_LISTA_MAT (BW cubo ZLISTMAT).

Clave (una fila por): `id_material`.
Código → texto: `id_material` → `dim_material`; `id_grupo_material_1` → `des_grupo_material_1`; `id_grupo_material_2` → `des_grupo_material_2`; `id_grupo_material_3` → `des_grupo_material_3`.
Se relaciona con: `dim_material`.

Columnas:
- `id_material`: Material Clave. Cruza con dim_material. Origen: SAP ZMM_LISTA_MAT.MATNR (BW 0MATERIAL).
- `des_material`: Material Texto. Nombre del material. Origen: SAP ZMM_LISTA_MAT.MAKTX.
- `ref_material_antiguo`: Material antiguo. Número de material antiguo; en KH a veces es el material de referencia o «NUEVO». Origen: SAP ZMM_LISTA_MAT.BISMT.
- `ref_grupo_articulos_externo`: Familia comercial. Grupo de artículos externo. Origen: SAP ZMM_LISTA_MAT.EXTWG (BW ZEXTWG).
- `id_grupo_material_1`: Mercado Clave. Mercado o país de venta del material. Texto en des_grupo_material_1. Origen: SAP ZMM_LISTA_MAT.MVGR1 (BW ZMVGR1).
- `des_grupo_material_1`: Mercado Texto. Nombre del mercado o país de venta. Origen: SAP ZMM_LISTA_MAT.BEZEI1 (BW ZBEZEI1).
- `id_grupo_material_2`: Volumen o tamaño Clave. Volumen del envase en ml o tamaño. Texto en des_grupo_material_2. Origen: SAP ZMM_LISTA_MAT.MVGR2 (BW ZMVGR2).
- `des_grupo_material_2`: Volumen o tamaño Texto. Volumen o tamaño del envase. Origen: SAP ZMM_LISTA_MAT.BEZEI2 (BW ZBEZEI2).
- `id_grupo_material_3`: Formato Clave. Formato del envase. Texto en des_grupo_material_3. Origen: SAP ZMM_LISTA_MAT.MVGR3 (BW ZMVGR3).
- `des_grupo_material_3`: Formato Texto. Nombre del formato del envase. Origen: SAP ZMM_LISTA_MAT.BEZEI3 (BW ZBEZEI3).
- `ref_ean_unidad`: EAN unidad. Código de barras de la unidad suelta. Origen: SAP ZMM_LISTA_MAT.EAN11U.
- `qty_largo_unidad`: Largo de la unidad. En la unidad de ref_unidad_medida_unidad. Origen: SAP ZMM_LISTA_MAT.LAENGU.
- `qty_ancho_unidad`: Ancho de la unidad. En la unidad de ref_unidad_medida_unidad. Origen: SAP ZMM_LISTA_MAT.BREITU.
- `qty_alto_unidad`: Alto de la unidad. En la unidad de ref_unidad_medida_unidad. Origen: SAP ZMM_LISTA_MAT.HOEHEU.
- `ref_unidad_medida_unidad`: Unidad de medidas de la unidad. CM, MM… según el material, sin convertir (como BW). Origen: SAP ZMM_LISTA_MAT.MEABMU.
- `qty_peso_bruto_unidad`: Peso bruto de la unidad. En la unidad de ref_unidad_peso_unidad. Origen: SAP ZMM_LISTA_MAT.BRGEWU.
- `qty_peso_neto_unidad`: Peso neto de la unidad. En la unidad de ref_unidad_peso_unidad. Origen: SAP ZMM_LISTA_MAT.NTGEWU.
- `ref_unidad_peso_unidad`: Unidad de peso de la unidad. Unidad de los pesos de la unidad. Origen: SAP ZMM_LISTA_MAT.GEWEIU.
- `ref_ean_caja`: EAN caja. Código de barras de la caja. Origen: SAP ZMM_LISTA_MAT.EAN11C.
- `qty_largo_caja`: Largo de la caja. En la unidad de ref_unidad_medida_caja. Origen: SAP ZMM_LISTA_MAT.LAENGC.
- `qty_ancho_caja`: Ancho de la caja. En la unidad de ref_unidad_medida_caja. Origen: SAP ZMM_LISTA_MAT.BREITC.
- `qty_alto_caja`: Alto de la caja. En la unidad de ref_unidad_medida_caja. Origen: SAP ZMM_LISTA_MAT.HOEHEC.
- `ref_unidad_medida_caja`: Unidad de medidas de la caja. CM, MM… según el material, sin convertir (como BW). Origen: SAP ZMM_LISTA_MAT.MEABMC.
- `qty_peso_bruto_caja`: Peso bruto de la caja. En la unidad de ref_unidad_peso_caja. Origen: SAP ZMM_LISTA_MAT.BRGEWC.
- `qty_peso_neto_caja`: Peso neto de la caja. En la unidad de ref_unidad_peso_caja. Origen: SAP ZMM_LISTA_MAT.NTGEWC.
- `ref_unidad_peso_caja`: Unidad de peso de la caja. Unidad de los pesos de la caja. Origen: SAP ZMM_LISTA_MAT.GEWEIC.
- `qty_unidades_caja`: Unidades por caja. Número de unidades que lleva una caja. Origen: SAP ZMM_LISTA_MAT.UMREZC.
- `ref_ean_palet`: EAN palet. Código de barras del palet. Origen: SAP ZMM_LISTA_MAT.EAN11P.
- `qty_alto_palet`: Alto del palet. En la unidad de ref_unidad_medida_palet. Origen: SAP ZMM_LISTA_MAT.HOEHEP.
- `ref_unidad_medida_palet`: Unidad de medidas del palet. CM, MM… según el material, sin convertir (como BW). Origen: SAP ZMM_LISTA_MAT.MEABMP.
- `qty_peso_bruto_palet`: Peso bruto del palet. En la unidad de ref_unidad_peso_palet. Origen: SAP ZMM_LISTA_MAT.BRGEWP.
- `qty_peso_neto_palet`: Peso neto del palet. En la unidad de ref_unidad_peso_palet. Origen: SAP ZMM_LISTA_MAT.NTGEWP.
- `ref_unidad_peso_palet`: Unidad de peso del palet. Unidad de los pesos del palet. Origen: SAP ZMM_LISTA_MAT.GEWEIP.
- `qty_unidades_palet`: Unidades por palet. Número de unidades que lleva un palet. Origen: SAP ZMM_LISTA_MAT.UMREZP.
- `ref_mosaico_palet`: Mosaico del palet. Disposición de las cajas en cada capa del palet. Origen: SAP ZMM_LISTA_MAT.MOSAIC (BW ZMOSAIC).
- `qty_capas_palet`: Capas por palet. Número de capas de cajas del palet. Origen: SAP ZMM_LISTA_MAT.CAPASP (BW ZCAPASP).
- `qty_cajas_capa`: Cajas por capa. Cajas en cada capa del palet. Origen: SAP ZMM_LISTA_MAT.CAJASP (BW ZCAJASP).
- `amt_tarifa_nacional`: Tarifa nacional. En ref_moneda, por qty_base_tarifa unidades de ref_unidad_tarifa. Origen: SAP ZMM_LISTA_MAT.KBETR_NAC (BW ZTR_NAC).
- `amt_tarifa_canarias`: Tarifa Canarias. En ref_moneda, por qty_base_tarifa unidades de ref_unidad_tarifa. Origen: SAP ZMM_LISTA_MAT.KBETR_CAN (BW ZTR_CAN).
- `ref_moneda`: Moneda de las tarifas. Moneda en que están las tarifas. Origen: SAP ZMM_LISTA_MAT.KONWA.
- `ref_unidad_tarifa`: Unidad de las tarifas. Unidad a la que se refieren las tarifas. Origen: SAP ZMM_LISTA_MAT.KMEIN.
- `qty_base_tarifa`: Cantidad base de las tarifas. Cantidad a la que corresponde el precio de la tarifa (por ejemplo, precio por 1 o por 100 unidades). Origen: SAP ZMM_LISTA_MAT.KPEIN.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_orden

Tabla `gold.sap_proxy_dim_orden`. Órdenes CO. Órdenes internas (01), de fabricación (10) y de mantenimiento (30), con los nodos de las jerarquías de BW MKT-TRD y ORD_PLAN. Origen: SAP AUFK + textos T003P (BW 0COORDER).

Clave (una fila por): `id_orden`.
Código → texto: `id_orden` → `des_orden`; `typ_clase_orden` → `des_clase_orden`; `id_sociedad` → `dim_sociedad`; `id_sociedad_co` → `dim_sociedad_co`; `id_centro` → `dim_centro`; `id_centro_coste_responsable` → `dim_centro_coste`; `gru_jerarquia_mkt_trd` → `des_jerarquia_mkt_trd`; `gru_jerarquia_ord_plan` → `des_jerarquia_ord_plan`.
Se relaciona con: `dim_centro`, `dim_centro_coste`, `dim_sociedad`, `dim_sociedad_co`.

Columnas:
- `id_orden`: Orden Clave. Número de la orden: orden interna de marketing o trade, de fabricación o de mantenimiento. Origen: SAP AUFK.AUFNR (BW 0COORDER).
- `des_orden`: Orden Texto. Descripción de la orden. Origen: SAP AUFK.KTEXT.
- `typ_clase_orden`: Clase de orden Clave. ZTRD trade, ZMKT marketing… Texto en des_clase_orden. Origen: SAP AUFK.AUART (BW 0COORD_TYPE).
- `des_clase_orden`: Clase de orden Texto. Nombre de la clase de orden. Origen: SAP T003P.TXT.
- `cat_orden`: Categoría de orden. 01 orden CO, 10 fabricación, 30 mantenimiento. Origen: SAP AUFK.AUTYP (BW 0ORDCATEG).
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP AUFK.BUKRS (BW 0COMP_CODE).
- `id_sociedad_co`: Sociedad CO Clave. Texto en dim_sociedad_co. Origen: SAP AUFK.KOKRS (BW 0CO_AREA).
- `id_centro`: Centro Clave. Texto en dim_centro. Origen: SAP AUFK.WERKS (BW 0PLANT).
- `ref_division`: División Clave. División de la orden; hoy solo 0001 o vacío. Origen: SAP AUFK.GSBER (BW 0BUS_AREA).
- `id_centro_coste_responsable`: Centro de coste responsable Clave. Texto en dim_centro_coste. Origen: SAP AUFK.KOSTV (BW 0RESP_CCTR).
- `ref_moneda`: Moneda. Moneda de la orden. Origen: SAP AUFK.WAERS (BW 0OBJ_CURR).
- `gru_jerarquia_mkt_trd`: Jerarquía MKT-TRD Clave. Nodo de la jerarquía de BW (MARKETING o TRADE), asignado por rango de número de orden. Origen: jerarquía MKT-TRD de BW.
- `des_jerarquia_mkt_trd`: Jerarquía MKT-TRD Texto. Nombre del nodo de la jerarquía MKT-TRD. Origen: jerarquía MKT-TRD de BW.
- `gru_jerarquia_ord_plan`: Jerarquía ORD_PLAN Clave. Nodo de la jerarquía de BW (ORD_ZCOM, ORD_ZEXP, ORD_ZID, ORD_ZTRD, ORD_ZGEN, ORD_ZMKT, ORD_ZPMP), asignado por rango de número de orden. Origen: jerarquía ORD_PLAN de BW.
- `des_jerarquia_ord_plan`: Jerarquía ORD_PLAN Texto. Nombre del nodo de la jerarquía ORD_PLAN. Origen: jerarquía ORD_PLAN de BW.
- `aud_dte_creacion`: Fecha de creación. No está en BW. Origen: SAP AUFK.ERDAT.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_orden_produccion

Tabla `gold.sap_proxy_dim_orden_produccion`. Órdenes de fabricación. Órdenes de fabricación y órdenes previsionales, con fechas, hoja de ruta, lista de materiales y estados. Origen: SAP AFKO, AFPO, AUFK y estados de JEST; previsionales de PLAF (BW 0PRODORDER y cubo ZBW_AFKO).

Clave (una fila por): `id_orden_produccion`.
Código → texto: `typ_orden` → `des_clase_orden`; `id_sociedad` → `dim_sociedad`; `id_sociedad_co` → `dim_sociedad_co`; `id_centro` → `dim_centro`; `id_material` → `dim_material`; `id_version_fabricacion` → `dim_version_fabricacion`; `ref_responsable_produccion` → `des_responsable_produccion`; `ref_planificador_necesidades` → `des_planificador_necesidades`; `id_lote_inspeccion` → `dim_lote_inspeccion`.
Se relaciona con: `dim_centro`, `dim_lote_inspeccion`, `dim_material`, `dim_sociedad`, `dim_sociedad_co`, `dim_version_fabricacion`.

Columnas:
- `cat_origen`: Origen de la orden. ORDEN = orden de fabricación; PREVISIONAL = orden previsional. Calculado en Databricks.
- `id_orden_produccion`: Orden de fabricación Clave. En las previsionales, el número de orden previsional con 12 dígitos. Origen: SAP AUFK.AUFNR; previsionales PLAF.PLNUM (BW 0PRODORDER).
- `typ_orden`: Clase de orden Clave. PP01; en las previsionales, NB o LA. Texto en des_clase_orden. Origen: SAP AUFK.AUART; previsionales PLAF.PAART (BW 0COORD_TYPE).
- `des_clase_orden`: Clase de orden Texto. Nombre de la clase de orden. Origen: SAP T003P.
- `cat_orden`: Tipo de orden. 10 = fabricación. Origen: SAP AUFK.AUTYP (BW 0ORDCATEG).
- `id_sociedad`: Sociedad Clave. Texto en dim_sociedad. Origen: SAP AUFK.BUKRS (BW 0COMP_CODE).
- `id_sociedad_co`: Sociedad CO Clave. Texto en dim_sociedad_co. Origen: SAP AUFK.KOKRS (BW 0CO_AREA).
- `id_centro`: Centro de producción Clave. Texto en dim_centro. Origen: SAP AUFK.WERKS (igual a AFPO.DWERK); previsionales PLAF.PWWRK (BW 0PLANT).
- `id_centro_planificacion`: Centro de planificación Clave. Centro en el que se planifica la orden. Origen: SAP AFPO.PWERK; previsionales PLAF.PLWRK (BW 0P_PLANT).
- `ref_almacen`: Almacén de entrada. Almacén en el que entra el producto fabricado. Origen: SAP AFPO.LGORT (BW 0STOR_LOC).
- `id_material`: Material Clave. Material a fabricar; texto en dim_material. Origen: SAP AFKO.PLNBEZ; previsionales PLAF.MATNR (BW 0MATERIAL).
- `id_version_fabricacion`: Versión de fabricación Clave. Cruza con dim_version_fabricacion junto con el material y el centro. Origen: SAP AFPO.VERID (BW 0PRODVERS).
- `ref_lote_material`: Lote del material. Lote del material fabricado. Origen: SAP AFPO.CHARG (BW 0BATCH).
- `ref_moneda`: Moneda. Moneda de la orden. Origen: SAP AUFK.WAERS (BW 0OBJ_CURR).
- `ref_responsable_produccion`: Responsable de producción Clave. Responsable de control de producción; texto en des_responsable_produccion. Origen: SAP AFKO.FEVOR (BW 0PRODSCHED).
- `des_responsable_produccion`: Responsable de producción Texto. Nombre del responsable de control de producción. Origen: SAP T024F.
- `ref_planificador_necesidades`: Planificador de necesidades Clave. Texto en des_planificador_necesidades. Origen: SAP AFKO.DISPO; previsionales PLAF.DISPO (BW 0MRP_CONTRL).
- `des_planificador_necesidades`: Planificador de necesidades Texto. Nombre del planificador de necesidades. Origen: SAP T024D.DSNAM.
- `typ_hoja_ruta`: Tipo de hoja de ruta. N o S. Origen: SAP AFKO.PLNTY (BW 0PLAN_TYPE).
- `ref_grupo_hoja_ruta`: Grupo de hojas de ruta. Grupo de la hoja de ruta (secuencia de operaciones) con la que se fabrica. Origen: SAP AFKO.PLNNR (BW 0PLNNR).
- `ref_alternativa_hoja_ruta`: Contador de grupo de hoja de ruta. Variante de la hoja de ruta dentro de su grupo. Origen: SAP AFKO.PLNAL (BW ZPLNAL).
- `des_hoja_ruta`: Hoja de ruta Texto. Se busca por tipo, grupo y alternativa; BW lo buscaba solo por grupo (corregido). Origen: SAP PLKO.KTEXT (BW ZHRTEXT).
- `ref_aplicacion_hoja_ruta`: Aplicación de la hoja de ruta. Aplicación para la que se seleccionó la hoja de ruta. Origen: SAP AFKO.PLNAW (BW ZPLNAW).
- `num_contador_hoja_ruta`: Contador interno de hoja de ruta. Contador técnico de la hoja de ruta. Origen: SAP AFKO.ZAEHL (BW ZZAEHL).
- `num_contador_cabecera`: Contador de cabecera. Contador técnico de la cabecera de la hoja de ruta. Origen: SAP AFKO.MZAEHL (BW ZMZAEHL).
- `num_contador_criterios`: Contador de criterios adicionales. Contador técnico de criterios adicionales de la hoja de ruta. Origen: SAP AFKO.ZKRIZ (BW ZKRIZ).
- `ref_utilizacion_hoja_ruta`: Utilización de la hoja de ruta. Para qué se usa la hoja de ruta (producción, costes…). Origen: SAP AFKO.PVERW (BW 0TLIST_USE).
- `ref_utilizacion_lista_materiales`: Utilización de la lista de materiales. Para qué se usa la lista de materiales (producción, costes…). Origen: SAP AFKO.STLAN (BW ZUTLMAT).
- `ref_alternativa_lista_materiales`: Alternativa de la lista de materiales. Variante de la lista de materiales (componentes) con la que se fabrica. Origen: SAP AFKO.STLAL (BW ZALTLMAT).
- `ref_prioridad`: Prioridad. Prioridad de la orden. Origen: SAP AFKO.APRIO (BW ZAPRIO y 0PRIORITY).
- `ref_perfil_fabricacion`: Perfil de control de fabricación. Perfil que controla cómo se gestiona la orden en planta. Origen: SAP AFKO.SFCPF (BW ZSFCPF).
- `typ_programacion`: Clase de programación. Cómo se programan las fechas de la orden (hacia delante, hacia atrás…). Origen: SAP AFKO.TERKZ (BW 0SCHEDTYP).
- `ref_nota_programacion`: Nota de programación. Nota técnica del cálculo de fechas de la orden. Origen: SAP AFKO.TERHW (BW ZTERHW).
- `typ_programacion_pronostico`: Clase de programación del pronóstico. Cómo se programan las fechas en el pronóstico. Origen: SAP AFKO.TRKZP (BW ZTRKZP).
- `ref_variante_calculo_real`: Variante de cálculo de costes reales. Variante con la que se calculan los costes reales de la orden. Origen: SAP AFKO.KLVARI (BW ZKLVARI).
- `ref_variante_calculo_plan`: Variante de cálculo de costes plan. Variante con la que se calculan los costes planificados de la orden. Origen: SAP AFKO.KLVARP (BW ZKLVARP).
- `ref_fechas_modificadas`: Fechas modificadas. Indicador de fechas modificadas. Origen: SAP AFKO.UPTER (BW ZUPTER).
- `ref_indicador_camino`: Indicador de camino. Indicador técnico de la hoja de ruta. Origen: SAP AFKO.WEGXX (BW ZWEGXX).
- `ref_plan_operaciones`: Plan de operaciones. Número de hoja de ruta de operaciones de la orden. Origen: SAP AFKO.AUFPL; previsionales PLAF.AUFPL (BW 0CO_AUFPL).
- `ref_reserva`: Reserva. Número de reserva de la orden. Origen: SAP AFKO.RSNUM (BW ZNUMPLAN).
- `ref_necesidad_capacidad`: Necesidad de capacidad. Número de necesidad de capacidad. Origen: SAP AFKO.BEDID; previsionales PLAF.BEDID (BW ZBEDID).
- `ref_grupo_necesidad`: Grupo de necesidades. Número de grupo de necesidades. Origen: SAP AFKO.GROID (BW ZGROID).
- `id_lote_inspeccion`: Lote de inspección Clave. Cruza con dim_lote_inspeccion. Origen: SAP AFKO.PRUEFLOS (BW 0INSP_LOT).
- `ref_orden_previsional`: Orden previsional de origen. Orden previsional de la que sale la orden. Origen: SAP AFPO.PLNUM (BW 0PARENTNR).
- `ref_regla_aprovisionamiento`: Regla de aprovisionamiento. Tipo de aprovisionamiento especial de la posición de la orden. Origen: SAP AFPO.PSOBS (BW 0RT_PRRULE).
- `num_tolerancia_exceso`: Tolerancia de exceso de suministro. Porcentaje que se puede entregar de más sobre la cantidad de la orden. En %. Origen: SAP AFPO.UEBTO (BW 0OVDELIVTOL).
- `ref_exceso_ilimitado`: Exceso de suministro ilimitado. Indicador. Origen: SAP AFPO.UEBTK (BW 0UNLIMDLVTL).
- `ref_entrada_mercancias`: Entrada de mercancías. Indicador de entrada de mercancías. Origen: SAP AFPO.WEPOS (BW 0GR_INDIC).
- `ref_entrega_final`: Entrega final. Indicador de entrega final. Origen: SAP AFPO.ELIKZ (BW 0COMPL_DEL).
- `dte_inicio_extremo`: Fecha de inicio extrema. Fecha más temprana en la que puede empezar la orden. Origen: SAP AFKO.GSTRP; previsionales PLAF.PSTTR (BW 0BASICSTART).
- `dte_fin_extremo`: Fecha de fin extrema. Fecha límite en la que tiene que acabar la orden. Origen: SAP AFKO.GLTRP; previsionales PLAF.PEDTR (BW 0FINISHDATE).
- `dte_inicio_programado`: Fecha inicio programado. Fecha de inicio calculada al programar las operaciones. Origen: SAP AFKO.GSTRS; previsionales PLAF.TERST (BW ZCNOT_FIN).
- `dte_fin_programado`: Fecha fin programado. Es la fecha del hecho en BW. Origen: SAP AFKO.GLTRS; previsionales PLAF.TERED (BW 0CALDAY).
- `dte_inicio_real`: Fecha inicio real. Fecha en que empezó realmente la orden. Origen: SAP AFKO.GSTRI (BW 0ACTSTARTDT).
- `dte_fin_real`: Fecha fin real. Fecha en que acabó realmente la orden. Origen: SAP AFKO.GLTRI (BW ZCNOT_FFI).
- `dte_fin_notificado`: Fecha fin notificado. Fecha de fin según las notificaciones de planta. Origen: SAP AFKO.GETRI (BW 0CPR_DATEND).
- `dte_liberacion_programada`: Fecha liberación programada. Fecha prevista para liberar la orden a planta. Origen: SAP AFKO.FTRMS (BW 0SCHEDRELDT).
- `dte_liberacion_real`: Fecha liberación real. Fecha en que se liberó realmente la orden a planta. Origen: SAP AFKO.FTRMI (BW 0ACTRELDATE y 0CPR_RELON).
- `dte_explosion_hoja_ruta`: Fecha explosión de la hoja de ruta. Fecha en que se explotó la hoja de ruta de la orden. Origen: SAP AFKO.PLAUF (BW ZPLAUF).
- `dte_explosion_lista_materiales`: Fecha explosión de la lista de materiales. Fecha en que se explotó la lista de materiales de la orden. Origen: SAP AFKO.AUFLD (BW ZAUFLD).
- `dte_inicio_planificado`: Fecha inicio planificado. Fecha de inicio planificada de la posición de la orden. Origen: SAP AFPO.STRMP (BW 0PLDSTARTDT).
- `dte_apertura_planificada`: Fecha apertura planificada. Fecha planificada de apertura de la orden. Origen: SAP AFPO.ETRMP; previsionales PLAF.PERTR (BW 0PLDOPENDAT).
- `dte_entrega_planificada`: Fecha entrega planificada. Fecha planificada de entrada del producto fabricado en almacén. Origen: SAP AFPO.LTRMP (BW 0APO_RELDAT).
- `dte_entrega_real`: Fecha entrega real. Fecha en que entró realmente el producto fabricado en almacén. Origen: SAP AFPO.LTRMI (BW 0ACTDELDATE).
- `dte_confirmacion_global`: Fecha confirmación global. Fecha de confirmación global de la orden. Origen: SAP AFPO.GSBTR; previsionales PLAF.GSBTR (BW ZGSBTR).
- `tme_inicio_extremo`: Hora de inicio extrema. Hora de la fecha de inicio extrema. Origen: SAP AFKO.GSUZP (BW ZGSUZP).
- `tme_fin_extremo`: Hora de fin extrema. Hora de la fecha de fin extrema. Origen: SAP AFKO.GLUZP (BW ZGLUZP).
- `tme_inicio_programado`: Hora de inicio programada. Hora del inicio programado. Origen: SAP AFKO.GSUZS (BW ZSUZS).
- `tme_fin_programado`: Hora de fin programada. Hora del fin programado. Origen: SAP AFKO.GLUZS (BW ZGLUZS).
- `tme_inicio_real`: Hora de inicio real. Hora del inicio real. Origen: SAP AFKO.GSUZI (BW ZGSUZI).
- `tme_fin_real`: Hora de fin real. Hora de fin real notificada. Origen: SAP AFKO.GEUZI (BW ZGEUZI).
- `ref_orden_fijada`: Orden fijada. Solo previsionales. Origen: SAP PLAF.AUFFX (BW ZORDFIJ).
- `ref_escenario_planificacion`: Escenario de planificación. Solo previsionales; 000 = operativo. Origen: SAP PLAF.PLSCN (BW ZESCPL, sin textos en BW).
- `cat_estado_orden`: Estado de la orden. 01 creada, 02 liberada, 03 cerrada técnicamente, 04 cerrada, 05 petición de borrado, 06 borrada, 00 ninguno. Origen: estados de SAP JEST (BW 0STATUSSYS0).
- `cat_estado_notificacion`: Estado de notificación. 01 notificada parcialmente, 02 notificada, 00 ninguno. Origen: estados de SAP JEST (BW 0STATUSSYS1).
- `cat_estado_entrega`: Estado de entrega. 01 entregada parcialmente, 02 entregada, 00 ninguno. Origen: estados de SAP JEST (BW 0STATUSSYS2).
- `aud_usr_creacion`: Creada por. Usuario de SAP que creó la orden. Origen: SAP AUFK.ERNAM (BW 0CREATEDBY).
- `aud_dte_creacion`: Fecha de creación. Fecha en que se creó la orden en SAP. Origen: SAP AUFK.ERDAT (BW 0CR_ON_I).
- `aud_usr_modificacion`: Modificada por. Último usuario de SAP que modificó la orden. Origen: SAP AUFK.AENAM (BW 0CHANGEDBY).
- `aud_dte_modificacion`: Fecha de modificación. Fecha de la última modificación de la orden en SAP. Origen: SAP AUFK.AEDAT (BW 0CH_ON).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_org_ventas

Tabla `gold.sap_proxy_dim_org_ventas`. Áreas de ventas. Combinaciones reales de organización de ventas, canal y sector, con sus textos. Origen: SAP TVTA + textos TVKOT, TVTWT y TSPAT.

Clave (una fila por): `id_organizacion_ventas`, `id_canal_distribucion`, `id_sector`.
Código → texto: `id_organizacion_ventas` → `des_organizacion_ventas`; `id_canal_distribucion` → `des_canal_distribucion`; `id_sector` → `des_sector`.

Columnas:
- `id_organizacion_ventas`: Organización de ventas Clave. Código de la organización de ventas (ES10…). Solo está en vigor ES10. Origen: SAP TVTA.VKORG (BW 0SALESORG).
- `id_canal_distribucion`: Canal de distribución Clave. Código del canal de distribución. Origen: SAP TVTA.VTWEG (BW 0DISTR_CHAN).
- `id_sector`: Sector Clave. Código del sector. Origen: SAP TVTA.SPART (BW 0DIVISION).
- `des_organizacion_ventas`: Organización de ventas Texto. Nombre de la organización de ventas. Origen: SAP TVKOT.VTEXT.
- `des_canal_distribucion`: Canal de distribución Texto. Nombre del canal de distribución. Origen: SAP TVTWT.VTEXT.
- `des_sector`: Sector Texto. Nombre del sector. Origen: SAP TSPAT.VTEXT.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_pais

Tabla `gold.sap_proxy_dim_pais`. Países. Países con su nombre, nacionalidad y códigos ISO. En BW 0COUNTRY no tiene textos; completado con SAP. Origen: SAP T005 + textos T005T (BW 0COUNTRY).

Clave (una fila por): `id_pais`.
Código → texto: `id_pais` → `des_pais`.

Columnas:
- `id_pais`: País Clave. Código del país en SAP (ES, PT, FR…). Origen: SAP T005.LAND1 (BW 0COUNTRY).
- `des_pais`: País Texto. Nombre del país. Origen: SAP T005T.LANDX.
- `des_nacionalidad`: Nacionalidad. Nacionalidad correspondiente al país. Origen: SAP T005T.NATIO.
- `ref_codigo_iso`: Código ISO de 2 letras. Código internacional del país de 2 letras. Origen: SAP T005.INTCA.
- `ref_codigo_iso3`: Código ISO de 3 letras. Código internacional del país de 3 letras. Origen: SAP T005.INTCA3.
- `ref_moneda`: Moneda del país. Moneda oficial del país. Origen: SAP T005.WAERS.
- `flg_union_europea`: Miembro de la UE. X = miembro de la Unión Europea. Origen: SAP T005.XEGLD.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_posicion_balance

Tabla `gold.sap_proxy_dim_posicion_balance`. Estructura de balance KH02. Posición de cada cuenta de mayor en la estructura de balance KH02, con la ruta de niveles. Origen: SAP FAGL_011PC, FAGL_011ZC y textos FAGL_011QT (BW 0GLACCEXT con la jerarquía KH02).

Clave (una fila por): `ref_estructura_balance`, `ref_plan_cuentas`, `id_cuenta`, `ref_indicador_saldo`.
Código → texto: `ref_plan_cuentas` → `dim_cuenta`; `id_cuenta` → `dim_cuenta`; `id_posicion_balance` → `des_posicion_balance`; `gru_posicion_nivel_2` → `des_posicion_nivel_2`; `gru_posicion_nivel_3` → `des_posicion_nivel_3`; `gru_posicion_nivel_4` → `des_posicion_nivel_4`; `gru_posicion_nivel_5` → `des_posicion_nivel_5`; `gru_posicion_nivel_6` → `des_posicion_nivel_6`; `gru_posicion_nivel_7` → `des_posicion_nivel_7`.
Se relaciona con: `dim_cuenta`.

Columnas:
- `ref_estructura_balance`: Estructura de balance. KH02. Origen: SAP FAGL_011PC.VERSN.
- `ref_plan_cuentas`: Plan de cuentas Clave. PCKH; cruza con dim_cuenta. Origen: SAP FAGL_011ZC.KTOPL.
- `id_cuenta`: Cuenta de mayor Clave. Cuentas incluidas en el intervalo de la posición; cruza con dim_cuenta. Origen: SAP SKA1.SAKNR dentro del intervalo FAGL_011ZC.VONKT a BISKT (BW 0GL_ACCOUNT).
- `ref_indicador_saldo`: Indicador de saldo. A = siempre en esta posición; 1 = solo con saldo deudor; 2 = solo con saldo acreedor. Origen: sufijo de la hoja 0GLACCEXT de BW.
- `id_posicion_balance`: Posición de balance Clave. Hoja de la estructura. Origen: SAP FAGL_011PC.ERGSL (BW 0GLACCEXT).
- `ref_nodo_bw`: Nodo BW. Nombre del nodo en la jerarquía KH02 de BW (estructura + posición).
- `des_posicion_balance`: Posición de balance Texto. Nombre de la posición del balance o de la cuenta de resultados. Origen: SAP FAGL_011QT.TXT45.
- `num_nivel_posicion`: Nivel de la posición. 1 = estructura. Origen: SAP FAGL_011PC.STUFE.
- `num_orden_posicion`: Orden de la posición. Para ordenar como en SAP. Origen: SAP FAGL_011PC.ID.
- `gru_posicion_nivel_2`: Posición nivel 2 Clave. Posición de nivel 2 en la ruta de la cuenta (Balance al cierre, Cuenta de pérdidas y ganancias, no asignadas…). Calculado en Databricks desde FAGL_011PC.
- `des_posicion_nivel_2`: Posición balance nivel 2 Texto. Nombre de la posición de nivel 2. Origen: SAP FAGL_011QT.
- `gru_posicion_nivel_3`: Posición balance nivel 3 Clave. Posición de nivel 3 en la ruta de la cuenta. Calculado en Databricks desde FAGL_011PC.
- `des_posicion_nivel_3`: Posición balance nivel 3 Texto. Nombre de la posición de nivel 3. Origen: SAP FAGL_011QT.
- `gru_posicion_nivel_4`: Posición balance nivel 4 Clave. Posición de nivel 4 en la ruta de la cuenta. Calculado en Databricks desde FAGL_011PC.
- `des_posicion_nivel_4`: Posición balance nivel 4 Texto. Nombre de la posición de nivel 4. Origen: SAP FAGL_011QT.
- `gru_posicion_nivel_5`: Posición balance nivel 5 Clave. Posición de nivel 5 en la ruta de la cuenta. Calculado en Databricks desde FAGL_011PC.
- `des_posicion_nivel_5`: Posición balance nivel 5 Texto. Nombre de la posición de nivel 5. Origen: SAP FAGL_011QT.
- `gru_posicion_nivel_6`: Posición balance nivel 6 Clave. Posición de nivel 6 en la ruta de la cuenta. Calculado en Databricks desde FAGL_011PC.
- `des_posicion_nivel_6`: Posición balance nivel 6 Texto. Nombre de la posición de nivel 6. Origen: SAP FAGL_011QT.
- `gru_posicion_nivel_7`: Posición balance nivel 7 Clave. Posición de nivel 7 en la ruta de la cuenta. Calculado en Databricks desde FAGL_011PC.
- `des_posicion_nivel_7`: Posición balance nivel 7 Texto. Nombre de la posición de nivel 7. Origen: SAP FAGL_011QT.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_proveedor

Tabla `gold.sap_proxy_dim_proveedor`. Proveedores. Proveedores y acreedores. Origen: SAP LFA1 (BW 0VENDOR).

Clave (una fila por): `id_proveedor`.
Código → texto: `id_proveedor` → `nam_proveedor`; `id_pais` → `dim_pais`; `id_cliente` → `dim_cliente`.
Se relaciona con: `dim_cliente`, `dim_pais`.

Columnas:
- `id_proveedor`: Proveedor Clave. Código del proveedor o acreedor. Origen: SAP LFA1.LIFNR (BW 0VENDOR).
- `nam_proveedor`: Proveedor Texto. Nombre del proveedor. Origen: SAP LFA1.NAME1 (BW 0NAME).
- `nam_proveedor_2`: Proveedor Texto 2. Segunda línea del nombre. Origen: SAP LFA1.NAME2 (BW 0NAME2).
- `ref_concepto_busqueda`: Concepto de búsqueda. Nombre corto para buscar el proveedor en SAP. Origen: SAP LFA1.SORTL (BW 0SORTL).
- `id_pais`: País Clave. Texto en dim_pais. Origen: SAP LFA1.LAND1 (BW 0COUNTRY).
- `ref_region`: Región. Región o provincia del proveedor. Origen: SAP LFA1.REGIO (BW 0REGION).
- `ref_codigo_postal`: Código postal. Código postal del proveedor. Origen: SAP LFA1.PSTLZ (BW 0POSTAL_CD).
- `nam_poblacion`: Población. Población del proveedor. Origen: SAP LFA1.ORT01 (BW 0CITY).
- `nam_calle`: Calle. Calle de la dirección del proveedor. Origen: SAP LFA1.STRAS (BW 0STREET).
- `ref_nif`: NIF. Número de identificación fiscal del proveedor. Origen: SAP LFA1.STCD1 (BW 0TAX_NUMB).
- `gru_cuentas`: Grupo de cuentas. En BW está vacío. Origen: SAP LFA1.KTOKK (BW 0ACCNT_GRPV).
- `ref_ramo`: Ramo. Ramo o sector de actividad del proveedor. Origen: SAP LFA1.BRSCH (BW 0INDUSTRY).
- `id_cliente`: Cliente asociado Clave. Cliente asociado al proveedor; texto en dim_cliente. No está en BW. Origen: SAP LFA1.KUNNR.
- `ref_sociedad_gl`: Sociedad GL asociada. Para operaciones intercompañía. No está en BW. Origen: SAP LFA1.VBUND.
- `ref_borrado`: Marcado para borrar. X = marcado. Origen: SAP LFA1.LOEVM.
- `ref_bloqueado`: Bloqueo de contabilización. X = bloqueado. Origen: SAP LFA1.SPERR.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_puesto_trabajo

Tabla `gold.sap_proxy_dim_puesto_trabajo`. Puestos de trabajo. Puestos de trabajo por centro, con su texto y el centro de coste vigente; en BW el texto y estos atributos están vacíos. Origen: SAP CRHD + textos CRTX + CRCO (BW 0WORKCENTER).

Clave (una fila por): `id_centro`, `id_puesto_trabajo`.
Código → texto: `id_centro` → `dim_centro`; `id_puesto_trabajo` → `des_puesto_trabajo`; `id_centro_coste` → `dim_centro_coste`.
Se relaciona con: `dim_centro`, `dim_centro_coste`.

Columnas:
- `id_centro`: Centro Clave. Clave junto con id_puesto_trabajo; texto en dim_centro. Origen: SAP CRHD.WERKS (BW 0PLANT).
- `id_puesto_trabajo`: Puesto de trabajo Clave. Clave junto con id_centro. Origen: SAP CRHD.ARBPL (BW 0WORKCENTER).
- `ref_objeto_puesto`: Número interno del puesto. Enlaza con las operaciones de las órdenes (AFVC.ARBID). Origen: SAP CRHD.OBJID.
- `des_puesto_trabajo`: Puesto de trabajo Texto. En castellano; en BW está vacío. Origen: SAP CRTX.KTEXT.
- `cat_puesto_trabajo`: Clase de puesto de trabajo. Clase de puesto de trabajo (0001, 0003, 0005). Origen: SAP CRHD.VERWE (BW 0WRKCT_CATG).
- `ref_responsable_puesto`: Responsable del puesto. Código de la persona responsable del puesto (DP, JC). Origen: SAP CRHD.VERAN (BW 0WRKCT_RESP).
- `ref_emplazamiento`: Emplazamiento. Ubicación del puesto en la planta. Origen: SAP CRHD.STAND (BW 0PP_LOCAT).
- `typ_maquina`: Tipo de máquina. Tipo de máquina del puesto. Origen: SAP CRHD.MATYP (BW 0MACH_TYP).
- `ref_cualificacion`: Cualificación. Cualificación necesaria para trabajar en el puesto. Origen: SAP CRHD.QUALF (BW 0QUALIFIC).
- `ref_peticion_borrado`: Petición de borrado. X = puesto marcado para borrar. Origen: SAP CRHD.LVORM.
- `dte_inicio_validez`: Fecha válido desde. Fecha desde la que el puesto es válido. Origen: SAP CRHD.BEGDA (BW 0DATEFROM).
- `dte_fin_validez`: Fecha válido hasta. Fecha hasta la que el puesto es válido. Origen: SAP CRHD.ENDDA (BW 0DATETO).
- `id_sociedad_co`: Sociedad CO Clave. Sociedad CO del centro de coste. Origen: SAP CRCO.KOKRS (BW 0CO_AREA).
- `id_centro_coste`: Centro de coste Clave. Centro de coste vigente hoy; texto en dim_centro_coste. Origen: SAP CRCO.KOSTL (BW 0COSTCENTER).
- `aud_usr_modificacion`: Modificado por. Último usuario que modificó los datos básicos. Origen: SAP CRHD.AENAM_GRND (BW 0CHANGEDBY).
- `aud_dte_modificacion`: Fecha de modificación. Última modificación de los datos básicos. Origen: SAP CRHD.AEDAT_GRND (BW 0CH_ON).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_punto_expedicion

Tabla `gold.sap_proxy_dim_punto_expedicion`. Puntos de expedición. Con su texto; en BW 0SHIP_POINT no tiene textos, completado con SAP. Origen: SAP TVST + textos TVSTT (BW 0SHIP_POINT).

Clave (una fila por): `id_punto_expedicion`.
Código → texto: `id_punto_expedicion` → `des_punto_expedicion`; `id_pais` → `dim_pais`.
Se relaciona con: `dim_pais`.

Columnas:
- `id_punto_expedicion`: Punto de expedición Clave. Código del lugar desde el que se expiden las mercancías. Origen: SAP TVST.VSTEL (BW 0SHIP_POINT).
- `des_punto_expedicion`: Punto de expedición Texto. Nombre del punto de expedición. Origen: SAP TVSTT.VTEXT.
- `id_pais`: País Clave. País del punto de expedición; texto en dim_pais. Origen: SAP TVST.ALAND.
- `ref_calendario_fabrica`: Calendario de fábrica. Calendario de días laborables del punto de expedición. Origen: SAP TVST.FABKL.
- `ref_zona_transporte`: Zona de transporte. Zona de salida. Origen: SAP TVST.AZONE.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_ruta

Tabla `gold.sap_proxy_dim_ruta`. Rutas. Rutas de transporte con su texto. Origen: SAP TVRO + textos TVROT (BW 0ROUTE).

Clave (una fila por): `id_ruta`.
Código → texto: `id_ruta` → `des_ruta`.

Columnas:
- `id_ruta`: Ruta Clave. Código de la ruta de transporte de las entregas. Origen: SAP TVRO.ROUTE (BW 0ROUTE).
- `des_ruta`: Ruta Texto. Nombre de la ruta. Origen: SAP TVROT.BEZEI.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_sociedad

Tabla `gold.sap_proxy_dim_sociedad`. Sociedades. Sociedades de SAP con país, moneda y plan de cuentas. Origen: SAP T001 (BW 0COMP_CODE).

Clave (una fila por): `id_sociedad`.
Código → texto: `id_sociedad` → `nam_sociedad`; `id_pais` → `dim_pais`; `ref_plan_cuentas` → `dim_cuenta`.
Se relaciona con: `dim_cuenta`, `dim_pais`.

Columnas:
- `id_sociedad`: Sociedad Clave. Código de la sociedad (ES10…), la empresa legal que lleva contabilidad propia. Origen: SAP T001.BUKRS (BW 0COMP_CODE).
- `nam_sociedad`: Sociedad Texto. Nombre de la sociedad. Origen: SAP T001.BUTXT.
- `id_pais`: País Clave. Texto en dim_pais. Origen: SAP T001.LAND1.
- `ref_moneda_local`: Moneda local. Moneda en que lleva la contabilidad la sociedad. Origen: SAP T001.WAERS (BW 0LOC_CURRCY).
- `ref_plan_cuentas`: Plan de cuentas Clave. Cruza con dim_cuenta. Origen: SAP T001.KTOPL (BW 0CHRT_ACCTS).
- `ref_area_ctrl_creditos`: Área de control de créditos. Área desde la que se controla el crédito de los clientes de la sociedad. Origen: SAP T001.KKBER.
- `ref_variante_ejercicio`: Variante de ejercicio. Define cómo se divide el ejercicio en periodos. Origen: SAP T001.PERIV (BW 0FISCVARNT).
- `id_sociedad_gl`: Sociedad GL Clave. Sociedad del grupo asociada. Origen: SAP T001.RCOMP.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_sociedad_co

Tabla `gold.sap_proxy_dim_sociedad_co`. Sociedades CO. Sociedades de controlling con su moneda, plan de cuentas y variante de ejercicio; en BW estos atributos están vacíos. Origen: SAP TKA01 (BW 0CO_AREA).

Clave (una fila por): `id_sociedad_co`.
Código → texto: `id_sociedad_co` → `nam_sociedad_co`; `ref_plan_cuentas` → `dim_cuenta`.
Se relaciona con: `dim_cuenta`.

Columnas:
- `id_sociedad_co`: Sociedad CO Clave. Código de la sociedad CO, la unidad de controlling (costes e ingresos internos). Origen: SAP TKA01.KOKRS (BW 0CO_AREA).
- `nam_sociedad_co`: Sociedad CO Texto. Nombre de la sociedad CO. Origen: SAP TKA01.BEZEI.
- `ref_moneda`: Moneda. Moneda de la sociedad CO; en BW está vacía. Origen: SAP TKA01.WAERS (BW 0CURRENCY).
- `ref_plan_cuentas`: Plan de cuentas Clave. Cruza con dim_cuenta; en BW está vacío. Origen: SAP TKA01.KTOPL (BW 0CHRT_ACCTS).
- `ref_variante_ejercicio`: Variante de ejercicio. En BW está vacía. Origen: SAP TKA01.LMONA (BW 0FISCVARNT).
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_tiempo

Tabla `gold.sap_proxy_dim_tiempo`. Calendario. Una fila por día de 1950 a 2050, generado en Databricks. Las columnas relativas a hoy (mes actual, año anterior…) se recalculan cada día con la hora de Madrid.

Clave (una fila por): `dte_fecha`.

Columnas:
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

## dim_version

Tabla `gold.sap_proxy_dim_version`. Escenarios. Combinaciones de versión y tipo de registro de la cuenta de resultados (fct_copa) y de versión y tipo de valor de los costes CO (fct_costes_co). Códigos fijos definidos en Databricks; BW no tiene datos maestros.

Clave (una fila por): `ref_version`, `ref_tipo_registro`.
Código → texto: `ref_version` → `des_version`; `ref_tipo_registro` → `des_tipo_registro`.

Columnas:
- `cat_ambito`: Ámbito. COPA = escenarios de fct_copa; CO = escenarios de fct_costes_co. Hay que filtrar por él en cada modelo. Calculado en Databricks.
- `ref_version`: Versión Clave. CO-PA: # real; 000, 001, 002, 005, 010 y 020 plan. CO: 000 real y plan; 001, 002 y 020. Cruza con fct_copa y fct_costes_co. Origen: BW 0VERSION.
- `des_version`: Versión Texto. CO-PA: textos acordados con KH (13-oct-2026); CO: textos de BW.
- `cat_real_plan`: Real o plan. R real, P plan, C compromiso (solo CO).
- `ref_tipo_registro`: Tipo de registro Clave. CO-PA: tipo de registro (BW ZVRGAR). CO: tipo de valor (04, 11, 01, 10, 21, 22). Cruza con ref_tipo_registro de la fct.
- `des_tipo_registro`: Tipo de registro Texto. CO-PA: textos de KH (13-oct-2026); CO: texto del tipo de valor.
- `ref_tipo_valor_bw`: Tipo de valor BW. Solo CO: 010 real, 020 plan, 040 compromisos. Origen: BW 0VTYPE.
- `ref_estadistico`: Estadístico. Solo CO: 1 = estadístico; las queries de BW usan 0. Origen: BW 0VTSTAT.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.

## dim_version_fabricacion

Tabla `gold.sap_proxy_dim_version_fabricacion`. Versiones de fabricación. Combinaciones de material, centro y versión que aparecen en las órdenes, con los datos de MKAL que BW no tiene. Origen: SAP AFPO, PLAF y MKAL (BW 0PRODVERS).

Clave (una fila por): `id_material`, `id_centro`, `id_version_fabricacion`.
Código → texto: `id_material` → `dim_material`; `id_centro` → `dim_centro`; `id_version_fabricacion` → `des_version_fabricacion`.
Se relaciona con: `dim_centro`, `dim_material`.

Columnas:
- `id_material`: Material Clave. Clave junto con el centro y la versión; texto en dim_material. Origen: SAP AFPO y PLAF (BW 0MATERIAL).
- `id_centro`: Centro de producción Clave. Clave junto con el material y la versión; texto en dim_centro. Origen: SAP AFPO y PLAF (BW 0PLANT).
- `id_version_fabricacion`: Versión de fabricación Clave. Código de la versión de fabricación, que indica con qué hoja de ruta y lista de materiales se fabrica el material. Origen: SAP AFPO.VERID y MKAL.VERID (BW 0PRODVERS).
- `ref_en_mkal`: Vigente en SAP. true = la versión sigue en MKAL; false = solo aparece en órdenes antiguas.
- `des_version_fabricacion`: Versión de fabricación Texto. Nombre de la versión de fabricación. Origen: SAP MKAL.TEXT1.
- `dte_inicio_validez`: Válida desde. Fecha desde la que la versión es válida. Origen: SAP MKAL.ADATU.
- `dte_fin_validez`: Válida hasta. Fecha hasta la que la versión es válida. Origen: SAP MKAL.BDATU.
- `typ_hoja_ruta`: Tipo de hoja de ruta. Tipo de hoja de ruta de la versión. Origen: SAP MKAL.PLNTY.
- `ref_grupo_hoja_ruta`: Grupo de hojas de ruta. Grupo de la hoja de ruta (secuencia de operaciones) de la versión. Origen: SAP MKAL.PLNNR.
- `ref_alternativa_hoja_ruta`: Contador de grupo de hoja de ruta. Variante de la hoja de ruta dentro de su grupo. Origen: SAP MKAL.ALNAL.
- `ref_utilizacion_lista_materiales`: Utilización de la lista de materiales. Para qué se usa la lista de materiales (producción, costes…). Origen: SAP MKAL.STLAN.
- `ref_alternativa_lista_materiales`: Alternativa de la lista de materiales. Variante de la lista de materiales (componentes) de la versión. Origen: SAP MKAL.STLAL.
- `qty_tamano_lote_minimo`: Tamaño de lote mínimo. Cantidad mínima de fabricación para la que vale la versión. Origen: SAP MKAL.BSTMI.
- `qty_tamano_lote_maximo`: Tamaño de lote máximo. Cantidad máxima de fabricación para la que vale la versión. Origen: SAP MKAL.BSTMA.
- `ref_bloqueo`: Bloqueo de la versión. Indicador de bloqueo. Origen: SAP MKAL.MKSP.
- `aud_tme_carga`: Fecha de carga. Fecha y hora (UTC) de la última carga de la tabla en Databricks.
