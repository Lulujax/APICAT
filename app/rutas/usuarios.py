import logging

from fastapi import APIRouter, Depends, HTTPException

from app.almacen_usuarios import AlmacenUsuarios, CorreoRepetidoError, obtener_almacen
from app.esquemas import RegistroUsuario, UsuarioCreado
from app.seguridad import generar_hash

consola = logging.getLogger("apicat")
rutas = APIRouter(prefix="/api")


@rutas.post("/usuarios", status_code=201, response_model=UsuarioCreado)
def registrar_usuario(datos: RegistroUsuario, almacen: AlmacenUsuarios = Depends(obtener_almacen)):
    consola.info("Registrando usuario")
    contrasena_hash = generar_hash(datos.contrasena)
    try:
        usuario = almacen.agregar(datos.nombre, datos.apellido, datos.correo, contrasena_hash)
    except CorreoRepetidoError as error:
        raise HTTPException(409, str(error))
    consola.info("Usuario guardado con id %s", usuario.id)
    return UsuarioCreado(
        id=usuario.id, nombre=usuario.nombre, apellido=usuario.apellido, correo=usuario.correo
    )
