import logging
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from starlette.exceptions import HTTPException

from app.cliente_gatos import FalloCatApi

consola = logging.getLogger("apicat")

PAGINA_404 = Path(__file__).resolve().parent.parent / "frontend" / "paginas" / "404.html"

TRADUCCIONES = {
    "Not Found": "Esa dirección no existe",
    "Method Not Allowed": "Esa acción no está permitida en esta dirección",
}


def es_de_la_api(ruta: str) -> bool:
    return ruta == "/api" or ruta.startswith("/api/")


def responder_error_http(peticion: Request, error: HTTPException) -> Response:
    consola.warning("Petición rechazada con código %s", error.status_code)
    if error.status_code == 404 and not es_de_la_api(peticion.url.path):
        return FileResponse(PAGINA_404, status_code=404)
    mensaje = TRADUCCIONES.get(error.detail, error.detail)
    return JSONResponse({"mensaje": mensaje}, status_code=error.status_code, headers=error.headers)


def responder_datos_invalidos(peticion: Request, error: RequestValidationError) -> JSONResponse:
    campos = {}
    for fallo in error.errors():
        campo = str(fallo["loc"][-1])
        campos[campo] = explicar_fallo(fallo)
    consola.warning("Datos no válidos en: %s", ", ".join(campos))
    return JSONResponse({"mensaje": "Revisa los datos", "campos": campos}, status_code=422)


def explicar_fallo(fallo: dict) -> str:
    if fallo["type"] == "missing":
        return "Este campo es obligatorio"
    if fallo["type"] == "value_error":
        return str(fallo["ctx"]["error"])
    return "El formato no es válido"


def responder_fallo_cat_api(peticion: Request, error: FalloCatApi) -> JSONResponse:
    consola.warning("Respondiendo %s por un fallo de The Cat API", error.codigo)
    contenido = {"mensaje": error.mensaje, "consulta": error.consulta.model_dump()}
    return JSONResponse(contenido, status_code=error.codigo)


def responder_fallo_inesperado(peticion: Request, error: Exception) -> JSONResponse:
    consola.error("Fallo inesperado: %s", type(error).__name__)
    return JSONResponse({"mensaje": "Algo falló de nuestro lado. Intenta de nuevo"}, status_code=500)


def registrar_errores(app: FastAPI) -> None:
    app.add_exception_handler(HTTPException, responder_error_http)
    app.add_exception_handler(RequestValidationError, responder_datos_invalidos)
    app.add_exception_handler(FalloCatApi, responder_fallo_cat_api)
    app.add_exception_handler(Exception, responder_fallo_inesperado)
