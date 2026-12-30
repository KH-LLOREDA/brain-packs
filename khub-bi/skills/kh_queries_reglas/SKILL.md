---
name: kh_queries_reglas
description: >-
  Reglas obligatorias del modelo de datos de KH en Databricks: códigos y textos, versiones, costes que no se suman y cómo consultar una metric view. Leer antes de interpretar campos o medidas.
metadata:
  category: data
  agent: null
  display-name: "Reglas de queries KH"
---

# Reglas generales para construir queries sobre los datos de KH en Databricks

> Generado a partir de la documentación del modelo (descripciones acordadas con KH, metric views y queries de BW validadas). 

Ficheros de esta carpeta:
- `00_reglas_generales.md`: este fichero. Leer siempre primero.
- `01_jerarquias.md`: jerarquías de dimensiones (cliente, producto, organización, tiempo, costes…) y de métricas (cuenta de resultados).
- `02_dimensiones.md`: cada tabla `dim_` con su clave, sus columnas y las parejas código–texto.
- `03_hechos_y_vistas.md`: cada tabla de hechos (`fct_`), `vw_fct_copa`, `vw_fct_copa_bai` y las vistas de cubo (`vw_cubo_*`).
- `04_metric_views.md`: cada metric view con sus dimensiones y medidas.
- `05_queries_bw.md`: cada query de BW replicada: filtros, filas/columnas y la medida de Databricks que corresponde a cada una.
- `06_bw_vs_databricks.md`: qué había en BW y cómo está en Databricks, con el motivo de cada diferencia (documentación).

## Dónde están los datos

- Catálogo `khlloreda-catalog-<entorno>` (dev o pro), esquema `gold` para todo lo que se consulta.
- Tablas de dimensiones: `gold.sap_proxy_dim_<nombre>`. En estos documentos se citan como `dim_<nombre>`.
- Tablas de hechos: `gold.sap_proxy_fct_<nombre>` (citadas como `fct_<nombre>`).
- Vistas:
  - `gold.vw_fct_copa`: cuenta de resultados hasta Margen comercial.
  - `gold.vw_fct_copa_bai`: hasta el BAI. ACCESO RESTRINGIDO: no usarla salvo que el usuario tenga permiso.
  - `gold.vw_cubo_<cubo>`: una por cubo de BW.
- Metric views: `gold.mv_<nombre>`. Se consultan con `MEASURE(<medida>)` y `GROUP BY` de las dimensiones; no admiten `SELECT *`.

## Nombres de columna (prefijos)

- `id_`: código de una entidad que tiene (o tendrá) dimensión (cliente, material, sociedad…).
- `des_`: texto o descripción de un código. `nam_`: nombre de una persona u objeto (cliente, sociedad, centro, proveedor).
- `ref_`: código o atributo sin dimensión propia. `gru_`: grupo. `typ_`: tipo. `cat_`: categoría u origen de la fila. `flg_`: indicador (X o vacío).
- `amt_`: importe. `qty_`: cantidad. `num_`: número (año, mes, días…). `rat_`: porcentaje o ratio. `dte_`: fecha. `tme_`: fecha y hora.
- `aud_`: auditoría (fecha de carga, usuario de creación).
- La descripción de cada columna empieza por su nombre legible hasta el primer punto. «X Clave» indica un código y «X Texto», su texto; «Texto en …» dice dónde está el texto de un código.

## Reglas al construir una query

