import pytest

from app.configuracion import leer_clave_cat_api


@pytest.fixture(autouse=True)
def sin_clave_previa(monkeypatch):
    monkeypatch.setenv("CLAVE_CAT_API", "")
    monkeypatch.delenv("CLAVE_CAT_API")


def crear_env(carpeta, contenido):
    ruta = carpeta / ".env"
    ruta.write_text(contenido, encoding="utf-8")
    return ruta


def test_lee_la_clave(tmp_path):
    ruta = crear_env(tmp_path, "CLAVE_CAT_API=clave-de-prueba\n")
    assert leer_clave_cat_api(ruta) == "clave-de-prueba"


@pytest.mark.parametrize("contenido", ["", "CLAVE_CAT_API=\n", "CLAVE_CAT_API='   '\n"])
def test_falla_si_la_clave_esta_vacia(tmp_path, contenido):
    ruta = crear_env(tmp_path, contenido)
    with pytest.raises(ValueError, match="Falta CLAVE_CAT_API"):
        leer_clave_cat_api(ruta)


def test_falla_si_no_existe_el_archivo(tmp_path):
    with pytest.raises(ValueError, match="Falta CLAVE_CAT_API"):
        leer_clave_cat_api(tmp_path / ".env")
