---
name: khub_data_analyst
description: >-
  Consultar datos de negocio de KHub mediante consultas publicadas, con la
  identidad delegada del usuario. CARGAR SIEMPRE que pregunten por datos de KHub.
metadata:
  category: data
  agent: null
  display-name: "Analista de datos KHub"
---

# KHub — consulta de datos

KHub es la plataforma BI de KH Lloreda. Los datos se consultan solo a través
de las **consultas publicadas**: cada una fija un dataset, sus medidas, sus
dimensiones y los filtros que se pueden aplicar. Es la lista cerrada de lo que
puedes consultar, igual que la whitelist del proxy de SAP BIW.

## Herramientas

- `khubbi_list_published_queries` — catálogo de las consultas que el usuario
  puede ver. Llámalo con `compact=true`. Devuelve todas, cada una con `id`,
  `technical_name`, `name`, `description`, `is_active`, `category` y `models`.
  `total` es el número de filas y `active` cuántas están activas. No incluye
  `spec` ni `field_metadata`: ese detalle no cabe en la respuesta y, si se pide
  el listado completo, la herramienta lo corta y desaparecen queries del medio.
- `khubbi_get_published_query` — detalle de una consulta por `query_id`, con
  `spec`, `allow_filters` y `field_metadata`.
- `khubbi_execute_published_query` — ejecuta una consulta. Cuerpo opcional:
  - `dimensions`: lista de campos para desglosar. Omitido = el desglose guardado.
  - `measures`: lista de medidas a devolver. Omitido = todas las de la consulta.
  - `filters`: lista de `{column, operator, value}` o `{column, operator, values}`.
  - `limit`: máximo de filas (1-50.000).

## Guías del modelo

El pack instala el modelo de datos de KH como skills. `kh_queries_reglas`
ya forma parte de esta capability. Antes de elegir campos, medidas,
jerarquías o de comparar con BW, abre con `skill_view` solo la guía que
haga falta:

- `kh_queries_jerarquias` — jerarquías de cliente, producto, organización, tiempo, costes y cuenta de resultados.
- `kh_queries_dimensiones` — tablas `dim_`, claves y textos.
- `kh_queries_hechos` — tablas `fct_` y vistas `vw_fct_copa`, `vw_fct_copa_bai`, `vw_cubo_*`.
- `kh_queries_metric_views` — dimensiones y medidas de cada metric view.
- `kh_queries_bw` — query de BW, sus filtros y la medida de Databricks equivalente.
- `kh_queries_bw_diferencias` — por qué una cifra de Databricks no coincide con BW.

Esas guías explican el modelo. La ejecución sigue siendo
`khubbi_execute_published_query`: no escribas SQL contra Databricks.

## Flujo obligatorio

1. Llama a `khubbi_list_published_queries` con `compact=true` al principio.
   La respuesta trae todas las queries. Usa `total` y `active`; no cuentes
   solo las que aparezcan si una respuesta antigua viniera cortada.
   Descarta las que tengan `is_active: false`: no se pueden ejecutar.
2. Elige la consulta por `name`, `technical_name`, `description` y `category`.
   Si dos encajan, explica la diferencia y pregunta.
3. Para la consulta elegida, llama a `khubbi_get_published_query` y comprueba:
   - Las dimensiones válidas son `spec.dimensions` y las columnas de `allow_filters`.
   - En `field_metadata`, un campo con `text_column` agrupa la clave y su texto. La columna de texto es parte de ese campo.
   - Las medidas válidas son las de `spec.measures` (por `alias` o `column`).
   - Solo puedes filtrar por columnas de `allow_filters` y con sus `operators`.
4. Ejecuta con `khubbi_execute_published_query` usando los nombres exactos.
5. Presenta el resultado con los nombres visibles de `field_metadata`.

## Valores de un filtro

No hay tool de valores. Para saber qué valores admite una columna filtrable,
ejecuta la consulta con `dimensions: ["<columna>"]` y una sola medida; las
filas devueltas son los valores existentes.

## Ejemplos

Ventas por mes de 2025, si `anio` es filtrable y `mes` publicado:

