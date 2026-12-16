def test_direccion_inventada_muestra_la_pagina_404(cliente):
    respuesta = cliente.get("/no-existe")
    assert respuesta.status_code == 404
    assert respuesta.headers["content-type"].startswith("text/html")
    assert "Aquí no hay ningún gato" in respuesta.text


def test_direccion_parecida_a_la_api_muestra_la_pagina_404(cliente):
    respuesta = cliente.get("/apicat")
    assert respuesta.status_code == 404
    assert respuesta.headers["content-type"].startswith("text/html")


def test_la_api_sigue_respondiendo_json(cliente):
    for direccion in ("/api", "/api/no-existe"):
        respuesta = cliente.get(direccion)
        assert respuesta.status_code == 404
        assert respuesta.json() == {"mensaje": "Esa dirección no existe"}


def test_los_estilos_y_la_letra_estan_disponibles(cliente):
    assert cliente.get("/estaticos/estilos.css").status_code == 200
    assert cliente.get("/estaticos/archivo.woff2").status_code == 200


def test_estatico_inexistente_da_404(cliente):
    assert cliente.get("/estaticos/no-existe.css").status_code == 404
