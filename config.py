import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")

    # Database: defaults to SQLite (no install needed).
    # Override by setting DATABASE_URL in .env to use MySQL/Postgres later.
    SQLITE_PATH = os.path.join(BASE_DIR, "veggieshop.db")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{SQLITE_PATH}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    UPLOAD_FOLDER = os.path.join(BASE_DIR, "app", "static", "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5 MB
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}

    ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@veggieshop.com")
    ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "Admin@123")

    DELIVERY_CHARGE = 30.0
    FREE_DELIVERY_THRESHOLD = 500.0
