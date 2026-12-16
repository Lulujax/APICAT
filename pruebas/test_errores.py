from app.almacen_usuarios import obtener_almacen
from app.main import app


def test_direccion_inventada_da_404(cliente):
    respuesta = cliente.get("/api/no-existe")
    assert respuesta.status_code == 404
    assert respuesta.json() == {"mensaje": "Esa dirección no existe"}


def test_metodo_equivocado_da_405(cliente):
    assert cliente.get("/api/usuarios").status_code == 405


def test_fallo_inesperado_da_500_sin_detalles(cliente, datos_registro):
    def fallar():
        raise RuntimeError("detalle interno")

    app.dependency_overrides[obtener_almacen] = fallar
    respuesta = cliente.post("/api/usuarios", json=datos_registro)
    assert respuesta.status_code == 500
    assert "detalle interno" not in respuesta.text
