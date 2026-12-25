import uuid
import hashlib
import secrets
import hmac
import sqlite3
import json

from pathlib import Path
from datetime import datetime, timedelta, timezone


# =====================================================
# DATABASE
# =====================================================

DB_PATH = Path(__file__).resolve().parents[2] / "twiggy_genie.db"

SESSION_DAYS = 30


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                name TEXT DEFAULT '',
                email TEXT UNIQUE,
                address TEXT DEFAULT '',
                diet TEXT NOT NULL,
                allergens TEXT DEFAULT '[]',
                city TEXT NOT NULL,
                budget REAL DEFAULT 500,

                latitude REAL,
                longitude REAL,

                delivery_latitude REAL,
                delivery_longitude REAL,

                password_hash TEXT,
                password_salt TEXT,
                created_at TEXT NOT NULL
            )
        """)

        # -------------------------------------------------
        # SAFE MIGRATION FOR EXISTING DATABASES
        # -------------------------------------------------

        existing_columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        }

        if "delivery_latitude" not in existing_columns:

            connection.execute("""
                ALTER TABLE users
                ADD COLUMN delivery_latitude REAL
            """)

        if "delivery_longitude" not in existing_columns:

            connection.execute("""
                ALTER TABLE users
                ADD COLUMN delivery_longitude REAL
            """)

        # Preserve existing customers' delivery locations.
        # Existing latitude/longitude values remain unchanged.

        connection.execute("""
            UPDATE users
            SET
                delivery_latitude = latitude,
                delivery_longitude = longitude
            WHERE
                delivery_latitude IS NULL
                AND delivery_longitude IS NULL
                AND latitude IS NOT NULL
                AND longitude IS NOT NULL
        """)

        # -------------------------------------------------
        # AUTHENTICATION SESSIONS
        # -------------------------------------------------

        connection.execute("""
            CREATE TABLE IF NOT EXISTS auth_sessions (
                token_hash TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                revoked_at TEXT,
                FOREIGN KEY(user_id) REFERENCES users(user_id)
            )
        """)


initialize_database()


# =====================================================
# PASSWORD SECURITY
# =====================================================

def hash_password(password):

    salt = secrets.token_bytes(16)

    password_hash = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=2**14,
        r=8,
        p=1,
        dklen=64
    )

    return salt.hex(), password_hash.hex()


def verify_password(password, salt, stored_hash):

    salt_bytes = bytes.fromhex(salt)

    password_hash = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt_bytes,
        n=2**14,
        r=8,
        p=1,
        dklen=64
    )

    return hmac.compare_digest(
        password_hash.hex(),
        stored_hash
    )


# =====================================================
# TOKEN SECURITY
# =====================================================

def hash_token(token):

    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()


def create_session(user_id):

    token = secrets.token_urlsafe(32)

    now = datetime.now(timezone.utc)
    expires = now + timedelta(days=SESSION_DAYS)

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO auth_sessions (
                token_hash,
                user_id,
                created_at,
                expires_at,
                revoked_at
            )
            VALUES (?, ?, ?, ?, NULL)
        """, (
            hash_token(token),
            user_id,
            now.isoformat(),
            expires.isoformat()
        ))

    return token


# =====================================================
# USER PROFILE
# =====================================================

def row_to_user(row):

    if not row:
        return None

    user = dict(row)

    user["allergens"] = json.loads(
        user.get("allergens") or "[]"
    )

    user.pop("created_at", None)

    return user


def get_public_profile(user):

    if not user:
        return None

    return {
        key: value
        for key, value in user.items()
        if key not in [
            "password_hash",
            "password_salt"
        ]
    }


def get_user_by_id(user_id):

    with get_connection() as connection:

        row = connection.execute(
            "SELECT * FROM users WHERE user_id = ?",
            (user_id,)
        ).fetchone()

    return row_to_user(row)


def update_user_profile(user_id, updates):

    allowed_fields = {
        "name",
        "address",
        "diet",
        "allergens",
        "city",
        "budget",

        # Current physical GPS coordinates
        "latitude",
        "longitude",

        # Delivery destination coordinates
        "delivery_latitude",
        "delivery_longitude"
    }

    updates = {
        key: value
        for key, value in updates.items()
        if key in allowed_fields
    }

    if not updates:
        return get_user_by_id(user_id)

    if "allergens" in updates:

        updates["allergens"] = json.dumps(
            updates["allergens"]
        )

    assignments = ", ".join(
        f"{key} = ?" for key in updates
    )

    values = list(updates.values())
    values.append(user_id)

    with get_connection() as connection:

        connection.execute(
            f"UPDATE users SET {assignments} WHERE user_id = ?",
            values
        )

    return get_user_by_id(user_id)


# =====================================================
# CREATE USER
# =====================================================

