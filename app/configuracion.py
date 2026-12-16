import os
from pathlib import Path

from dotenv import load_dotenv

RUTA_ENV = Path(__file__).resolve().parent.parent / ".env"


def leer_clave_cat_api(ruta_env: Path = RUTA_ENV) -> str:
    load_dotenv(ruta_env)
    clave = os.getenv("CLAVE_CAT_API", "").strip()
    if clave == "":
        raise ValueError("Falta CLAVE_CAT_API en el archivo .env")
    return clave
