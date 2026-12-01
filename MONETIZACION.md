# 📋 Estrategia de Monetización: PreVuelo SaaS

Este documento define el ciclo de vida de suscripción de los usuarios, desde el proceso manual del MVP hasta la automatización futura con `n8n`.

---

## 💰 Precios (Actualizados 2026)

| Plan | Precio | Facturación |
|------|--------|-------------|
| **Mensual** | **$12.500 ARS** | Mes a mes |
| **Anual** | **$99.000 ARS** | Pago único anual (21% descuento vs mensual) |

---

## 📌 Estado Actual (MVP Manual)
La tabla `users` ya cuenta con los campos necesarios:
- `subscription_status`: `trial` | `active` | `expired`
- `trial_ends_at`: `TIMESTAMP` (fecha fin de prueba)

### Flujo Manual para el Administrador
Cuando un usuario contacta por WhatsApp para pagar:
1.  **Recibir Pago:** El administrador gestiona el cobro por fuera (transferencia, link de pago).
2.  **Activación:** Ejecutar un script SQL (o función manual) en la base de datos:
    ```sql
    UPDATE users 
    SET subscription_status = 'active', 
        trial_ends_at = datetime('now', '+365 days') -- O la fecha que corresponda
    WHERE email = 'usuario@ejemplo.com';
    ```

---

## 🧭 Hoja de Ruta (Preparación para automatización con n8n)

### 1. API Hooks para n8n
Para automatizar esto en el futuro sin modificar la lógica central del SaaS, implementaremos dos endpoints privados en `main.py` que `n8n` llamará mediante un Webhook seguro (con un token simple en el header).

- `POST /api/admin/activate_user`:
    - **Payload:** `{"email": "...", "status": "active", "duration_days": 365, "auth_token": "SECRET_TOKEN"}`
    - **Acción:** `database.update_subscription(...)`

### 2. Pantalla de Planes (`/plans`)
- Ya implementada para informar al usuario sobre su estado y ofrecer el contacto directo (WhatsApp) para la activación manual en esta etapa inicial.
- Muestra ambos planes con precios en ARS y enlaces directos a WhatsApp con mensaje prellenado.

### 3. Integración futura
- Cuando decidamos automatizar, el webhook de MercadoPago disparará un workflow en `n8n`.
- Ese workflow llamará a `/api/admin/activate_user` y enviará un email al usuario confirmando la activación.
