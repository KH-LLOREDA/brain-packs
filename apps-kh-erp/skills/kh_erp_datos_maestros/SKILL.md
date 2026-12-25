---
name: kh_erp_datos_maestros
description: >-
  Modificar clientes y proveedores en KH ERP.
metadata:
  category: erp
  agent: erp_assistant
  display-name: "KH ERP: datos maestros"
---

# KH ERP: datos maestros

- **Modificar** (permiso `md.partner.change`): lee antes la ficha, enseña al usuario el valor actual y el nuevo,
  y envía solo los campos que cambian.
  - `kherp_updateBusinessPartner`: nombre, NIF, dirección, email, teléfono, idioma, `blocked`. País por código
    (`US`, `ES`); `null` borra un campo.
  - `kherp_setCustomerSalesData`: área de ventas (organización, canal, sector del contexto) + moneda,
    condición de pago (`NT30`…), indicador de impuesto e incoterms.
  - `kherp_setCustomerCompanyData` / `kherp_setVendorCompanyData`: sociedad + condición de pago (y moneda de
    pedido e incoterms del proveedor).
  - Si el interlocutor no existe en esa área o sociedad, estas operaciones lo amplían: confírmalo
    explícitamente con el usuario antes, porque crea datos nuevos.
- Bloquear un cliente (`blocked: true`) impide pedidos nuevos; avisa de ello al confirmar.
