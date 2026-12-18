import httpx
import pytest

from app.modelos.gato import ClienteGatos
from app.modelos.seguridad import sesiones

SIAMES = {
    "id": "siam",
    "name": "Siamese",
    "origin": "Thailand",
    "temperament": "Active, Agile",
    "image": {"url": "https://cdn2.thecatapi.com/images/siam.jpg"},
}


@pytest.fixture
def cat_api(monkeypatch):
    class CatApiSimulada:
        respuesta = httpx.Response(200, json=[SIAMES])
        error = None

        def __init__(self):
            self.llamadas = []

        def get(self, url, **opciones):
            self.llamadas.append((url, opciones))
            if self.error:
                raise self.error
            return self.respuesta

    simulada = CatApiSimulada()
    monkeypatch.setattr("app.modelos.gato.httpx.get", simulada.get)
    return simulada


@pytest.fixture
def cliente_con_sesion(cliente):
    cliente.cookies.set("sesion", sesiones.crear(1))
    return cliente


def test_sin_sesion_da_401_y_no_consulta(cliente, cat_api):
    assert cliente.get("/api/gatos").status_code == 401
    assert cat_api.llamadas == []


def test_buscar_devuelve_la_raza_y_la_consulta(cliente_con_sesion, cat_api):
    respuesta = cliente_con_sesion.get("/api/gatos", params={"buscar": " siam "})
    datos = respuesta.json()
    assert respuesta.status_code == 200
    assert datos["razas"] == [
        {
            "id": "siam",
            "nombre": "Siamese",
            "origen": "Thailand",
            "temperamento": "Active, Agile",
            "foto": "https://cdn2.thecatapi.com/images/siam.jpg",
        }
    ]
    assert datos["consulta"]["ruta"] == "/breeds/search"
    assert datos["consulta"]["codigo"] == 200
    assert datos["consulta"]["milisegundos"] >= 0
    url, opciones = cat_api.llamadas[0]
    assert url.endswith("/breeds/search")
    assert opciones["params"] == {"q": "siam"}


@pytest.mark.parametrize("buscar", ["", "   "])
def test_sin_texto_lista_las_razas(cliente_con_sesion, cat_api, buscar):
    respuesta = cliente_con_sesion.get("/api/gatos", params={"buscar": buscar})
    assert respuesta.status_code == 200
    assert respuesta.json()["consulta"]["ruta"] == "/breeds"


def test_sin_resultados_da_200_y_lista_vacia(cliente_con_sesion, cat_api):
    cat_api.respuesta = httpx.Response(200, json=[])
    respuesta = cliente_con_sesion.get("/api/gatos", params={"buscar": "zzz"})
    assert respuesta.status_code == 200
    assert respuesta.json()["razas"] == []


@pytest.mark.parametrize("imagen", [{}, {"image": None}, {"image": {}}])
def test_raza_sin_foto(cliente_con_sesion, cat_api, imagen):
    cat_api.respuesta = httpx.Response(200, json=[{"id": "x", "name": "Rara", **imagen}])
    raza = cliente_con_sesion.get("/api/gatos").json()["razas"][0]
    assert raza == {"id": "x", "nombre": "Rara", "origen": "", "temperamento": "", "foto": None}


@pytest.mark.parametrize("de_cat_api, nuestro", [(401, 502), (403, 502), (404, 502), (429, 503), (500, 502)])
def test_codigos_malos_de_cat_api(cliente_con_sesion, cat_api, de_cat_api, nuestro):
    cat_api.respuesta = httpx.Response(de_cat_api, json={})
    respuesta = cliente_con_sesion.get("/api/gatos")
    assert respuesta.status_code == nuestro
    assert respuesta.json()["consulta"]["codigo"] == de_cat_api


@pytest.mark.parametrize(
    "error, nuestro", [(httpx.ReadTimeout("lento"), 504), (httpx.ConnectError("caída"), 502)]
)
def test_demora_y_caida(cliente_con_sesion, cat_api, error, nuestro):
    cat_api.error = error
    respuesta = cliente_con_sesion.get("/api/gatos")
    assert respuesta.status_code == nuestro
    assert respuesta.json()["consulta"]["codigo"] is None


@pytest.mark.parametrize(
    "respuesta_mala",
    [httpx.Response(200, text="no es json"), httpx.Response(200, json={"a": 1}), httpx.Response(200, json=[{}])],
)
def test_datos_inesperados_dan_502(cliente_con_sesion, cat_api, respuesta_mala):
    cat_api.respuesta = respuesta_mala
    assert cliente_con_sesion.get("/api/gatos").status_code == 502


def test_busqueda_muy_larga_da_422(cliente_con_sesion, cat_api):
    assert cliente_con_sesion.get("/api/gatos", params={"buscar": "a" * 51}).status_code == 422


def test_la_clave_no_sale_en_la_respuesta_ni_en_la_consola(cliente_con_sesion, cat_api, caplog):
    caplog.set_level("INFO")
    respuesta = cliente_con_sesion.get("/api/gatos", params={"buscar": "siam"})
    assert cat_api.llamadas[0][1]["headers"] == {"x-api-key": "clave-de-prueba"}
    assert "clave-de-prueba" not in respuesta.text
    assert "clave-de-prueba" not in caplog.text
    assert "The Cat API respondió 200 en /breeds/search" in caplog.text


def test_cliente_rechaza_clave_y_nombre_vacios():
    with pytest.raises(ValueError):
        ClienteGatos("")
    with pytest.raises(ValueError):
        ClienteGatos("clave").buscar_razas(" ")