1. **Código y texto siempre juntos.** Para cada código (`id_`, `ref_`, `gru_`, `typ_` con «Clave») traer también su texto: la columna `des_`/`nam_` de la misma tabla o la de la `dim_` que indica «Texto en …». En las metric views, la dimensión `<código>_texto` va al lado de cada código.
   En una query publicada las dos columnas son un solo campo. En `field_metadata` la clave es `name` y `source_column`; el texto va en `text_column` de esa misma entrada (`orden` con `orden_texto`, `id_material` con `des_material`, `material` con `material_texto`). El resultado trae las dos columnas. Quien consume la query (OnlyOffice, Presenton, Khai) elige si muestra la clave, el texto o los dos. Al publicar, incluye las dos columnas en `dimensions`. Al responder, presenta la pareja como un dato. Si pides solo una de las dos, la ejecución devuelve las dos.
   Cada entrada de `field_metadata` trae `format`, el formato estándar que se edita en KHub (menú Formatos). `kind` dice el tipo: `integer`, `decimal`, `percent`, `year`, `month_number`, `month_name`, `year_month`, `week`, `date` o `text`. `decimals` es el número de decimales y `thousands`, si lleva separador de miles. Los valores llegan sin formatear: un `percent` es una fracción (0,4278 se muestra 42,78 %); los años no llevan separador; los códigos conservan los ceros. Las filas ya vienen en orden de calendario (año, mes, semana, fecha), tanto con el número como con el nombre del mes.
2. **Códigos con ceros a la izquierda**, como en SAP: material 18 caracteres (`'000000000000503031'`), cliente 10 (`'0000001727'`), centro de coste y clase de coste 10, orden 12. Filtrar con los ceros o comparar con `ltrim('0', …)`.
3. **Sociedad**: ES10 es KH Lloreda España (la principal); PT10, Portugal. Las queries de BW casi siempre filtran ES10.
4. **Versión (CO-PA y plan)**: `#` real, `000` previsión (plan revisado), `001` objetivo (plan), `010` obsoleta. Filtrar siempre la versión: sumar versiones distintas no tiene sentido.
5. **Tipo de registro (CO-PA, `ref_tipo_registro`)**: F facturación, B finanzas (rappels de finanzas, abonos), C/D otros, H; `#` en las filas de ventas estimadas. «Unidades facturadas» = solo F.
6. **Mes cerrado y mes abierto.** El último mes cerrado no es el mes anterior al de hoy. Los primeros días de cada mes el anterior sigue abierto hasta que se actualiza ZTABMA. No uses `dim_tiempo.ref_mes_cerrado`: marca cerrado todo mes anterior al actual y no mira esa tabla.
   La tabla que se actualiza es `silver.sap_proxy_ztabma`, una sola fila: año en `VANO` y mes en `VMES`. Ese valor va copiado en cada fila de los hechos (`num_anio_cerrado`, `num_mes_cerrado`) y de las metric views (`anio_cerrado`, `mes_cerrado`). Un mes está cerrado si es el año `anio_cerrado` y `mes <= mes_cerrado`. Todos los meses posteriores al último cerrado están abiertos, aunque en el calendario ya hayan terminado. El mes en curso es el de la fecha de hoy. Saca el último mes cerrado de los datos (`anio_cerrado` y `mes_cerrado`); no lo deduzcas de la fecha de hoy.
   **En las queries publicadas**, el mes cerrado son las dimensiones **Año del mes cerrado** (`num_anio_cerrado`) y **Mes cerrado** (`num_mes_cerrado`) de «Cuenta de resultados». Antes de separar meses reales y estimados, ejecuta esa query con esas dos dimensiones y una sola medida, y usa el valor que devuelve. No deduzcas el cierre de los meses en que la venta neta estimada o las Uds. Est. dejan de ser 0, de una medida calculada ni de otra query: las estimadas tienen datos también en meses ya cerrados. Si ninguna query a la que tienes acceso trae el mes cerrado, dilo y pregunta al usuario cuál es antes de dar el acumulado.
   En un mes cerrado, las unidades son las reales (`qty_unidades_totales`, o `qty_unidades_facturadas` si la query de BW solo cuenta el tipo F) y la venta neta es `amt_venta_neta`. En un mes abierto, las unidades son `qty_unidades_estimadas` y la venta neta es `amt_venta_neta_estimada`. En una metric view, `MEASURE(unidades_totales)` o `MEASURE(unidades_facturadas)` y `MEASURE(venta_neta)` si el mes está cerrado; `MEASURE(unidades_estimadas_restringidas)` y `MEASURE(venta_neta_estimada)` si está abierto. En un mes abierto, suma solo los materiales que empiezan por 5 (regla 15).
   En las queries publicadas, las unidades estimadas son la columna **Uds. Est.** (por ejemplo, en «Seguimiento de clientes por venta neta» o en las de cuenta de resultados). La columna **UN EST** de «Seguimiento mensual de clientes» no son unidades estimadas: es la cantidad de pedido (`qty_pedido_sd`). No la uses como unidades estimadas. En diciembre de 2026, en Chile, UN EST da 201.566 y Uds. Est. da 617.457.
   **Una sola cifra por mes.** Mes cerrado: solo unidades reales y venta neta. Mes abierto: solo Uds. Est. y venta neta estimada. Responde con una sola tabla del mes. En un mes abierto no enseñes las facturadas hasta hoy, ni en otra tabla ni en otra columna, salvo que el usuario las pida.
   **Acumulado del año.** Los meses cerrados van con unidades totales y venta neta. Cada mes abierto, desde el siguiente al último cerrado hasta el mes en curso incluido, va con unidades estimadas y venta neta estimada. No sumes los meses posteriores al mes en curso. Ejemplos, con el último mes cerrado en octubre:
   - Hoy es noviembre: enero–octubre real, más noviembre estimado.
   - Hoy es diciembre: enero–octubre real, más noviembre y diciembre estimados. Noviembre no es real hasta que `mes_cerrado` pase a 11.
