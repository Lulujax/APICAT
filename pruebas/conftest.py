import os

import pytest
from fastapi.testclient import TestClient

os.environ["CLAVE_CAT_API"] = "clave-de-prueba"

from app.almacen_usuarios import AlmacenUsuarios, obtener_almacen
from app.main import app


@pytest.fixture
def almacen(tmp_path):
    return AlmacenUsuarios(tmp_path / "prueba.db")


@pytest.fixture
def cliente(almacen):
    app.dependency_overrides[obtener_almacen] = lambda: almacen
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.clear()


@pytest.fixture
def datos_registro():
    return {
        "nombre": "Ana",
        "apellido": "Pérez",
        "correo": "ana@example.com",
        "contrasena": "gatos1234",
        "confirmacion": "gatos1234",
    }
