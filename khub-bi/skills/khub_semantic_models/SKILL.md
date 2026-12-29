---
name: khub_semantic_models
description: >-
  Buscar los campos de un dato en KHub y en Databricks, crear y editar
  modelos semánticos de KHub y publicar la query que lo responde, con la
  identidad delegada del usuario.
metadata:
  category: data
  display-name: "Modelos semánticos KHub"
---

# KHub: de una pregunta nueva a una query publicada

Úsalo cuando el usuario pide un dato que ninguna query publicada tiene, o cuando
pide crear o cambiar un modelo o una query.

## Reglas que no se saltan

- Las cifras solo salen de `khubbi_execute_published_query`. `khubbi_search_fields`
  y `khubbi_list_databricks_tables` devuelven nombres, tipos y descripciones de
  columnas, nunca filas. No digas un número que no venga de una query publicada.
- Trabaja con los identificadores que devuelve KHub; no los inventes.
- Si un concepto no aparece en ninguna columna (por ejemplo «palet americano»),
  dilo. No lo sustituyas por otro campo sin explicarlo y sin que el usuario acepte.
- Antes de escribir, presenta el diseño completo y pide una confirmación. Una
  confirmación vale para todo el diseño; si después cambias algo, vuelve a preguntar.
- No elimines tablas, columnas, relaciones, medidas ni queries sin confirmación explícita.
- Si una escritura falla, explica el error y no la repitas a ciegas.
- La conexión `khubbi` usa `auth_type: embed_user`: Brain delega automáticamente
  el correo de esta sesión en todas las llamadas. No pases `_user_id` ni otros
  parámetros de identidad; no están en el esquema y la capa de tools los descarta.
  No uses ejecución por lotes ni reintentos alternativos para añadir identidad.
- Publicar queries exige rol editor o admin en KHub. Si KHub responde 403, díselo
  al usuario: no es un fallo del diseño.

## Paso 1: ¿ya existe?

1. `khubbi_list_published_queries` con `compact=true`. Si una query cubre el dato,
   úsala (o añade una medida a su modelo) en vez de crear otra.
2. `khubbi_list_semantic_models`: si un modelo ya tiene la tabla de hechos, añade
   ahí las medidas y publica la query sobre ese modelo.

## Conexiones

KHub no tiene conexiones que crear: la conexión a Databricks está configurada
en el servidor y la usan todas las tablas que registras con
`khubbi_register_databricks_table`. Si el usuario pide «crear una conexión» a
Databricks, explícalo y pasa a registrar las tablas. Una fuente que no sea
Databricks (un Excel de SharePoint, un fichero) la da de alta un administrador
desde la pantalla de fuentes de datos de KHub.

## Paso 2: buscar los campos

1. `khubbi_search_fields` con las palabras de negocio y sus sinónimos, sin
   frases largas: `q="stock almacen material"`, `q="unidades palet"`. Repite con
   otras palabras si no sale. Devuelve dos listas:
   - `khub`: columnas ya cargadas en KHub, con `dataset_id`, los modelos que las
     usan y las queries publicadas sobre ese dataset.
   - `databricks`: columnas del esquema `gold` que aún no están en KHub, con
     `table_type` y `registered_dataset_id` si la tabla ya está registrada.
2. Confirma el significado en la guía del modelo con `skill_view`:
   `kh_queries_hechos` (tablas `fct_` y `vw_cubo_*`), `kh_queries_dimensiones`
   (`dim_`, claves y textos), `kh_queries_metric_views`, `kh_queries_bw`.
   Mira sobre todo si la medida es una foto (stock), si se puede sumar y qué
   filtros fijos necesita (versión, tipo de registro, sociedad).
3. Elige tablas `gold.sap_proxy_*` o `gold.vw_cubo_*`. No uses una metric view
   (`table_type` `METRIC_VIEW`, nombres `gold.mv_*`) como tabla: usa la tabla o
   vista base que cita su descripción. No uses `gold.vw_fct_copa_bai` (restringida).

## Paso 3: proponer el diseño

Explica al usuario, en español y sin jerga:

- tabla de hechos y dimensiones (con sus claves),
- medidas (qué suman y con qué condiciones),
- filtros fijos y filtros que podrá cambiar,
- nombre de la query y área del catálogo,
- lo que no se puede responder con los datos que hay.

Espera la confirmación.

## Paso 4: crear

1. Tablas que faltan: `khubbi_register_databricks_table` con
   `{name, table_name: "gold.<tabla>", description}`. Devuelve el `id` del dataset
   y sus columnas; si vuelve sin columnas, la tabla no es legible desde KHub: para.
2. Modelo: `khubbi_create_semantic_model` con `{name, technical_name, description}`.
   `technical_name` en minúsculas, con letra inicial y sin espacios.
3. Tablas del modelo: `khubbi_add_table_to_model` con `{dataset_id, role, alias}`.
   Una sola tabla `fact` (alias `F_<NOMBRE>`) y las dimensiones (`D_<NOMBRE>`).
4. Claves compuestas y nombres visibles: `khubbi_update_model_table` con
   `calculated_columns` y `column_metadata`. `calculated_columns` sustituye la
   lista entera: manda todas las columnas calculadas de la tabla a la vez.
   `column_metadata` se fusiona por columna: manda solo las columnas que cambian;
   cada una sustituye su ficha entera (`display_name`, `description`,
   `format_string`…), así que incluye también los campos que quieres conservar.
   Las demás columnas no se tocan, y una columna con valor `null` pierde su ficha.
   En una columna calculada puedes usar `TRIM(LEADING '0' FROM columna)` para
   comparar códigos sin los ceros de la izquierda.
   Clave compuesta: `CONCAT(CAST(id_sociedad_co AS STRING), '-', CAST(id_centro_coste AS STRING))`,
   con el mismo nombre y la misma fórmula en el hecho (`fk_…`) y en la dimensión
   (`pk_…`). Separa con `'-'`; `'|'` no se acepta.
