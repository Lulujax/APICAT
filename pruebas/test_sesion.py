import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.errores import registrar_errores
from app.modelos.seguridad import Sesiones, comprobar_contrasena, exigir_sesion, generar_huella, sesiones

CREDENCIALES = {"correo": "ana@example.com", "contrasena": "gatos1234"}


@pytest.fixture
def cliente_registrado(cliente, datos_registro):
    cliente.post("/api/usuarios", json=datos_registro)
    return cliente


@pytest.fixture
def cliente_protegido():
    aplicacion = FastAPI()
    registrar_errores(aplicacion)

    @aplicacion.get("/protegida")
    def protegida(id_usuario: int = Depends(exigir_sesion)):
        return {"id": id_usuario}

    return TestClient(aplicacion)


@pytest.mark.parametrize("correo", ["ana@example.com", " ANA@example.com "])
def test_credenciales_correctas_crean_la_cookie(cliente_registrado, correo):
    respuesta = cliente_registrado.post("/api/sesion", json={**CREDENCIALES, "correo": correo})
    assert respuesta.status_code == 200
    assert sesiones.buscar(respuesta.cookies["sesion"]) == 1
    assert "HttpOnly" in respuesta.headers["set-cookie"]


def test_credenciales_malas_dan_401_con_el_mismo_mensaje(cliente_registrado):
    clave_mala = cliente_registrado.post("/api/sesion", json={**CREDENCIALES, "contrasena": "otra12345"})
    correo_malo = cliente_registrado.post("/api/sesion", json={**CREDENCIALES, "correo": "no@example.com"})
    clave_larga = cliente_registrado.post("/api/sesion", json={**CREDENCIALES, "contrasena": "a" * 100})
    for respuesta in (clave_mala, correo_malo, clave_larga):
        assert respuesta.status_code == 401
        assert respuesta.json() == {"mensaje": "Correo o contraseña incorrectos"}
        assert "set-cookie" not in respuesta.headers


@pytest.mark.parametrize("campo", ["correo", "contrasena"])
def test_campo_vacio_da_422(cliente, campo):
    respuesta = cliente.post("/api/sesion", json={**CREDENCIALES, campo: ""})
    assert respuesta.status_code == 422
    assert list(respuesta.json()["campos"]) == [campo]


def test_cerrar_sesion_invalida_el_codigo(cliente_registrado):
    codigo = cliente_registrado.post("/api/sesion", json=CREDENCIALES).cookies["sesion"]
    assert cliente_registrado.delete("/api/sesion").status_code == 204
    assert sesiones.buscar(codigo) is None
    assert "sesion" not in cliente_registrado.cookies


def test_cerrar_sesion_sin_haber_entrado_da_204(cliente):
    assert cliente.delete("/api/sesion").status_code == 204


def test_ruta_protegida_deja_pasar_con_sesion(cliente_protegido):
    cliente_protegido.cookies.set("sesion", sesiones.crear(7))
    respuesta = cliente_protegido.get("/protegida")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"id": 7}


def test_ruta_protegida_sin_sesion_da_401(cliente_protegido):
    assert cliente_protegido.get("/protegida").status_code == 401


def test_ruta_protegida_con_codigo_inventado_da_401(cliente_protegido):
    cliente_protegido.cookies.set("sesion", "codigo-inventado")
    assert cliente_protegido.get("/protegida").status_code == 401


def test_ruta_protegida_tras_cerrar_sesion_da_401(cliente_protegido):
    codigo = sesiones.crear(7)
    sesiones.eliminar(codigo)
    cliente_protegido.cookies.set("sesion", codigo)
    assert cliente_protegido.get("/protegida").status_code == 401


def test_comprobar_contrasena():
    contrasena_huella = generar_huella("gatos1234")
    assert comprobar_contrasena("gatos1234", contrasena_huella)
    assert not comprobar_contrasena("gatos1235", contrasena_huella)
    assert not comprobar_contrasena("", contrasena_huella)


def test_sesion_rechaza_id_invalido():
    with pytest.raises(ValueError):
        Sesiones().crear(0)


def test_la_consola_no_muestra_el_codigo_ni_el_correo(cliente_registrado, caplog):
    caplog.set_level("INFO")
    codigo = cliente_registrado.post("/api/sesion", json=CREDENCIALES).cookies["sesion"]
    for dato in (codigo, *CREDENCIALES.values()):
        assert dato not in caplog.text
