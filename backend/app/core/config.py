import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
DATABASE_PATH = DATA_DIR / "database.db"

load_dotenv()

database_url = os.getenv("DATABASE_URL", "").strip()

if not database_url:
    database_url = f"sqlite:///{DATABASE_PATH.as_posix()}"
elif database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://",
        "postgresql+psycopg://",
        1,
    )
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace(
        "postgresql://",
        "postgresql+psycopg://",
        1,
    )

DATABASE_URL = database_url

secret_key = os.getenv("SECRET_KEY", "")

if len(secret_key) < 32 or secret_key.startswith("coloque_"):
    raise RuntimeError(
        "SECRET_KEY inválida ou fraca. Gere uma chave com secrets.token_urlsafe(32)."
    )

SECRET_KEY: str = secret_key

ALLOWED_ALGORITHMS = {"HS256", "HS384", "HS512"}

ALGORITHM = os.getenv("ALGORITHM", "HS256")

if ALGORITHM not in ALLOWED_ALGORITHMS:
    raise RuntimeError(
        "ALGORITHM inválido. Valores permitidos: "
        f"{', '.join(sorted(ALLOWED_ALGORITHMS))}"
    )

ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))

CORS_ORIGINS = [
    origin.strip().rstrip("/")
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://127.0.0.1:5500,http://localhost:5500",
    ).split(",")
    if origin.strip()
]
