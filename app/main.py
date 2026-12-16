import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.configuracion import leer_clave_cat_api
from app.errores import registrar_errores
from app.rutas import gatos, paginas, usuarios

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)
consola = logging.getLogger("apicat")

RUTA_ESTATICOS = Path(__file__).resolve().parent.parent / "frontend" / "estaticos"

consola.info("Iniciando APICAT")
leer_clave_cat_api()
consola.info("Clave de The Cat API encontrada")

app = FastAPI(title="APICAT")
registrar_errores(app)
app.include_router(usuarios.rutas)
app.include_router(gatos.rutas)
app.include_router(paginas.rutas)
app.mount("/estaticos", StaticFiles(directory=RUTA_ESTATICOS))
