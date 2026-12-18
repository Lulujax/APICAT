from pathlib import Path

from fastapi import APIRouter, Request, Response
from fastapi.responses import FileResponse, RedirectResponse

from app.modelos.seguridad import buscar_sesion

CARPETA_PAGINAS = Path(__file__).resolve().parent.parent / "vistas" / "paginas"

rutas = APIRouter(include_in_schema=False)


@rutas.get("/")
def abrir_inicio(peticion: Request) -> Response:
    if buscar_sesion(peticion) is None:
        return RedirectResponse("/inicio-sesion", status_code=303)
    return RedirectResponse("/gatos", status_code=303)


@rutas.get("/registro")
def abrir_registro() -> Response:
    return FileResponse(CARPETA_PAGINAS / "registro.html")


@rutas.get("/inicio-sesion")
def abrir_inicio_sesion() -> Response:
    return FileResponse(CARPETA_PAGINAS / "inicio_sesion.html")


@rutas.get("/gatos")
def abrir_gatos(peticion: Request) -> Response:
    if buscar_sesion(peticion) is None:
        return RedirectResponse("/inicio-sesion", status_code=303)
    return FileResponse(CARPETA_PAGINAS / "gatos.html", headers={"Cache-Control": "no-store"})
