from fastapi import APIRouter, Depends, Query

from app.cliente_gatos import ClienteGatos, obtener_cliente
from app.esquemas import ResultadoGatos
from app.seguridad import exigir_sesion

rutas = APIRouter(prefix="/api", dependencies=[Depends(exigir_sesion)])


@rutas.get("/gatos", response_model=ResultadoGatos)
def mostrar_gatos(
    buscar: str = Query(default="", max_length=50),
    cliente: ClienteGatos = Depends(obtener_cliente),
):
    nombre = buscar.strip()
    if nombre == "":
        razas, consulta = cliente.listar_razas()
    else:
        razas, consulta = cliente.buscar_razas(nombre)
    return ResultadoGatos(razas=razas, consulta=consulta)
