---
name: khlloreda-apps-usage
description: Cómo consultar el contenido de la intranet Nova (noticias, Comité de Empresa, PDFs adjuntos, novedades y aplicaciones), el catálogo Nova/SAP, Producteca, fichajes/horas y el menú en solo lectura.
metadata:
  display-name: "Intranet Nova, GAD, menú y Producteca"
  category: data
---

# Intranet Nova, Producteca, GAD fichajes y menú (solo lectura)

Hay **dos** backends Strapi:

| App | Conexión | Qué hay |
|---|---|---|
| Intranet Nova | `khlloreda-nova` | Noticias, Comité de Empresa (+ PDFs adjuntos), Novedades, Aplicaciones/navegación, Catálogo comercial SAP (`/productos`) |
| Producteca / GAD / comedor | `khlloreda-strapi` | Laboratorio (UFI, GHS, SDS), fichajes propios, menú de comedor |

Las tools son Python del engine (`khlloreda_*`), no se generan desde el spec OpenAPI.

## Intranet Nova (Noticias, Comité de Empresa, PDFs, Novedades y Aplicaciones)
- `khlloreda_intranet_buscar(query, tipo?, limite?)` — búsqueda unificada en noticias, comité, novedades y aplicaciones. Empieza aquí ante preguntas generales sobre la intranet o RRHH.
- `khlloreda_intranet_noticias(query?, categoria?, desde?, hasta?, limite?)` — lista o busca noticias publicadas y vigentes.
- `khlloreda_intranet_ver_noticia(noticia_id)` — texto completo y lista de adjuntos (`adjuntos[].url`) de una noticia.
- `khlloreda_intranet_comite(query?, categoria?, desde?, hasta?, limite?)` — lista o busca comunicados, actas y avisos del Comité de Empresa.
- `khlloreda_intranet_ver_comite(comite_id)` — texto completo y adjuntos de una publicación del Comité.
- `khlloreda_intranet_leer_adjunto(url, nombre?, buscar?, pagina_inicio?, max_paginas?)` — extrae el texto de un PDF/DOCX/TXT adjunto (con caché de 30 min). Úsala proactivamente si la respuesta está en un adjunto (calendario laboral, actas, convenio, guías). En documentos largos, usa `buscar`.
- `khlloreda_intranet_novedades(query?, tipo?, solo_importantes?, limite?)` — novedades y mejoras del portal Nova.
- `khlloreda_intranet_aplicaciones(query?, familia?, solo_favoritas?)` — guía de aplicaciones corporativas del usuario y secciones/enlaces del portal Nova.

### Flujo recomendado para preguntas sobre la intranet
1. Buscar con `khlloreda_intranet_buscar` (o la tool concreta de noticias/comité/novedades/aplicaciones).
2. Si hace falta detalle completo, abrir con `khlloreda_intranet_ver_noticia` / `khlloreda_intranet_ver_comite`.
3. Si hay PDFs/DOCX adjuntos relevantes, leerlos directamente con `khlloreda_intranet_leer_adjunto`.
4. Citar siempre título, fecha y enlace al portal (`portalUrl`). Nunca inventar políticas internas no encontradas.

## Cuándo usar cada catálogo de productos
- **Nova** (`khlloreda_catalogo_*`): código SAP, EAN, país de mercado, descripción comercial, **variable logística (PDF)**. Es lo que se ve en `nova.khlloreda.com/productos`.
- **Producteca** (`khlloreda_buscar_productos` / `ver_producto`): ficha de laboratorio (UFI, GHS, pH, eficacia). Si piden "Antical GHS" o "UFI", usa Producteca.

## Nova (catálogo comercial SAP)
- `khlloreda_catalogo_buscar(query?, pais?)` — búsqueda (código, descripción, EAN, país). Por defecto FERT/HAWA y K0/K2, igual que la web.
- `khlloreda_catalogo_ver(codigo)` — ficha por `productCode` (pesos, volumen, grupo de envase, EAN).
- `khlloreda_catalogo_variable_logistica(ean?, codigo?)` — PDF de variable logística. El EAN se resuelve a código SAP; el PDF de Nova solo existe por código.

## Producteca
- `khlloreda_buscar_productos(query?, pais?, tipo?, origen?, supermercado?, ghs?)` — fichas de laboratorio. `origen`: `propio` (KH-7/Lloreda) o `competencia`.
- `khlloreda_ver_producto(id)` — ficha (GHS, composición, pH, eficacia).
- `khlloreda_buscar_mpqs(query?, tipo?, incluir_obsoletos?)` — materias primas; por defecto sin obsoletos.
- `khlloreda_buscar_documentos(query?, tipo?, pais?)` — SDS/TDS/COA/certificados. Por defecto sin obsoletos ni internos. `tipo`: `sds`, `tds`, `coa`, `certificado`.
- `khlloreda_ver_documento(id)` — URL del PDF si existe.
- `khlloreda_buscar_homologaciones(query?, estado?, proveedor?)` — fórmulas homologadas.
- `khlloreda_ver_homologacion(id)` — ficha de homologación.
- `khlloreda_listar_comparativas(estado?)` / `khlloreda_ver_comparativa(id)` — comparativas y resultado.

Tipos de producto de laboratorio: `bano`, `cocina`, `hogar`, `ropa`, `bbq`, `muebles`, `otros`.

## GAD (solo fichajes del usuario logueado)
- `khlloreda_fichajes(periodo?, desde?, hasta?)` — fichajes y horas (hoy, ayer, semana, mes o rango). No admite nombre.

## Comedor (solo el menú del usuario logueado)
- `khlloreda_menu_hoy()` — menú de hoy (primero, segundo, postre).
- `khlloreda_menu_semana()` — pedido de toda la semana (lun–jue). No admite email ajeno.

## Pautas
- Empieza por buscar; usa `ver` / `catalogo_ver` solo para el detalle.
- No inventes datos. No vuelques JSON crudo ni `sapData`.
- Si piden crear/editar/borrar: la integración es solo consulta.
- Si piden fichajes o menú de otra persona, empresas, CAE o directorio: rechaza con claridad.
- Error de conexión: DNS interno de `strapi.khlloreda.com` / `strapinova.khlloreda.com`, o token de Producteca en Conexiones.