def create_user(profile):

    user_id = "user-" + uuid.uuid4().hex[:8]

    user_data = {
        "user_id": user_id,
        "name": getattr(profile, "name", ""),
        "email": getattr(profile, "email", None),
        "address": getattr(profile, "address", ""),
        "diet": profile.diet,
        "allergens": json.dumps(profile.allergens),
        "city": profile.city,
        "budget": profile.budget,

        "latitude": profile.latitude,
        "longitude": profile.longitude,

        "delivery_latitude": getattr(
            profile,
            "delivery_latitude",
            None
        ),

        "delivery_longitude": getattr(
            profile,
            "delivery_longitude",
            None
        ),

        "password_hash": None,
        "password_salt": None,

        "created_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO users (
                user_id,
                name,
                email,
                address,
                diet,
                allergens,
                city,
                budget,
                latitude,
                longitude,
                delivery_latitude,
                delivery_longitude,
                password_hash,
                password_salt,
                created_at
            )
            VALUES (
                :user_id,
                :name,
                :email,
                :address,
                :diet,
                :allergens,
                :city,
                :budget,
                :latitude,
                :longitude,
                :delivery_latitude,
                :delivery_longitude,
                :password_hash,
                :password_salt,
                :created_at
            )
        """, user_data)

    token = create_session(user_id)

    return {
        "user_id": user_id,
        "token": token,
        "profile": get_public_profile(
            get_user_by_id(user_id)
        )
    }


# =====================================================
# REGISTRATION
# =====================================================

def register_user(profile, password):

    email = profile.email.strip().lower()

    salt, password_hash = hash_password(password)

    user_id = "user-" + uuid.uuid4().hex[:8]

    user_data = {
        "user_id": user_id,
        "name": profile.name,
        "email": email,
        "address": profile.address,
        "diet": profile.diet,
        "allergens": json.dumps(profile.allergens),
        "city": profile.city,
        "budget": profile.budget,

        "latitude": profile.latitude,
        "longitude": profile.longitude,

        "delivery_latitude": getattr(
            profile,
            "delivery_latitude",
            None
        ),

        "delivery_longitude": getattr(
            profile,
            "delivery_longitude",
            None
        ),

        "password_hash": password_hash,
        "password_salt": salt,

        "created_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    try:

        with get_connection() as connection:

            connection.execute("""
                INSERT INTO users (
                    user_id,
                    name,
                    email,
                    address,
                    diet,
                    allergens,
                    city,
                    budget,
                    latitude,
                    longitude,
                    delivery_latitude,
                    delivery_longitude,
                    password_hash,
                    password_salt,
                    created_at
                )
                VALUES (
                    :user_id,
                    :name,
                    :email,
                    :address,
                    :diet,
                    :allergens,
                    :city,
                    :budget,
                    :latitude,
                    :longitude,
                    :delivery_latitude,
                    :delivery_longitude,
                    :password_hash,
                    :password_salt,
                    :created_at
                )
            """, user_data)

    except sqlite3.IntegrityError:

        raise ValueError(
            "Email is already registered"
        )

    token = create_session(user_id)

    return {
        "user_id": user_id,
        "token": token,
        "profile": get_public_profile(
            get_user_by_id(user_id)
        )
    }


# =====================================================
# LOGIN
# =====================================================

def login_user(email, password):

    email = email.strip().lower()

    with get_connection() as connection:

        row = connection.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

    user = row_to_user(row)

    if not user or not user.get("password_hash"):

        raise ValueError(
            "Invalid email or password"
        )

    valid = verify_password(
        password,
        user["password_salt"],
        user["password_hash"]
    )

    if not valid:

        raise ValueError(
            "Invalid email or password"
        )

    token = create_session(user["user_id"])

    return {
        "user_id": user["user_id"],
        "token": token,
        "profile": get_public_profile(user)
    }


# =====================================================
# AUTHENTICATED USER
# =====================================================

def get_user_from_token(token):

    token_digest = hash_token(token)

    with get_connection() as connection:

        row = connection.execute("""
            SELECT users.*
            FROM auth_sessions
            JOIN users
                ON auth_sessions.user_id = users.user_id
            WHERE auth_sessions.token_hash = ?
              AND auth_sessions.revoked_at IS NULL
              AND auth_sessions.expires_at > ?
        """, (
            token_digest,
            datetime.now(timezone.utc).isoformat()
        )).fetchone()

    user = row_to_user(row)

    return get_public_profile(user)


# =====================================================
# LOGOUT / SESSION REVOCATION
# =====================================================

def revoke_token(token):

    with get_connection() as connection:

        connection.execute("""
            UPDATE auth_sessions
            SET revoked_at = ?
            WHERE token_hash = ?
              AND revoked_at IS NULL
        """, (
            datetime.now(timezone.utc).isoformat(),
            hash_token(token)
        ))

    return True