7. **Material restringido** (`flg_restringido`): material del 300000 al 599999 o sin material, sin las cajas 304646 y 305057. `flg_restringido_portes`: lo mismo más FLETE (900070) y FOB+Insurance (900068). Las filas «restringidas» de la cuenta de resultados de BW usan estos filtros. Las unidades y la venta neta estimadas filtran más: solo los materiales que empiezan por 5 (regla 15).
8. **Medidas que NO se suman tal cual**:
   - **Coste de la venta**: CR si es mayor que 0 y, si no, CE, decidido **mes a mes** y después sumado. Agrupar siempre por mes antes de sumar. Lo mismo para los márgenes que lo usan (margen bruto, de distribución, comercial).
   - **Porcentajes, unitarios y ratios** (`pct_`, `_unidad`, `_botella`, coeficientes): calcularlos sobre los totales del grupo (numerador sumado / denominador sumado), nunca sumarlos ni promediarlos.
   - **Fotos** (stock, necesidades MRP, pedidos en cartera): no sumar entre fechas de foto; quedarse con una fecha.
9. **Cuenta de resultados por debajo de Margen comercial** (solo en `vw_fct_copa_bai`, restringida):
   - Margen explotación = Margen comercial − `amt_total_gastos_departamento`.
   - BAI = Margen comercial − `amt_total_bajo_margen_comercial`.
   - Los márgenes se calculan en la herramienta (dependen del coste mes a mes); no son columnas.
