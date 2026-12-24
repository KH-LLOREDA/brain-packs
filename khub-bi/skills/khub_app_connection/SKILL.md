---
name: khub_app_connection
description: >-
  Crear la clave de KHub de una aplicación y dejar la conexión puesta en su
  servidor. CARGAR SIEMPRE que una aplicación, panel o script creado por Khai
  tenga que leer datos de KHub.
metadata:
  category: data
  agent: null
  display-name: "Conectar una aplicación a KHub"
---

# Conectar una aplicación a KHub

Una aplicación lee KHub con su propia clave (`khub_...`). La clave:

- lee solo las queries publicadas que se indican al crearla;
- aplica los permisos y los filtros de datos de la persona que la crea;
- deja de funcionar si se anula o si esa persona se desactiva en KHub.

Todo el que abra la aplicación ve los datos que ve esa persona. Díselo al
usuario antes de crear la clave, sobre todo si la va a compartir.

## Pasos

1. `khubbi_list_published_queries` con `compact=true`. Elige las queries que
   necesita la aplicación y descarta las que tengan `is_active: false`. Si falta
   un dato, primero hay que publicar su query (`semantic_model_copilot`).
2. `khubbi_get_published_query` de cada una: nombres exactos de dimensiones,
   medidas y `allow_filters`.
3. `khubbi_list_app_keys`: si la aplicación ya tiene clave, reutilízala. Para
   añadir una query usa `khubbi_update_app_key`, que conserva el secreto.
4. Explica qué queries leerá la aplicación y con los permisos de quién. Espera
   la confirmación.
5. `khubbi_create_app_key` con `{name, query_ids}`. `name` es el nombre de la
   aplicación. La respuesta trae `token` una única vez.
6. Guarda la conexión en el proyecto, como se explica abajo.
7. Comprueba que la aplicación recibe datos y cuenta al usuario el nombre de la
   clave y las queries que lee.

La identidad va sola: no pases `_user_id` ni otros parámetros de identidad.

## Dónde va la clave

Añade `.env` a `.gitignore` antes de escribirlo y antes de cualquier
`git add -A`. Después crea `.env`:

```
KHUB_API_URL=https://khub.khlloreda.com/api
KHUB_API_KEY=<token devuelto por khubbi_create_app_key>
```

- La clave la usa solo el servidor de la aplicación. El navegador llama al
  servidor de la aplicación y este llama a KHub. KHub no acepta llamadas
  directas desde el navegador de otra web.
- Una página HTML suelta no puede guardar una clave. Si la aplicación solo tiene
  pantalla, añade un servidor pequeño (FastAPI o Express).
- No escribas la clave en el código, en el HTML, en variables `VITE_`, `NG_` o
  `NEXT_PUBLIC_`, en el README, en los logs ni en el mensaje al usuario.
- Incluye un `.env.example` con `KHUB_API_KEY=` vacío.
- Si creas la clave y otro agente escribe la aplicación, deja tú el `.env` en
  el proyecto e indícale solo los nombres de las variables.

## Llamadas de la aplicación

Cabecera en todas: `Authorization: Bearer <KHUB_API_KEY>`.

- `GET {KHUB_API_URL}/published-queries`: las queries de esta clave.
- `GET {KHUB_API_URL}/published-queries/{id}`: detalle y campos.
- `POST {KHUB_API_URL}/published-queries/{id}/execute`: datos. Cuerpo opcional
  `{dimensions, measures, filters, limit}`, igual que en
  `khubbi_execute_published_query`.

La clave no abre ninguna otra ruta de KHub.

Ejemplo de servidor en Python:

```python
import os

import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

load_dotenv()
app = FastAPI()
VENTAS = "<id de la query>"


@app.get("/api/ventas")
async def ventas(anio: int):
    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            f"{os.environ['KHUB_API_URL']}/published-queries/{VENTAS}/execute",
            headers={"Authorization": f"Bearer {os.environ['KHUB_API_KEY']}"},
            json={"filters": [{"column": "anio", "operator": "eq", "value": anio}]},
        )
    if response.is_error:
        raise HTTPException(502, "KHub no ha devuelto los datos")
    data = response.json()
    return {"table": data["table"], "fields": data["field_metadata"]}
```

`table` trae `columns` y `rows`. `field_metadata` trae el nombre visible y el
formato de cada campo. Publica en el servidor solo las rutas que usa la
aplicación, con el id de la query fijo: una ruta que reenvía cualquier petición
a KHub regala el acceso a quien la abra.

## Errores

- Al crear, 403: hace falta rol editor o admin en KHub. Díselo al usuario.
- Al crear, 409: el nombre ya existe. Busca la clave con `khubbi_list_app_keys`.
- Al crear, 422: una query no existe, está inactiva o el usuario no la ve.
- En la aplicación, 422: lee `detail`, que dice qué campo, medida o valor falla.
  Un filtro lleva un solo valor en `value`; varios valores van en `values` con el
  operador `in`. Los nombres se copian tal cual de `khubbi_get_published_query`.
- En la aplicación, 401: la clave está anulada o se ha generado otra.
- En la aplicación, 403: la query no está en la clave (`khubbi_update_app_key`)
  o quien la creó ya no tiene acceso a ella.

## Cambiar o anular

- Clave perdida o publicada por error: `khubbi_rotate_app_key` y actualiza el
  `.env`. La anterior deja de valer en ese momento.
- Aplicación retirada: `khubbi_revoke_app_key`.
- Pide confirmación antes de las dos: la aplicación deja de recibir datos.
