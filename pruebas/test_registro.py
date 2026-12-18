import pytest

from app.modelos.usuario import CorreoRepetidoError
from app.modelos.seguridad import generar_huella


def test_registro_correcto_da_201_sin_contrasena(cliente, datos_registro):
    respuesta = cliente.post("/api/usuarios", json=datos_registro)
    assert respuesta.status_code == 201
    assert respuesta.json() == {
        "id": 1,
        "nombre": "Ana",
        "apellido": "Pérez",
        "correo": "ana@example.com",
    }


@pytest.mark.parametrize("campo", ["nombre", "apellido", "correo", "contrasena", "confirmacion"])
@pytest.mark.parametrize("valor", [None, "", "   "])
def test_campo_vacio_o_ausente_da_422(cliente, datos_registro, campo, valor):
    if valor is None:
        del datos_registro[campo]
    else:
        datos_registro[campo] = valor
    respuesta = cliente.post("/api/usuarios", json=datos_registro)
    assert respuesta.status_code == 422
    assert campo in respuesta.json()["campos"]


@pytest.mark.parametrize("correo", ["ana", "ana@", "@example.com", "ana perez@example.com"])
def test_correo_invalido_da_422(cliente, datos_registro, correo):
    datos_registro["correo"] = correo
    respuesta = cliente.post("/api/usuarios", json=datos_registro)
    assert respuesta.status_code == 422
    assert respuesta.json()["campos"] == {"correo": "El correo no es válido"}


@pytest.mark.parametrize(
    "contrasena, codigo",
    [("a" * 7, 422), ("a" * 8, 201), ("a" * 72, 201), ("a" * 73, 422), ("ñ" * 37, 422)],
)
def test_limites_de_la_contrasena(cliente, datos_registro, contrasena, codigo):
    datos_registro["contrasena"] = contrasena
    datos_registro["confirmacion"] = contrasena
    assert cliente.post("/api/usuarios", json=datos_registro).status_code == codigo


def test_contrasenas_distintas_da_422_sin_repetirlas(cliente, datos_registro):
    datos_registro["confirmacion"] = "otra-clave-99"
    respuesta = cliente.post("/api/usuarios", json=datos_registro)
    assert respuesta.status_code == 422
    assert respuesta.json()["campos"] == {"confirmacion": "Las contraseñas no coinciden"}
    assert "gatos1234" not in respuesta.text
    assert "otra-clave-99" not in respuesta.text


@pytest.mark.parametrize("correo", ["ana@example.com", "  ANA@Example.com  "])
def test_correo_repetido_da_409(cliente, datos_registro, correo):
    cliente.post("/api/usuarios", json=datos_registro)
    datos_registro["correo"] = correo
    respuesta = cliente.post("/api/usuarios", json=datos_registro)
    assert respuesta.status_code == 409
    assert respuesta.json() == {"mensaje": "El correo ya está registrado"}


def test_la_contrasena_se_guarda_como_huella(cliente, almacen, datos_registro):
    cliente.post("/api/usuarios", json=datos_registro)
    usuario = almacen.buscar_por_correo("ana@example.com")
    assert usuario.contrasena_huella.startswith("$2b$")
    assert "gatos1234" not in usuario.contrasena_huella


def test_la_consola_no_muestra_datos_personales(cliente, datos_registro, caplog):
    caplog.set_level("INFO")
    cliente.post("/api/usuarios", json=datos_registro)
    for dato in datos_registro.values():
        assert dato not in caplog.text


def test_misma_contrasena_da_huella_distinta():
    assert generar_huella("gatos1234") != generar_huella("gatos1234")


def test_huella_rechaza_contrasena_vacia():
    with pytest.raises(ValueError):
        generar_huella("")


def test_almacen_rechaza_repetidos_y_vacios(almacen):
    almacen.agregar("Ana", "Pérez", "ana@example.com", "huella")
    with pytest.raises(CorreoRepetidoError):
        almacen.agregar("Luis", "Gómez", "ana@example.com", "huella")
    with pytest.raises(ValueError):
        almacen.agregar("", "Gómez", "otro@example.com", "huella")


def test_buscar_correo_que_no_existe(almacen):
    assert almacen.buscar_por_correo("nadie@example.com") is None
