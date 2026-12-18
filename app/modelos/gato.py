import logging
from dataclasses import dataclass
from time import perf_counter

import httpx

from app.configuracion import leer_clave_cat_api
from app.modelos.esquemas import Consulta, Raza

consola = logging.getLogger("apicat")

URL_BASE = "https://api.thecatapi.com/v1"
SEGUNDOS_DE_ESPERA = 8
RAZAS_AL_ENTRAR = 12


@dataclass(eq=False)
class FalloCatApi(Exception):
    codigo: int
    mensaje: str
    consulta: Consulta


class ClienteGatos:
    def __init__(self, clave: str):
        if clave.strip() == "":
            raise ValueError("Falta la clave de The Cat API")
        self._clave = clave

    def listar_razas(self) -> tuple[list[Raza], Consulta]:
        return self._pedir_razas("/breeds", {"limit": RAZAS_AL_ENTRAR})

    def buscar_razas(self, nombre: str) -> tuple[list[Raza], Consulta]:
        if nombre.strip() == "":
            raise ValueError("Falta el nombre de la raza")
        return self._pedir_razas("/breeds/search", {"q": nombre})

    def _pedir_razas(self, ruta: str, parametros: dict) -> tuple[list[Raza], Consulta]:
        respuesta, consulta = self._consultar(ruta, parametros)
        revisar_codigo(consulta)
        try:
            razas = [convertir_raza(datos) for datos in respuesta.json()]
        except (ValueError, KeyError, TypeError, AttributeError):
            raise FalloCatApi(502, "The Cat API mandó datos que no entendemos", consulta)
        return razas, consulta

    def _consultar(self, ruta: str, parametros: dict) -> tuple[httpx.Response, Consulta]:
        inicio = perf_counter()
        try:
            respuesta = httpx.get(
                URL_BASE + ruta,
                params=parametros,
                headers={"x-api-key": self._clave},
                timeout=SEGUNDOS_DE_ESPERA,
            )
        except httpx.TimeoutException:
            consulta = Consulta(ruta=ruta, codigo=None, milisegundos=medir(inicio))
            consola.error("The Cat API no respondió a tiempo en %s", ruta)
            raise FalloCatApi(504, "The Cat API tardó demasiado. Intenta de nuevo", consulta)
        except httpx.RequestError:
            consulta = Consulta(ruta=ruta, codigo=None, milisegundos=medir(inicio))
            consola.error("No se pudo conectar con The Cat API en %s", ruta)
            raise FalloCatApi(502, "No pudimos conectar con The Cat API. Revisa el internet", consulta)
        consulta = Consulta(
            ruta=ruta, codigo=respuesta.status_code, milisegundos=medir(inicio)
        )
        consola.info(
            "The Cat API respondió %s en %s (%s ms)", consulta.codigo, ruta, consulta.milisegundos
        )
        return respuesta, consulta


def medir(inicio: float) -> int:
    return round((perf_counter() - inicio) * 1000)


def revisar_codigo(consulta: Consulta) -> None:
    if consulta.codigo == 200:
        return
    if consulta.codigo == 429:
        raise FalloCatApi(503, "Muchas búsquedas seguidas. Espera un minuto", consulta)
    if consulta.codigo in (401, 403):
        raise FalloCatApi(502, "The Cat API rechazó la clave", consulta)
    raise FalloCatApi(502, "The Cat API está fallando. Intenta más tarde", consulta)


def convertir_raza(datos: dict) -> Raza:
    imagen = datos.get("image") or {}
    return Raza(
        id=datos["id"],
        nombre=datos["name"],
        origen=datos.get("origin") or "",
        temperamento=datos.get("temperament") or "",
        foto=imagen.get("url"),
    )


def obtener_cliente() -> ClienteGatos:
    return ClienteGatos(leer_clave_cat_api())