10. **Moneda**: los importes están en la moneda de la sociedad (EUR para ES10) salvo que la descripción diga otra cosa (`ref_moneda`).
11. **Fechas**: los hechos con fecha diaria cruzan con `dim_tiempo` por la fecha cuya descripción dice «Cruza con dim_tiempo» (normalmente `dte_fecha`). CO-PA (`fct_copa`, `vw_fct_copa`) va por año y mes (`num_anio`, `num_mes`). Ejercicio = año natural en KH.
12. **Datos de prueba y obsoletos**: no usar la versión 010; los campos marcados como «obsoleto» o «siempre 0» en su descripción no tienen datos.
13. **Países.** No hay una dimensión de país de la venta. El país está dentro del grupo de vendedores (`des_grupo_vendedores`; en las metric views, `grupo_vendedores_texto`): en nacional el texto es el vendedor y en exportación es el país. Para sacar solo los países, filtra el segmento a exportación (`des_segmento` o `segmento_texto`). Sin ese filtro salen también los vendedores nacionales.
14. **Segmento de las estimadas.** Las unidades estimadas (`qty_unidades_estimadas` y las medidas `unidades_estimadas_*`) y la venta neta estimada (`amt_venta_neta_estimada` y las medidas `venta_neta_estimada*`) ya traen su segmento en la columna **Segmento estimado** (`ref_segmento_estimado`, con su texto `des_segmento_estimado`) de la query «Cuenta de resultados». Agrupa y filtra por esa columna. No la calcules a partir de la oficina de ventas, el grupo de vendedores ni la marca: no crees ninguna columna «Segmento OV» ni otra clasificación propia. En las filas de estimadas, el segmento estimado coincide con `ref_segmento`; si una query no tiene `ref_segmento_estimado`, usa su `ref_segmento` (Segmento) para estas medidas.
15. **Unidades estimadas, venta neta estimada y material.** Solo cuentan los materiales cuyo código, sin los ceros de la izquierda, empieza por 5 (por ejemplo, 500123). Todos los demás quedan fuera y no suman ni unidades ni venta neta: los que empiezan por 3 (como el expositor 305656), por 9 o por cualquier otro dígito.
    Este filtro es más estricto que el de material restringido (regla 7, del 300000 al 599999). `unidades_estimadas_restringidas`, `qty_unidades_estimadas`, la venta neta estimada y la columna **Uds. Est.** de las queries publicadas todavía traen materiales que empiezan por 3. Pon el filtro siempre, también cuando la cifra sale de una query publicada.
    - En SQL: `TRIM(LEADING '0' FROM material) LIKE '5%'` (o `id_material`; el código lleva ceros hasta 18 caracteres). No uses `ltrim(material, '0')`: en Databricks devuelve cadena vacía.
    - En una query publicada: pide la columna de material (`id_material`) en la misma ejecución que las Uds. Est. o la venta neta estimada, junto con las demás dimensiones (segmento estimado, mes…). Quita las filas cuyo código sin ceros no empiece por 5 y suma después. No des el total que devuelve la query sin material: aunque las Uds. Est. cuadren, la venta neta estimada cambia (en diciembre de 2026, ES10, 4.125.725,69 € sin el filtro y 4.091.151,43 € con él).
    - Lo mismo en el acumulado del año: la venta neta estimada de cada mes abierto se suma con este filtro.
    - Antes de responder, comprueba que en el detalle no queda ningún material que empiece por un dígito distinto de 5. Si queda alguno, quítalo y vuelve a sumar.

## Otras reglas de BW que se mantienen

- **Impuestos e impuesto de plásticos**: solo el punto verde de 2023 (año fijo en BW); el de plásticos es el 85 % y solo en objetivo. En 2024 y después dan 0.
- **Dos variantes de margen** en las queries de cuenta de resultados: OLD (venta neta sin restringir − tasas ZTASCAN − coste mes a mes) y simplificado (venta neta restringida − tasas y cánones de la query − coste simplificado). Cada query usa una (ver `05_queries_bw.md`).
- **Filtros fijos de cada query**: no son medidas; van en el `WHERE` (ver `05_queries_bw.md`).

## Cómo se consulta una metric view

Una metric view no guarda datos: guarda la definición de las medidas y calcula al consultar. Siempre `MEASURE()` en las
medidas y `GROUP BY` de las dimensiones; los filtros, en el `WHERE`. Las medidas que BW calcula mes a mes (coste de la
venta y márgenes) o por material (precios) se agrupan también por esa dimensión y se suman fuera.

```sql
SELECT mes, material, material_texto, MEASURE(venta_neta)
FROM gold.mv_cuenta_resultados
WHERE anio = 2025 AND version = '#'
GROUP BY mes, material, material_texto
```
