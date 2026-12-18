import logging

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from app.modelos.usuario import AlmacenUsuarios, CorreoRepetidoError, obtener_almacen
from app.modelos.esquemas import InicioSesion, RegistroUsuario, UsuarioCreado
from app.modelos.seguridad import COOKIE_SESION, comprobar_contrasena, generar_huella, sesiones

consola = logging.getLogger("apicat")
rutas = APIRouter(prefix="/api")


@rutas.post("/usuarios", status_code=201, response_model=UsuarioCreado)
def registrar_usuario(datos: RegistroUsuario, almacen: AlmacenUsuarios = Depends(obtener_almacen)):
    consola.info("Registrando usuario")
    contrasena_huella = generar_huella(datos.contrasena)
    try:
        usuario = almacen.agregar(datos.nombre, datos.apellido, datos.correo, contrasena_huella)
    except CorreoRepetidoError as error:
        raise HTTPException(409, str(error))
    consola.info("Usuario guardado con id %s", usuario.id)
    return UsuarioCreado(
        id=usuario.id, nombre=usuario.nombre, apellido=usuario.apellido, correo=usuario.correo
    )


@rutas.post("/sesion")
def iniciar_sesion(
    datos: InicioSesion, respuesta: Response, almacen: AlmacenUsuarios = Depends(obtener_almacen)
):
    consola.info("Iniciando sesión")
    usuario = almacen.buscar_por_correo(datos.correo)
    if usuario is None or not comprobar_contrasena(datos.contrasena, usuario.contrasena_huella):
        raise HTTPException(401, "Correo o contraseña incorrectos")
    codigo = sesiones.crear(usuario.id)
    respuesta.set_cookie(COOKIE_SESION, codigo, httponly=True, samesite="lax")
    consola.info("Sesión iniciada por el usuario con id %s", usuario.id)
    return {"mensaje": "Sesión iniciada"}


@rutas.delete("/sesion", status_code=204)
def cerrar_sesion(peticion: Request, respuesta: Response) -> None:
    sesiones.eliminar(peticion.cookies.get(COOKIE_SESION, ""))
    respuesta.delete_cookie(COOKIE_SESION, httponly=True, samesite="lax")
    consola.info("Sesión cerrada")
