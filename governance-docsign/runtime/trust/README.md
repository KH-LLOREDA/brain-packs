# Raíces de confianza para firmantes

Solo se aceptan firmas cuyo certificado encadene con estas raíces. `fingerprints.txt` fija la huella SHA-256 (DER) de cada fichero y el servicio no arranca si un `.pem` no figura en él.

| Fichero | Sujeto | Origen | SHA-256 |
| --- | --- | --- | --- |
| `ac_raiz_dnie_2.pem` | AC RAIZ DNIE 2 (Dirección General de la Policía) | https://www.dnielectronico.es/ZIP/ACRAIZ-DNIE2.zip | `c5c380eb…126c11` |
| `ac_raiz_fnmt_rcm.pem` | AC RAIZ FNMT-RCM | https://www.sede.fnmt.gob.es (AC_Raiz_FNMT-RCM_SHA256.cer) | `ebc5570c…9b93fa` |

Las CA intermedias (`../intermediates`: AC DNIE 004/005/006 y AC FNMT Usuarios) solo ayudan a construir la cadena cuando AutoFirma no la incluye; no son anclas de confianza.

Para añadir otra raíz (por ejemplo, una CA corporativa cualificada), copia su PEM aquí y añade su huella a `fingerprints.txt`.
