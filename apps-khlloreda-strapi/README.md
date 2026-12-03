# Pack `apps-khlloreda-strapi`

Consulta de **solo lectura** a la **Intranet Nova** (noticias internas, Comité de Empresa con lectura de PDFs/DOCX adjuntos, novedades del portal y guía de aplicaciones), al **catálogo comercial Nova/SAP**, a **Producteca**, a los **fichajes y horas propias** de GAD y al **menú de comida** (hoy o la semana) vía Strapi.
No expone borradores, páginas de administración, fichajes ni menús de terceros, empresas, empleados externos, CAE ni directorio interno.

| Pieza | Dónde |
|---|---|
| Tools `khlloreda_*` y `khlloreda_intranet_*` | Core del engine (`services/engine/src/tools/domains/khlloreda`) |
| Endpoints `/api/intranet-ai/*` | Strapi Nova (`fuse-lowcode-kh/backend/my-strapi/src/api/intranet-ai`) |
| Capability `khlloreda_apps` | este pack |
| Subagente `khlloreda_assistant` | este pack (`source='pack'`) |
| Conexión `khlloreda-strapi` | Producteca/GAD; el token **no** viaja en git |
| Conexión `khlloreda-nova` | Intranet Nova (`/api/intranet-ai/*` y `/api/productos`); no requiere token (opcional `INTRANET_AI_KEY`) |

## Intranet Nova vs Producteca

- **Intranet Nova** (`khlloreda_intranet_*`): noticias publicadas, comunicados/actas del Comité de Empresa, extracción de texto de PDFs/DOCX adjuntos (con caché de 30 min), novedades del portal y guía de aplicaciones/navegación.
- **Catálogo Nova** (`khlloreda_catalogo_*`): intranet `nova.khlloreda.com/productos`, códigos SAP, EAN, país, PDF de variable logística. Backend `strapinova.khlloreda.com`.
- **Producteca** (`khlloreda_buscar_productos`): laboratorio propio y de competencia (UFI, GHS, SDS, homologaciones). Backend `strapi.khlloreda.com`.

## Instalar en local

1. `PACKS_ALLOW_LOCAL_DIR=true` en `.env` (el compose ya monta `./packs-dev` → `/packs-dev`).
2. Recrear/reiniciar `api`.
3. GUI › Configuración › Packs › **Instalar carpeta** → `/packs-dev/apps-khlloreda-strapi`
   (o `POST /api/v1/packs/install-dir`).
4. Si no está `STRAPI_KHLLOREDA_TOKEN` en el entorno, rellena el token de **solo lectura** en Conexiones OpenAPI (`khlloreda-strapi`). Nova no necesita token (opcionalmente se puede definir `INTRANET_AI_KEY` tanto en Strapi Nova como en Brain Engine).
5. Fichajes/horas (`/api/accesos-horas`, `/api/lista-general`) van **sin** API token (con token dan 500). No hace falta usuario GAD en el engine.
6. Desde Docker, `strapi.khlloreda.com` y `strapinova.khlloreda.com` deben resolver a la LAN (p.ej. `extra_hosts` en `docker-compose.override.yml`).

Publicación posterior: copiar este directorio al monorepo `brain-packs`.