5. Relaciones: `khubbi_create_relationship` con `from_table_id` = la dimensión,
   `from_column` = su clave, `to_table_id` = el hecho, `to_column` = la clave del
   hecho, `cardinality: "1:N"`, `cross_filter_direction: "single"` y, si ayuda,
   `description`. `khubbi_update_relationship` cambia solo los campos que mandes;
   `description: ""` la borra.
6. Medidas: `khubbi_create_model_measure`. El formato que se ve lo deciden las
   reglas de formato de KHub por el nombre del campo (`coste*`, `importe*`,
   `amt_*` salen como importe con 2 decimales en euros; `pct_*` como porcentaje):
   elige el `name` de la medida con eso en cuenta. `format_type` es informativo;
   para euros usa `currency_eur`.
   - Suma simple: `{name, display_name, description, measure_type: "base", column, aggregation: "sum", columns_used: [column]}`.
   - Suma con condición: `measure_type: "calculated"`, `expression`
     `CASE WHEN <condiciones> THEN <columna> ELSE 0 END`, `depends_on: []` y
     `columns_used` con todas las columnas que aparecen. Las condiciones solo
     admiten `=`, `<>`, `<`, `>`, `<=`, `>=`, `AND`, `OR`, `IS NULL` y literales.
     No admiten paréntesis, `IN`, `LIKE`, `BETWEEN`, funciones ni comas.
     Para varios valores usa `OR`; para un rango de códigos, `>=` y `<=` con los
     ceros a la izquierda.
   - Fórmula sobre otras medidas: `measure_type: "calculated"`, `expression` con
     sus nombres, `depends_on` con esos nombres. Solo `+ - * /` y `ABS`.
     Un cociente solo tiene sentido al nivel que indique la guía (por material,
     por mes…): publícalo con esa dimensión en la query.
   - `name` es técnico (minúsculas y `_`); `display_name` es el nombre visible.
7. Query: `khubbi_create_published_query`:

```json
{
  "name": "Stock de producto terminado",
  "technical_name": "stock_producto_terminado",
  "description": "Qué responde, de qué tabla sale y qué filtros lleva.",
  "dataset_id": "<dataset_id de la tabla fact>",
  "spec": {
    "table": "",
    "dimensions": ["id_centro", "id_material", "D_Material.des_material"],
    "measures": [{"column": "stock_unidades", "aggregation": "sum", "alias": "Stock (unidades)"}],
    "filters": [
      {"column": "id_material", "operator": "gte", "value": "000000000000500000"},
      {"column": "id_material", "operator": "lte", "value": "000000000000599999"}
    ],
    "limit": 10000
  },
  "allow_filters": [{"column": "id_centro", "operators": ["eq", "in"]}],
  "shape": {"category": "id_material", "values": ["Stock (unidades)"]}
}
```

   - `spec.measures[].column` es el `name` de la medida del modelo; `alias`, su `display_name`.
   - Un campo del hecho va por su nombre; uno de una dimensión, como `Alias.columna`.
   - `spec.filters` son filtros fijos (operadores `eq`, `neq`, `in`, `not_in`,
     `gt`, `gte`, `lt`, `lte`, `like`, `is_null`, `is_not_null`).
   - `allow_filters` lista lo que el usuario podrá filtrar después.
   - Para un código y su texto, pon los dos en `dimensions`. KHub los publica como un solo campo: la clave queda en `name` y el texto en `text_column`. Al comprobar la query, cuenta esa pareja como un campo.
8. Catálogo: `khubbi_list_catalog_categories` y `khubbi_assign_query_to_catalog`
   con `{display_name, description, category_id, tags, functional_owner}`.

## Paso 5: comprobar y contar

1. `khubbi_get_semantic_model` y `khubbi_get_published_query`: revisa tablas,
   relaciones, medidas y campos.
2. `khubbi_execute_published_query` con `limit` pequeño y una o dos dimensiones.
   Si da error o todo 0, revisa claves, filtros y condiciones antes de decir que
   está lista.
3. Resume al usuario: nombre e id del modelo y de la query, qué mide, filtros
   fijos, lo que no cubre y el resultado de la comprobación.

## Editar un modelo existente

1. `khubbi_get_semantic_model` para los `model_id`, `table_id` y nombres actuales.
2. Explica el cambio y pide confirmación.
3. Ejecuta la tool específica, nunca una llamada HTTP inventada.
4. Vuelve a leer el modelo y confirma el resultado.
5. Para cambios de transformación, respeta el orden de los pasos.

## Borrar

Con confirmación explícita y en este orden: quita la query del catálogo
(`khubbi_assign_query_to_catalog` sin categoría), bórrala
(`khubbi_delete_published_query`), borra el modelo (`khubbi_delete_semantic_model`)
y, por último, el dataset (`khubbi_delete_dataset`). Borrar un dataset exige rol
admin en KHub y solo lo desactiva: la tabla de Databricks no se toca. Si KHub
responde 409, el dataset aún tiene modelos o queries: díselo al usuario y no
uses `force=true` sin que lo pida. No borres datasets que no hayas creado tú
en la conversación o que el usuario no haya nombrado.
