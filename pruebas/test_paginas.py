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


def iniciar_sesion(cliente, datos_registro):
    cliente.post("/api/usuarios", json=datos_registro)
    credenciales = {"correo": datos_registro["correo"], "contrasena": datos_registro["contrasena"]}
    assert cliente.post("/api/sesion", json=credenciales).status_code == 200


def test_registro_e_inicio_sesion_se_abren_sin_sesion(cliente):
    for direccion, titulo in (("/registro", "Crea tu cuenta"), ("/inicio-sesion", "Inicia sesión")):
        respuesta = cliente.get(direccion)
        assert respuesta.status_code == 200
        assert titulo in respuesta.text


def test_sin_sesion_el_inicio_y_los_gatos_van_a_inicio_de_sesion(cliente):
    for direccion in ("/", "/gatos"):
        respuesta = cliente.get(direccion, follow_redirects=False)
        assert respuesta.status_code == 303
        assert respuesta.headers["location"] == "/inicio-sesion"


def test_una_cookie_inventada_no_abre_los_gatos(cliente):
    cliente.cookies.set("sesion", "codigo-inventado")
    assert cliente.get("/gatos", follow_redirects=False).status_code == 303


def test_con_sesion_el_inicio_va_a_los_gatos(cliente, datos_registro):
    iniciar_sesion(cliente, datos_registro)
    assert cliente.get("/", follow_redirects=False).headers["location"] == "/gatos"
    respuesta = cliente.get("/gatos", follow_redirects=False)
    assert respuesta.status_code == 200
    assert respuesta.headers["cache-control"] == "no-store"


def test_al_cerrar_sesion_los_gatos_vuelven_a_pedir_inicio_sesion(cliente, datos_registro):
    iniciar_sesion(cliente, datos_registro)
    cliente.delete("/api/sesion")
    assert cliente.get("/gatos", follow_redirects=False).status_code == 303


def test_la_pantalla_de_gatos_trae_el_buscador(cliente, datos_registro):
    iniciar_sesion(cliente, datos_registro)
    pagina = cliente.get("/gatos").text
    for pieza in ('id="buscador"', 'maxlength="50"', 'id="plantilla-raza"', "/estaticos/gatos.js"):
        assert pieza in pagina
    assert cliente.get("/estaticos/gatos.js").status_code == 200


def test_la_pantalla_de_gatos_trae_el_interruptor_de_terminal(cliente, datos_registro):
    iniciar_sesion(cliente, datos_registro)
    pagina = cliente.get("/gatos").text
    for pieza in ('id="interruptor-terminal"', 'id="terminal"', 'id="plantilla-consulta"'):
        assert pieza in pagina
    assert pagina.index("/estaticos/terminal.js") < pagina.index("/estaticos/gatos.js")
    assert cliente.get("/estaticos/terminal.js").status_code == 200
