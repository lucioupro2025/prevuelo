"""
Gestor de Base de Datos para Prevuelo SaaS
==========================================

Maneja la conexión y operaciones de base de datos para usuarios y persistencia.
Por defecto en desarrollo local utiliza SQLite ('prevuelo.db').
Preparado para conectarse a MySQL / MariaDB (Hostinger) mediante configuración.
"""

import math
import os
from datetime import datetime, timedelta
import sqlite3

# Intento importar MySQL; si no está disponible (local sin driver), queda en None.
try:
    import pymysql
    HAS_MYSQL = True
except Exception:
    HAS_MYSQL = False


DB_PATH = os.environ.get("SQLITE_PATH", "").strip() or os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "prevuelo.db"
)


# ----------------------------------------------------------------------
# Helpers de configuración
# ----------------------------------------------------------------------
def _parse_mysql_dsn():
    """
    Construye un diccionario de conexión a partir de variables de entorno
    esperadas para Hostinger (o cualquier MariaDB/MySQL):
      MYSQL_HOST, MYSQL_PORT, MYSQL_USER, MYSQL_PASSWORD, MYSQL_DB
    Si alguna falta, devuelve None para forzar uso de SQLite local.
    """
    host = os.environ.get("MYSQL_HOST", "").strip()
    port = int(os.environ.get("MYSQL_PORT", "3306"))
    user = os.environ.get("MYSQL_USER", "").strip()
    pwd = os.environ.get("MYSQL_PASSWORD", "").strip()
    db = os.environ.get("MYSQL_DB", "").strip()

    if not (host and user and db):
        return None

    return {
        "host": host,
        "port": port,
        "user": user,
        "password": pwd,
        "db": db,
        "charset": "utf8mb4",
        "cursorclass": pymysql.cursors.DictCursor if HAS_MYSQL else None,
    }


