import logging
import secrets

import bcrypt
from fastapi import HTTPException, Request

consola = logging.getLogger("apicat")

COOKIE_SESION = "sesion"
MAXIMO_BYTES = 72


def generar_huella(contrasena: str) -> str:
    if contrasena == "":
        raise ValueError("La contraseña no puede estar vacía")
    return bcrypt.hashpw(contrasena.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def comprobar_contrasena(contrasena: str, contrasena_huella: str) -> bool:
    contrasena_bytes = contrasena.encode("utf-8")
    if len(contrasena_bytes) > MAXIMO_BYTES:
        return False
    return bcrypt.checkpw(contrasena_bytes, contrasena_huella.encode("utf-8"))


class Sesiones:
    def __init__(self):
        self._usuarios: dict[str, int] = {}

    def crear(self, id_usuario: int) -> str:
        if id_usuario <= 0:
            raise ValueError("El id del usuario debe ser mayor que cero")
        codigo = secrets.token_urlsafe(32)
        self._usuarios[codigo] = id_usuario
        return codigo

    def buscar(self, codigo: str) -> int | None:
        return self._usuarios.get(codigo)

    def eliminar(self, codigo: str) -> None:
        self._usuarios.pop(codigo, None)


sesiones = Sesiones()


def buscar_sesion(peticion: Request) -> int | None:
    return sesiones.buscar(peticion.cookies.get(COOKIE_SESION, ""))


def exigir_sesion(peticion: Request) -> int:
    id_usuario = buscar_sesion(peticion)
    if id_usuario is None:
        consola.warning("Petición sin sesión válida")
        raise HTTPException(401, "Inicia sesión para continuar")
    return id_usuario
