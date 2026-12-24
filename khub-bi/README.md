# Integración KHub BI ↔ Khai

Este pack sigue el patrón de `creative-presenton`:

- Brain crea tools desde el OpenAPI de KHub.
- `auth_type: embed_user` hace que Brain emita un JWT efímero con el usuario
  actual.
- KHub valida ese JWT con `KHAI_EMBED_SECRET` y resuelve el usuario por email.
- Las rutas existentes de modelos semánticos aplican sus permisos normales.
- Las tools reciben la identidad automáticamente. No hay que añadir `_user_id`
  a sus argumentos: ese parámetro no pertenece al OpenAPI de KHub y algunas
  capas de ejecución lo descartan.

## Activación

1. Configura en KHub `KHAI_EMBED_SECRET` con un secreto compartido con Brain.
2. El pack apunta a `https://khub.khlloreda.com/api`. Si cambia el dominio,
   actualiza `spec_url` y `base_url` en `connections/openapi/khub-bi.yaml`.
3. Instala este pack en `brain-packs` y sincronízalo en Brain.
4. Comprueba que se generan las tools `khubbi_*`.
5. Carga `semantic_model_copilot` en la cadena de Khai.

## Consulta de datos

La capability `khub_data_query` se carga automáticamente en el agente
principal de Brain, como `sap_biw_extraction` del pack `infra-biw`. Usa cuatro
tools de solo lectura:

- `khubbi_list_published_queries` con `compact=true`, para recibir el catálogo
  entero. El detalle de una query se pide con `khubbi_get_published_query`.
- `khubbi_get_published_query`
- `khubbi_execute_published_query`
- `khubbi_search_fields`: busca columnas por palabras en el catálogo de KHub y
  en `information_schema` de Databricks. Devuelve tabla, columna, tipo y
  descripción, nunca filas, así que no sirve para contestar una cifra.

Las consultas publicadas son el catálogo de datos que Brain puede consultar.
KHub filtra las que ve cada usuario y añade sus filtros de datos, igual que
en la interfaz. Para que Brain pueda responder sobre un dato nuevo, publica
una consulta en KHub y dale acceso al usuario.

La integración no usa `KH7_SERVICE_KEY`: esa clave queda limitada al flujo de
Presenton y consultas publicadas.

## Guías del modelo

Al instalar el pack se crean siete skills globales (sin agente), igual que
las skills de `infra-biw`. El instalador lee cada `skills/<slug>/SKILL.md`.

`kh_queries_reglas` va en la capability `khub_data_query`, que se carga sola,
porque son las reglas cortas. Las otras seis se abren con `skill_view` cuando
la pregunta lo pide: jerarquías, dimensiones, hechos y vistas, metric views,
queries de BW y diferencias con BW. No van en la capability: juntas ocupan
cientos de miles de caracteres y desplazarían el resto del contexto.

Haki y Khai no comparten base de datos. Hay que instalar o actualizar el pack
en cada entorno. El listado de queries se pide con `compact=true`
para recibirlas todas.

## Crear modelos y queries nuevos

El especialista `khub_semantic_modeler` (capability `semantic_model_copilot`)
resuelve una pregunta sin query publicada: busca los campos, registra en KHub
las tablas de Databricks que falten (`khubbi_register_databricks_table`), crea
el modelo con sus tablas, relaciones y medidas, publica la query
(`khubbi_create_published_query`), la clasifica en el catálogo
(`khubbi_assign_query_to_catalog`) y la ejecuta para comprobarla. Propone el
diseño y espera la confirmación antes de escribir. Publicar exige rol editor o
admin en KHub.

Ninguna tool del pack ejecuta SQL libre ni lee filas de Databricks: las cifras
siempre pasan por una query publicada, con los permisos del usuario.

Desde 0.3.13 los nombres de las tools son los operationId fijos de KHub
(`khubbi_create_published_query`, `khubbi_search_fields`…). Requiere un KHub
con esos operationId desplegado.

Desde 0.3.14 el prompt y la skill no piden `_user_id`: `embed_user` ya propaga
el correo de sesión en cada llamada, también en las tools de lectura y en las
llamadas del especialista. Esto evita reintentos y mensajes sobre un parámetro
que la capa de herramientas no admite.

## Conectar aplicaciones

Desde 0.3.16 Khai crea la clave de KHub de las aplicaciones que construye
(capability `khub_app_connection`). La carga el agente principal cuando la
necesita.

Quién puede usarla se decide en Brain, en Usuarios > Roles y Permisos >
Capacidades: un pack no puede asignar permisos a un rol. Está pensada para Power
User y no para Usuario Estándar. No se añade a ningún agente por defecto, porque
Brain no comprueba el rol en las capabilities por defecto de un agente.

- `khubbi_create_app_key` crea una clave que solo lee las queries indicadas, con
  los permisos de quien la pide. Exige rol editor o admin en KHub.
- `khubbi_list_app_keys`, `khubbi_update_app_key`, `khubbi_rotate_app_key` y
  `khubbi_revoke_app_key` actúan solo sobre las claves de esa persona.
- La clave se guarda en el `.env` del servidor de la aplicación. El resultado de
  la tool que la crea queda en el historial de Brain.
- Un administrador ve y anula todas las claves en KHub, en «Tokens de aplicación».

Orden de activación: despliega primero KHub con estas operaciones, actualiza
después el pack y vuelve a sincronizar la conexión `khubbi` para generar las
cinco tools nuevas.
