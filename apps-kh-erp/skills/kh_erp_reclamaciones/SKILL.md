---
name: kh_erp_reclamaciones
description: >-
  Qué hacer en KH ERP con el documento que envía un cliente (nota de cargo, factura rectificativa, albarán corregido): distinguir una reclamación sobre una factura nuestra de un cargo comercial, comprobarla y abonarla.
metadata:
  category: erp
  agent: erp_sales
  display-name: "KH ERP: reclamaciones de clientes"
---

# KH ERP: reclamaciones de clientes

## Leer el documento

Saca, tal como está escrito: quién lo emite y su NIF (a veces solo aparece en el pie o en el logotipo), número y fecha del
documento, factura nuestra que cita, pedido y albarán, cada línea (código, EAN, descripción, cantidad, precio, descuentos,
importe), base, IVA y total, y el motivo.

- Solo quien recibe el mensaje ve las imágenes. **Si lo encargas a otro agente, pásale la transcripción completa**, no un
  resumen, y di qué no se lee bien.
- **Transcribe solo lo que está escrito.** Un dato que el documento no trae (NIF, tipo de IVA, vencimiento, forma de pago) no se pone ni
  se supone: el ERP lo calcula o se pregunta. Si en un mensaje posterior ya no ves el documento, usa solo lo que quedó escrito en
  la conversación y pide que lo adjunten otra vez si falta algo.
- El signo depende de cómo lo emita: un «abono» negativo del cliente y una «nota de cargo» positiva piden lo mismo.
- No des por bueno un número corregido a mano, tachado o borroso: compruébalo con la factura.
- Las líneas que no cobran nada (importe cero, unidades recibidas de otra referencia) no se abonan; cuéntalas.

## Qué tipo de documento es

| Reclamación sobre una factura | Cargo comercial |
|---|---|
| Cita una factura, un albarán o un pedido nuestro | Cita un acuerdo, un periodo o una campaña |
| Mercancía que no llegó, llegó de menos o rota; precio o descuento mal facturado | Rappel, publicidad, folleto, gama, cabeceras, logística, aportaciones |
| Se abona contra la factura: esta guía, `erp_sales` | Se liquida contra lo provisionado: `kherp_postChargeInvoice`, `erp_finance` |

Si no está claro, enseña lo que has leído y pregunta. Si trae las dos cosas, sepáralas.

## Resolver una reclamación

1. **Factura**: `kherp_getInvoiceClaims` con el número que cita (también vale el del sistema anterior). Da el cliente, las
   posiciones con lo facturado y lo que queda por reclamar. El cliente es el de la factura, no hace falta buscarlo por el nombre;
   si no se parece al emisor, dilo.
   Si no aparece, prueba `kherp_findInvoices` con parte del número, el pedido del cliente o su nombre. Si tampoco, **para**: di que
   esa factura no está en el ERP y enseña lo que has leído. No la cambies por otra parecida ni hagas un abono suelto.
2. **¿Ya está resuelta?** Mira `claims` y `otherCredits`. Si alguno cita este documento o tiene el mismo importe, enséñalo y no
   sigas hasta que el usuario lo aclare.
3. **Líneas**: relaciona cada una con su posición por EAN, material o descripción y ponle motivo.
   - `quantity + unit`: no recibido. Usa la unidad base o una alternativa publicada para el material; si el cliente cuenta cajas,
     indica su `unit`, sin inventar una presentación. Si omites `unit`, `quantity` se interpreta en la unidad base devuelta por
     la ficha de la reclamación, no en la unidad histórica de la factura. Muestra la equivalencia base antes de confirmar.
   - `price`: facturado de más. `price` es el precio neto correcto en la `unit` de esa misma línea (o en base si falta `unit`),
     con todos los descuentos aplicados; si el documento solo da el importe, `amount`. Si afecta a parte de las unidades, indica
     `quantity` y, cuando proceda, `unit`. No confundas un precio por caja con un precio por unidad base ni derives el importe
     desde un precio base redondeado.
   - Si falta mercancía y además el precio está mal, son dos líneas de la misma posición.
4. **Comprueba**: la suma de las líneas tiene que dar la base del documento. Si solo hay un importe global, calcula con la factura qué
   cantidades lo explican. Si no cuadra, revisa primero lo que has leído.
5. `kherp_simulateInvoiceClaim` con `reference` (número del documento), `claimDate` y `claimedAmount` (la base, en positivo). Enseña
   por línea el motivo, la cantidad y el importe, el total con IVA y la diferencia (`difference`): positiva, reclama más de lo que
   sale con nuestra factura. Unos céntimos son redondeo; si es más, explícalo y pregunta si se abona lo calculado.
   Con `sameReference`, avisa: puede ser un duplicado, o un documento que reclama varias facturas (una operación por factura).
6. Con el visto bueno, `kherp_postInvoiceClaim` con los mismos datos.

- **Lo no recibido vuelve al stock**: se supone que no llegó a salir o que volvió. Si se perdió o se rompió en el transporte, avisa de
  que habrá que darlo de baja en stock después.
- **Que el cliente lo diga no lo prueba.** Resume qué lo respalda (albarán firmado, corregido a mano, nada) y deja la decisión al
  usuario. En un precio, di qué descuentos llevaba la factura (`kherp_getSalesOrder`) y cuál pide el cliente.
- **Límites**: el ERP no deja abonar más de lo que queda de una posición ni el mismo documento dos veces en una factura. No lo
  rodees con un pedido de abono (CR).
- **Anular**: `kherp_cancelInvoiceClaim`. Deshace los abonos y la entrada en stock. No anules sus facturas de abono una a una.

Las cantidades facturadas, reclamadas y pendientes devueltas por el ERP están en unidad base. Consulta
`orderQuantity/orderUnit/orderUnitFactor` para conocer la presentación histórica y conserva su factor al reclamar en esa misma
unidad, aunque las alternativas actuales del material hayan cambiado.