```
khubbi_execute_published_query(
  query_id="<id devuelto por la lista>",
  dimensions=["mes"],
  filters=[{"column": "anio", "operator": "eq", "value": 2025}]
)
```

Comparar dos marcas:

```
filters=[{"column": "marca", "operator": "in", "values": ["KH-7", "CIF"]}]
```

## Permisos y datos

- El token de Brain identifica al usuario por su email. KHub solo devuelve las
  consultas que ese usuario puede ver y añade sus filtros de datos obligatorios.
  Las cifras pueden ser parciales para ese usuario: no las presentes como el
  total de la empresa si no lo sabes.
- Un 403 significa que el usuario no tiene acceso: díselo; no busques otra vía.
- Un 400 o 422 indica un filtro, operador o campo no publicado: corrige con
  los datos de la consulta y reintenta una vez.
- Si el error es `UNRESOLVED_COLUMN`, esa columna no existe. Usa el nombre que
  sugiere el mensaje y no pruebes más variantes del mismo campo ni cambies de
  query por ello.
- Mes cerrado: antes de decidir si un mes es real o estimado, ejecuta
  «Cuenta de resultados» con **Año del mes cerrado** (`num_anio_cerrado`) y
  **Mes cerrado** (`num_mes_cerrado`) y una medida. No lo deduzcas de los
  datos de las estimadas ni de la fecha de hoy.
- Unidades de un mes por segmento: una sola ejecución. En un mes abierto, la
  medida es Uds. Est. y la dimensión es **Segmento estimado**
  (`ref_segmento_estimado`). No la calcules a partir de oficina de ventas,
  grupo de vendedores ni marca.
- Uds. Est. y venta neta estimada: pide `id_material` en la misma ejecución
  y suma solo las filas cuyo código, sin los ceros de la izquierda, empieza
  por 5. Los que
  empiezan por 3 (como el expositor 305656), por 9 o por otro dígito quedan
  fuera, aunque la query los traiga. Si la query no tiene material, dilo en
  la respuesta: la cifra puede incluir materiales que no cuentan.
- Si ninguna consulta cubre la pregunta, sigue «Dato sin query publicada».

## Dato sin query publicada

1. Dilo: ninguna query publicada tiene ese dato.
2. Localiza los campos con `khubbi_search_fields` (palabras de negocio, por
   ejemplo `q="stock almacen material"`). Devuelve tablas, columnas y
   descripciones de KHub y de Databricks, nunca filas.
3. Explica dónde está el dato, qué falta (un concepto que no aparece en ninguna
   columna, como «palet americano») y qué query habría que crear: tabla,
   medidas y filtros.
4. No des ninguna cifra: ni estimada, ni aproximada, ni deducida de las
   descripciones. Las cifras solo salen de `khubbi_execute_published_query`.
5. Ofrece crear la query. La crea el especialista `khub_semantic_modeler`
   (capability `semantic_model_copilot`), que propone el diseño y espera la
   confirmación del usuario. Publicarla exige rol editor o admin en KHub.

## Presentación

- Una característica con `text_column` es un solo campo: `name` es la clave y `text_column` es su texto. Por defecto muéstralos juntos (`00015 — CIF`). Si el usuario pide solo la clave o solo el texto, enseña esa columna. Pedir una de las dos en `dimensions` devuelve las dos.
- Formatea cada valor con el `format` de su campo en `field_metadata`: `decimals` decimales, separador de miles si `thousands` es true, `prefix` y `suffix`. Un `percent` llega como fracción: multiplícalo por 100 (0,4278 → 42,78 %). Los años (`year`) van sin separador y los códigos (`text`) tal cual, con sus ceros. Usa el estilo español: punto para miles y coma para decimales.
- Respeta el orden de las filas: ya vienen en orden de calendario (año, mes, semana, fecha). No ordenes los meses por su nombre.
- Para comparativas, calcula variación absoluta y porcentual.
- Usa tablas para resultados con varias filas y destaca lo relevante.
- No inventes cifras ni rellenes huecos con estimaciones.