# ----------------------------------------------------------------------
# Conexión a la base de datos (elige SQLite local o MySQL remoto)
# ----------------------------------------------------------------------
def get_db_connection():
    """
    Retorna una conexión a la base de datos con acceso por nombre de columna.
    Prueba MySQL primero (si vienen las env vars); si falla o falta, usa SQLite local.
    """
    # Intentar MySQL si están configuradas todas las variables necesarias
    dsn = _parse_mysql_dsn()
    if dsn and HAS_MYSQL:
        try:
            conn = pymysql.connect(**dsn)
            return conn
        except Exception as exc:
            print(f"Aviso: no se pudo conectar a MySQL ({exc}); fallback a SQLite local.")

    # Fallback: SQLite local
    db_dir = os.path.dirname(os.path.abspath(DB_PATH))
    if db_dir:
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ----------------------------------------------------------------------
# Inicialización de esquemas (tabla `users` con migración automática)
# ----------------------------------------------------------------------
def init_db():
    """Crea las tablas necesarias si no existen y aplica migraciones automáticas."""
    conn = get_db_connection()
    cursor = conn.cursor()

    if HAS_MYSQL and _parse_mysql_dsn():
        # --- Modo MySQL ---------------------------------------------------
        # Tabla de Usuarios
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                email VARCHAR(255) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                full_name VARCHAR(255) NOT NULL,
                phone VARCHAR(50),
                role VARCHAR(50) DEFAULT 'agronomo',
                subscription_status TEXT DEFAULT 'trial',
                trial_ends_at DATETIME,
                is_admin TINYINT(1) DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Migración automática si faltan columnas
        cursor.execute("DESCRIBE users")
        _rows = cursor.fetchall()
        existing_cols = [
            (r.get("Field") if isinstance(r, dict) else r[0]) for r in _rows
        ]
        if "subscription_status" not in existing_cols:
            cursor.execute("ALTER TABLE users ADD COLUMN subscription_status TEXT DEFAULT 'trial'")
        if "trial_ends_at" not in existing_cols:
            cursor.execute("ALTER TABLE users ADD COLUMN trial_ends_at DATETIME")
        if "is_admin" not in existing_cols:
            cursor.execute("ALTER TABLE users ADD COLUMN is_admin TINYINT(1) DEFAULT 0")
        if "phone" not in existing_cols:
            cursor.execute("ALTER TABLE users ADD COLUMN phone VARCHAR(50)")

        # Tabla de Lotes / Parcelas
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS parcels (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                user_id BIGINT NOT NULL,
                name VARCHAR(255) NOT NULL,
                description TEXT,
                kml_content TEXT NOT NULL,
                hectares REAL DEFAULT 0.0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # Tabla de Reportes e Historiales guardados
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reports_history (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                parcel_id BIGINT NOT NULL,
                user_id BIGINT NOT NULL,
                parameters_json LONGTEXT NOT NULL,
                metrics_json LONGTEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (parcel_id) REFERENCES parcels(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        conn.commit()
        conn.close()
        print("Base de datos MySQL inicializada correctamente.")
        return

    # --- Modo SQLite local ----------------------------------------------
    # Tabla de Usuarios
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT NOT NULL,
            phone TEXT,
            role TEXT DEFAULT 'agronomo',
            subscription_status TEXT DEFAULT 'trial',
            trial_ends_at TIMESTAMP,
            is_admin INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Migración automática si la tabla ya existía sin las nuevas columnas
    cursor.execute("PRAGMA table_info(users)")
    existing_cols = [row[1] for row in cursor.fetchall()]
    if "subscription_status" not in existing_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN subscription_status TEXT DEFAULT 'trial'")
    if "trial_ends_at" not in existing_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN trial_ends_at TIMESTAMP")
    if "is_admin" not in existing_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER DEFAULT 0")
    if "phone" not in existing_cols:
        cursor.execute("ALTER TABLE users ADD COLUMN phone TEXT")

    # Tabla de Lotes / Parcelas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS parcels (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            description TEXT,
            kml_content TEXT NOT NULL,
            hectares REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # Tabla de Reportes e Historiales guardados
    if HAS_MYSQL and _parse_mysql_dsn():
        # --- Modo MySQL ---------------------------------------------------
        # ... (código existente de users y parcels) ...
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reports_history (
                id BIGINT AUTO_INCREMENT PRIMARY KEY,
                parcel_id BIGINT NOT NULL,
                user_id BIGINT NOT NULL,
                hectares REAL DEFAULT 0.0,
                total_liters REAL DEFAULT 0.0,
                cost_savings_usd REAL DEFAULT 0.0,
                application_time_hours REAL DEFAULT 0.0,
                parameters_json LONGTEXT NOT NULL,
                metrics_json LONGTEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (parcel_id) REFERENCES parcels(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        
        # Migración para columnas de métricas en MySQL
        cursor.execute("DESCRIBE reports_history")
        cols = [r.get("Field") if isinstance(r, dict) else r[0] for r in cursor.fetchall()]
        for col, dtype in [
            ("hectares", "REAL DEFAULT 0.0"),
            ("total_liters", "REAL DEFAULT 0.0"),
            ("cost_savings_usd", "REAL DEFAULT 0.0"),
            ("application_time_hours", "REAL DEFAULT 0.0")
        ]:
            if col not in cols:
                cursor.execute(f"ALTER TABLE reports_history ADD COLUMN {col} {dtype}")
                
    else:
        # --- Modo SQLite --------------------------------------------------
        # ... (código existente) ...
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reports_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                parcel_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                hectares REAL DEFAULT 0.0,
                total_liters REAL DEFAULT 0.0,
                cost_savings_usd REAL DEFAULT 0.0,
                application_time_hours REAL DEFAULT 0.0,
                parameters_json TEXT NOT NULL,
                metrics_json TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (parcel_id) REFERENCES parcels(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # Migración para columnas de métricas en SQLite
        cursor.execute("PRAGMA table_info(reports_history)")
        cols = [row[1] for row in cursor.fetchall()]
        for col in ["hectares", "total_liters", "cost_savings_usd", "application_time_hours"]:
            if col not in cols:
                cursor.execute(f"ALTER TABLE reports_history ADD COLUMN {col} REAL DEFAULT 0.0")

    conn.commit()
    conn.close()
    print("Base de datos SQLite inicializada correctamente.")


# ----------------------------------------------------------------------
# Operaciones sobre parcelas (KML por usuario)
# ----------------------------------------------------------------------
def save_parcel(user_id, name, description, kml_content, hectares):
    """Guarda un nuevo lote vinculado al usuario. Retorna el id del lote creado."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO parcels (user_id, name, description, kml_content, hectares) VALUES (?, ?, ?, ?, ?)",
        (user_id, name, description, kml_content, hectares),
    )
    parcel_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return parcel_id


def update_parcel(parcel_id, user_id, name, description):
    """Actualiza el nombre y descripción de un lote del usuario. Retorna True si se modificó."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE parcels SET name = ?, description = ? WHERE id = ? AND user_id = ?",
        (name, description, parcel_id, user_id),
    )
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def delete_parcel(parcel_id, user_id):
    """Elimina un lote del usuario (en cascada borra su historial de reportes). Retorna True si se eliminó."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM parcels WHERE id = ? AND user_id = ?", (parcel_id, user_id))
    affected = cursor.rowcount
    conn.commit()
    conn.close()
    return affected > 0


def get_user_parcels(user_id):
    """Lista todos los lotes de un usuario, ordenados por fecha de creación (más reciente primero)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, user_id, name, description, hectares, created_at FROM parcels WHERE user_id = ? ORDER BY created_at DESC, id DESC",
        (user_id,),
    )
    parcels = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return parcels


def get_latest_parcel_by_user(user_id):
    """Obtiene el último lote cargado por el usuario con su contenido KML."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM parcels WHERE user_id = ? ORDER BY created_at DESC, id DESC LIMIT 1",
        (user_id,),
    )
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_parcel(parcel_id, user_id):
    """Obtiene un lote (con contenido KML) verificando que pertenezca al usuario."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM parcels WHERE id = ? AND user_id = ?", (parcel_id, user_id))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_parcel_report_history(parcel_id, user_id, limit=10):
    """Retorna el historial de reportes de un lote (sin JSON gigante, solo timestamps y métricas clave)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT id, parameters_json, metrics_json, created_at
           FROM reports_history
           WHERE parcel_id = ? AND user_id = ?
           ORDER BY created_at DESC, id DESC LIMIT ?""",
        (parcel_id, user_id, limit),
    )
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


def save_report_history(parcel_id, user_id, parameters_json, metrics_json, hectares=0.0, total_liters=0.0, cost_savings_usd=0.0, application_time_hours=0.0):
    """Guarda un reporte calculado en el historial del lote."""
    conn = get_db_connection()
    cursor = conn.cursor()
    if HAS_MYSQL and _parse_mysql_dsn():
        cursor.execute(
            """INSERT INTO reports_history 
               (parcel_id, user_id, hectares, total_liters, cost_savings_usd, application_time_hours, parameters_json, metrics_json) 
               VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
            (parcel_id, user_id, hectares, total_liters, cost_savings_usd, application_time_hours, parameters_json, metrics_json),
        )
    else:
        cursor.execute(
            """INSERT INTO reports_history 
               (parcel_id, user_id, hectares, total_liters, cost_savings_usd, application_time_hours, parameters_json, metrics_json) 
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (parcel_id, user_id, hectares, total_liters, cost_savings_usd, application_time_hours, parameters_json, metrics_json),
        )
    conn.commit()
    conn.close()


def get_user_aggregated_stats(user_id):
    """Retorna las métricas acumuladas de campaña para el usuario."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """SELECT 
               COALESCE(SUM(hectares), 0.0) as total_hectares,
               COALESCE(SUM(total_liters), 0.0) as total_liters,
               COALESCE(SUM(cost_savings_usd), 0.0) as total_savings_usd,
               COALESCE(SUM(application_time_hours), 0.0) as total_hours,
               COUNT(id) as total_reports
           FROM reports_history
           WHERE user_id = ?""",
        (user_id,),
    )
    row = cursor.fetchone()
    conn.close()
    if not row:
        return {"total_hectares": 0.0, "total_liters": 0.0, "total_savings_usd": 0.0, "total_hours": 0.0, "total_reports": 0}
    if isinstance(row, dict):
        return row
    return {
        "total_hectares": row[0],
        "total_liters": row[1],
        "total_savings_usd": row[2],
        "total_hours": row[3],
        "total_reports": row[4],
    }


def is_admin(user_id):
    """Verifica si un usuario tiene privilegios de administrador."""
    user = get_user_by_id(user_id)
    if not user:
        return False
    user_dict = dict(user) if hasattr(user, "keys") else user
    return bool(user_dict.get("is_admin", 0))


def get_admin_stats():
    """Retorna métricas globales de la plataforma para el panel de administración."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Usuarios totales y por tipo de suscripción
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE subscription_status = 'trial'")
    trial_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE subscription_status IN ('pro', 'active')")
    pro_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM users WHERE subscription_status = 'enterprise'")
    enterprise_users = cursor.fetchone()[0]

    # Lotes y hectáreas totales
    cursor.execute("SELECT COUNT(*), COALESCE(SUM(hectares), 0.0) FROM parcels")
    parcels_row = cursor.fetchone()
    total_parcels = parcels_row[0]
    total_hectares = parcels_row[1]

    # Reportes generados (hoy, 7 días, 30 días)
    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0).strftime("%Y-%m-%d %H:%M:%S")
    week_ago = (now - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
    month_ago = (now - timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")

    ph = "%s" if (HAS_MYSQL and _parse_mysql_dsn()) else "?"

    cursor.execute(f"SELECT COUNT(*) FROM reports_history WHERE created_at >= {ph}", (today_start,))
    today_reports = cursor.fetchone()[0]

    cursor.execute(f"SELECT COUNT(*) FROM reports_history WHERE created_at >= {ph}", (week_ago,))
    week_reports = cursor.fetchone()[0]

    cursor.execute(f"SELECT COUNT(*) FROM reports_history WHERE created_at >= {ph}", (month_ago,))
    month_reports = cursor.fetchone()[0]

    conn.close()

    return {
        "users": total_users,
        "trial": trial_users,
        "pro": pro_users,
        "enterprise": enterprise_users,
        "parcels": total_parcels,
        "hectares": round(float(total_hectares), 2),
        "today": today_reports,
        "week": week_reports,
        "month": month_reports,
    }


# ----------------------------------------------------------------------
# Operaciones sobre usuarios
# ----------------------------------------------------------------------
def check_user_access(user):
    """
    Evalúa si el usuario tiene acceso permitido al SaaS:
    - 'active': suscripción paga activa.
    - 'trial': período de prueba (máximo 15 días desde registro).
    Retorna (is_allowed, days_left, message).
    """
    if not user:
        return False, 0, "Usuario no encontrado."

    status = user["subscription_status"] if "subscription_status" in user.keys() else "trial"
    if status == "active":
        return True, None, "Suscripción activa"

    trial_ends = user["trial_ends_at"] if "trial_ends_at" in user.keys() else None
    if not trial_ends:
        # Por defecto 15 días si no tenía
        return False, 0, "Período de prueba no configurado."

    if isinstance(trial_ends, str):
        try:
            trial_dt = datetime.fromisoformat(trial_ends)
        except ValueError:
            trial_dt = datetime.strptime(trial_ends, "%Y-%m-%d %H:%M:%S")
    else:
        trial_dt = trial_ends

    from datetime import datetime as _dt_now  # avoid import conflict
    now = _dt_now.utcnow()
    diff = trial_dt - now
    if diff.total_seconds() > 0:
        days_left = max(1, math.ceil(diff.total_seconds() / 86400))
        return True, days_left, f"Prueba gratuita: {days_left} día(s) restante(s)"
    else:
        return (
            False,
            0,
            "Tu período de prueba de 15 días ha finalizado. Por favor, comunícate con soporte para activar tu suscripción comercial.",
        )


def create_user(email: str, password: str, full_name: str, phone: str, role: str = "agronomo"):
    """
    Registra un nuevo usuario con 15 días de prueba gratuita.
    Retorna (user_id, None) en éxito o (None, error_msg) en caso de error.
    """
    email = (email or "").strip().lower()
    full_name = (full_name or "").strip()
    phone = (phone or "").strip()

    if email and "@" not in email:
        return None, "Correo electrónico inválido."
    if not password or len(password) < 6:
        return None, "La contraseña debe tener al menos 6 caracteres."
    if not full_name:
        return None, "El nombre completo es requerido."
    if not phone:
        return None, "El número de teléfono es requerido."
    if len(_normalize_phone(phone)) < 6:
        return None, "Ingresá un teléfono válido (mínimo 6 dígitos)."
    if role not in {"agronomo", "piloto", "empresa"}:
        return None, "Seleccioná un perfil de operación."

    # El email es opcional: si no lo cargan, se genera uno interno con el teléfono
    # (el email es el identificador único de la tabla, no el dato de contacto).
    if not email:
        email = f"tel{_normalize_phone(phone)}@prevuelo.local"

    # El teléfono es obligatorio y único: se usa también para iniciar sesión.
    if get_user_by_phone(phone):
        return None, "Ese número de teléfono ya se encuentra registrado."

    from werkzeug.security import generate_password_hash

    password_hash = generate_password_hash(password)
    # 15 días exactos de prueba gratuita
    from datetime import datetime as _dt, timedelta as _td

    trial_ends_at = _dt.utcnow() + _td(days=15)
    trial_ends_str = trial_ends_at.strftime("%Y-%m-%d %H:%M:%S")

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if HAS_MYSQL and _parse_mysql_dsn():
            cursor.execute(
                """INSERT INTO users 
                   (email, password_hash, full_name, phone, role, subscription_status, trial_ends_at, is_admin) 
                   VALUES (%s, %s, %s, %s, %s, 'trial', %s, 0)""",
                (email, password_hash, full_name, phone, role, trial_ends_str),
            )
        else:
            cursor.execute(
                """INSERT INTO users 
                   (email, password_hash, full_name, phone, role, subscription_status, trial_ends_at, is_admin) 
                   VALUES (?, ?, ?, ?, ?, 'trial', ?, 0)""",
                (email, password_hash, full_name, phone, role, trial_ends_str),
            )
        conn.commit()
        user_id = cursor.lastrowid
        return user_id, None
    except Exception as exc:  # Incluye email duplicado
        text = str(exc)
        if "Duplicate" in text or "UNIQUE" in text or "unique" in text:
            return None, "El correo electrónico o el teléfono ya se encuentran registrados."
        return None, f"Error al registrar usuario: {exc}"
    finally:
        conn.close()


def ensure_admin_user(email: str, password: str, full_name: str = "Administrador", phone: str = ""):
    """Crea o promueve un usuario administrador activo a partir de variables de entorno."""
    email = (email or "").strip().lower()
    if not email or not password:
        return None

    from werkzeug.security import generate_password_hash

    password_hash = generate_password_hash(password)
    ph = "%s" if (HAS_MYSQL and _parse_mysql_dsn()) else "?"
    existing = get_user_by_email(email)

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        if existing:
            uid = _row_value(existing, "id", 0)
            cursor.execute(
                f"UPDATE users SET password_hash = {ph}, is_admin = 1, subscription_status = 'active' WHERE id = {ph}",
                (password_hash, uid),
            )
            conn.commit()
            return uid

        clean_phone = (phone or "").strip() or None
        if clean_phone and get_user_by_phone(clean_phone):
            clean_phone = None

        cursor.execute(
            f"""INSERT INTO users
               (email, password_hash, full_name, phone, role, subscription_status, trial_ends_at, is_admin)
               VALUES ({ph}, {ph}, {ph}, {ph}, 'empresa', 'active', NULL, 1)""",
            (email, password_hash, (full_name or "Administrador").strip(), clean_phone),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def _normalize_phone(phone: str) -> str:
    """Deja solo dígitos y un '+' inicial para comparar teléfonos."""
    phone = (phone or "").strip()
    has_plus = phone.startswith("+")
    digits = "".join(ch for ch in phone if ch.isdigit())
    return ("+" + digits) if has_plus else digits


def _row_value(row, key: str, index: int):
    """Lee un campo de una fila que puede ser dict, sqlite3.Row o tupla."""
    try:
        return row[key]
    except Exception:
        pass
    try:
        return row[index]
    except Exception:
        return None


def get_user_by_phone(phone: str):
    """Busca un usuario por su teléfono (comparando solo dígitos)."""
    normalized = _normalize_phone(phone)
    if not normalized:
        return None
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE phone IS NOT NULL")
    rows = cursor.fetchall()
    conn.close()
    for row in rows:
        if _normalize_phone(_row_value(row, "phone", 0) or "") == normalized:
            return row
    return None


def get_user_by_email(email: str):
    """Busca un usuario por su email."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email.strip().lower(),))
    user = cursor.fetchone()
    conn.close()
    return user


def get_user_by_id(user_id: int):
    """Busca un usuario por su ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, email, full_name, role, subscription_status, trial_ends_at, is_admin, created_at FROM users WHERE id = ?",
        (user_id,),
    )
    user = cursor.fetchone()
    conn.close()
    return user


def list_all_users():
    """Lista todos los usuarios (para el panel de administracion)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, email, full_name, phone, role, subscription_status, trial_ends_at, created_at FROM users ORDER BY created_at DESC"
    )
    rows = cursor.fetchall()
    conn.close()
    return rows


def set_user_subscription(user_id: int, new_status: str):
    """
    Cambia el estado de suscripcion de un usuario.
    new_status: 'trial' | 'active' | 'pro' | 'enterprise' | 'suspended'.
    Si pasa a 'trial', reinicia trial_ends_at a 15 dias desde ahora.
    Retorna True si se actualizo, False si no existe.
    """
    valid = {"trial", "active", "pro", "enterprise", "suspended"}
    if new_status not in valid:
        raise ValueError(f"Estado de suscripcion invalido: {new_status}")

    conn = get_db_connection()
    cursor = conn.cursor()
    if new_status == "trial":
        trial_ends = (datetime.utcnow() + timedelta(days=15)).strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "UPDATE users SET subscription_status = ?, trial_ends_at = ? WHERE id = ?",
            (new_status, trial_ends, user_id),
        )
    else:
        cursor.execute(
            "UPDATE users SET subscription_status = ? WHERE id = ?",
            (new_status, user_id),
        )
    conn.commit()
    updated = cursor.rowcount
    conn.close()
    return updated > 0


def delete_user(user_id: int):
    """Elimina un usuario y sus datos asociados (lotes e historial). Retorna True si existía."""
    ph = "%s" if (HAS_MYSQL and _parse_mysql_dsn()) else "?"
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(f"DELETE FROM reports_history WHERE user_id = {ph}", (user_id,))
        cursor.execute(f"DELETE FROM parcels WHERE user_id = {ph}", (user_id,))
        cursor.execute(f"DELETE FROM users WHERE id = {ph}", (user_id,))
        deleted = cursor.rowcount
        conn.commit()
        return deleted > 0
    finally:
        conn.close()


def verify_user_credentials(email: str, password: str):
    """
    Verifica las credenciales de un usuario y evalúa su vigencia de suscripción/trial.
    El identificador puede ser el email o el teléfono.
    Retorna (user_dict, error_msg).
    """
    identifier = (email or "").strip()
    user = get_user_by_email(identifier) if "@" in identifier else get_user_by_phone(identifier)
    if not user:
        return None, "Usuario no encontrado o credenciales incorrectas."
    from werkzeug.security import check_password_hash

    if not check_password_hash(user["password_hash"], password):
        return None, "Contraseña incorrecta."

    is_allowed, days_left, msg = check_user_access(user)
    if not is_allowed:
        return None, msg

    # Normalizar retorno según modo (SQLite devuelve Row, MySQL devuelve dict)
    if HAS_MYSQL and _parse_mysql_dsn():
        user_dict = dict(user)
    else:
        user_dict = {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role"],
            "subscription_status": user["subscription_status"],
            "trial_ends_at": user["trial_ends_at"],
        }

    return {
        "id": user_dict["id"],
        "email": user_dict["email"],
        "full_name": user_dict["full_name"],
        "role": user_dict["role"],
        "subscription_status": user_dict["subscription_status"],
        "trial_ends_at": user_dict["trial_ends_at"],
        "is_admin": bool(user_dict.get("is_admin", 0)),
        "days_left": days_left,
    }, None