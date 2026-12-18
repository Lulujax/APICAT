from fastapi import APIRouter, Depends, Query

from app.modelos.gato import ClienteGatos, obtener_cliente
from app.modelos.esquemas import ResultadoGatos
from app.modelos.seguridad import exigir_sesion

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
