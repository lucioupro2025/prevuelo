# 🗺️ Plan Maestro de Desarrollo: Prevuelo SaaS

Este documento establece la hoja de ruta estratégica para evolucionar **Prevuelo** desde una herramienta de cálculo de sesión única en memoria hacia una plataforma **SaaS agrícola multi-usuario** robusta y escalable.

---

## 🎯 Objetivo General
Transformar Prevuelo en una plataforma web en la nube donde agrónomos y pilotos de drones agrícolas puedan registrarse, almacenar sus lotes en formato KML de forma persistente, gestionar configuraciones de aplicación (incluyendo diámetro de gota, viento y costos) y consultar reportes e historiales de campaña.

---

## 📅 Etapas de Desarrollo

### **Etapa 1: Persistencia de Datos y Autenticación (El MVP del SaaS)**
*Objetivo:* Eliminar la limitación de la memoria volátil (`_SESSIONS`) y permitir cuentas de usuario reales con almacenamiento de lotes.
*   **Tareas:**
    1.  Configurar **PostgreSQL / PostGIS** como base de datos principal.
    2.  Diseñar el esquema relacional:
        *   `users`: ID, email, password_hash, role, created_at.
        *   `parcels`: ID, user_id, doc_name, description, kml_raw_content, hectares, geometry_data, created_at.
        *   `reports_history`: ID, parcel_id, parameters_json (precio, ahorro, velocidad, viento, diámetro de gota), metrics_json, created_at.
    3.  Implementar sistema de autenticación (registro, login, sesiones seguras).
    4.  Migrar el flujo actual para que al subir un KML, este se guarde en la base de datos vinculado al usuario activo.

### **Etapa 2: Refinamiento de la API REST y Gestión de Lotes**
*Objetivo:* Modularizar el backend para soportar operaciones CRUD completas sobre los lotes y reportes de los usuarios.
*   **Tareas:**
    1.  Crear endpoints para listar, actualizar y eliminar lotes guardados.
    2.  Proteger todas las rutas de la API mediante autenticación de usuario.
    3.  Permitir el guardado de múltiples configuraciones de cálculo por cada lote.

### **Etapa 3: Integración Visual 3D (Sinergia con KMLEarthPro)**
*Objetivo:* Evolucionar la interfaz visual de un mapa 2D plano a un entorno de globo terráqueo 3D.
*   **Tareas:**
    1.  Incorporar el componente de visualización 3D (Cesium / motor compatible).
    2.  Alinear los polígonos KML con el relieve real del terreno para refinar la altitud de aplicación.
    3.  Representar obstáculos (árboles, postes) en 3D real.

### **Etapa 4: Dashboards de Campaña y Analítica (Inspirado en GeoLens)**
*Objetivo:* Ofrecer valor agregado para flotas de drones y empresas de servicios agrícolas.
*   **Tareas:**
    1.  Desarrollar un panel general (Dashboard) con métricas acumuladas:
        *   Hectáreas totales aplicadas en la temporada.
        *   Ahorro total de caldo y económico generado.
        *   Tiempo total de labor de la flota.
    2.  Sistema de roles (Administrador, Agrónomo, Piloto) para compartir misiones de vuelo y reportes dentro de una misma empresa o equipo.

·Repo 1 :   https://github.com/MapleTechLabs/maple

·Repo 2 :https://github.com/mapconcierge/KMLEarthPro



*Nota: Este plan servirá como guía para las próximas iteraciones de desarrollo del proyecto.*