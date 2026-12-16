import logging

from fastapi import FastAPI

from app.configuracion import leer_clave_cat_api

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
consola = logging.getLogger("apicat")

consola.info("Iniciando APICAT")
CLAVE_CAT_API = leer_clave_cat_api()
consola.info("Clave de The Cat API encontrada")

app = FastAPI(title="APICAT")
