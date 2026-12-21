"""Configuration loaded from environment variables for PocketVault."""

import os
from dotenv import load_dotenv

load_dotenv()


class AppConfig:
    """Application settings and SQL Server connection builder."""

    SECRET_KEY = os.getenv("SECRET_KEY", "")
    CURRENCY_CODE = os.getenv("CURRENCY_CODE", "EGP").strip() or "EGP"

    DB_DRIVER = os.getenv("DB_DRIVER", "{ODBC Driver 18 for SQL Server}")
    DB_SERVER = os.getenv("DB_SERVER", "localhost")
    DB_PORT = os.getenv("DB_PORT", "").strip()
    DB_NAME = os.getenv("DB_NAME", "SmartWalletFinanceDB").strip()
    DB_TRUSTED_CONNECTION = os.getenv("DB_TRUSTED_CONNECTION", "yes").strip().lower()
    DB_USERNAME = os.getenv("DB_USERNAME", "")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "")
    DB_ENCRYPT = os.getenv("DB_ENCRYPT", "yes").strip()
    DB_TRUST_SERVER_CERTIFICATE = os.getenv("DB_TRUST_SERVER_CERTIFICATE", "yes").strip()

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    @classmethod
    def odbc_connection_string(cls, database: str | None = None) -> str:
        target_db = database or cls.DB_NAME
        server = cls.DB_SERVER
        if cls.DB_PORT and "\\" not in server and "," not in server:
            server = f"{server},{cls.DB_PORT}"

        parts = [
            f"DRIVER={cls.DB_DRIVER}",
            f"SERVER={server}",
            f"DATABASE={target_db}",
            f"Encrypt={cls.DB_ENCRYPT}",
            f"TrustServerCertificate={cls.DB_TRUST_SERVER_CERTIFICATE}",
        ]
        if cls.DB_TRUSTED_CONNECTION in ("yes", "true", "1"):
            parts.append("Trusted_Connection=yes")
        else:
            parts.append(f"UID={cls.DB_USERNAME}")
            parts.append(f"PWD={cls.DB_PASSWORD}")
        return ";".join(parts) + ";"
