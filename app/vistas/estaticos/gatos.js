const ESPERA_AL_ESCRIBIR = 400;
const SESION_VENCIDA = 401;
const REPETICIONES_DEL_MURO = 4;
const SALTO_ENTRE_FILAS = 3;

const buscador = document.querySelector("#buscador");
const cargando = document.querySelector("#cargando");
const sinResultados = document.querySelector("#sin-resultados");
const aviso = document.querySelector("#aviso");
const muro = document.querySelector("#muro");
const listaRazas = document.querySelector("#razas");
const plantillaRaza = document.querySelector("#plantilla-raza");

let temporizador;

function esperarYBuscar() {
  clearTimeout(temporizador);
  temporizador = setTimeout(buscarGatos, ESPERA_AL_ESCRIBIR);
}

async function buscarGatos() {
  const nombre = buscador.value.trim();
  mostrarSolo(cargando);
  try {
    const respuesta = await fetch(`/api/gatos?buscar=${encodeURIComponent(nombre)}`);
    const datos = await respuesta.json();
    console.info(`GET /api/gatos respondió ${respuesta.status}`);
    if (datos.consulta) {
      anotarConsulta(datos.consulta);
    }
    if (respuesta.status === SESION_VENCIDA) {
      location.href = "/inicio-sesion";
      return;
    }
    if (cambioLaBusqueda(nombre)) {
      return;
    }
    if (respuesta.ok) {
      mostrarRazas(datos.razas, nombre);
    } else {
      mostrarFallo(datos.mensaje);
    }
  } catch (error) {
    console.error("No se pudo buscar:", error.name);
    if (!cambioLaBusqueda(nombre)) {
      mostrarFallo("No pudimos conectar con el servidor. Intenta de nuevo");
    }
  }
}

function cambioLaBusqueda(nombre) {
  return buscador.value.trim() !== nombre;
}

function mostrarRazas(razas, nombre) {
  listaRazas.replaceChildren(...razas.map(crearTarjeta));
  if (nombre === "") {
    llenarMuro(razas);
  }
  muro.hidden = nombre !== "";
  if (razas.length === 0) {
    mostrarSolo(sinResultados, `No encontramos razas con “${nombre}”`);
  } else {
    mostrarSolo(null);
  }
}

function crearTarjeta(raza) {
  const tarjeta = plantillaRaza.content.cloneNode(true);
  const foto = tarjeta.querySelector("img");
  const sinFoto = tarjeta.querySelector(".sin-foto");
  tarjeta.querySelector("h2").textContent = raza.nombre;
  tarjeta.querySelector(".origen").textContent = raza.origen;
  tarjeta.querySelector(".temperamento").textContent = raza.temperamento;
  foto.alt = `Gato de raza ${raza.nombre}`;
  foto.hidden = !raza.foto;
  sinFoto.hidden = Boolean(raza.foto);
  foto.addEventListener("error", () => {
    foto.hidden = true;
    sinFoto.hidden = false;
  });
  if (raza.foto) {
    foto.src = raza.foto;
  }
  return tarjeta;
}

function llenarMuro(razas) {
  const fotos = razas.map((raza) => raza.foto).filter(Boolean);
  [...muro.children].forEach((fila, posicion) => {
    const inicio = posicion * SALTO_ENTRE_FILAS;
    const ordenadas = [...fotos.slice(inicio), ...fotos.slice(0, inicio)];
    const repetidas = Array(REPETICIONES_DEL_MURO).fill(ordenadas).flat();
    fila.replaceChildren(...repetidas.map(crearFotoDelMuro));
  });
}

function crearFotoDelMuro(direccion) {
  const foto = document.createElement("img");
  foto.src = direccion;
  foto.alt = "";
  return foto;
}

function mostrarFallo(mensaje) {
  listaRazas.replaceChildren();
  muro.hidden = true;
  mostrarSolo(aviso, mensaje);
}

function mostrarSolo(elemento, texto) {
  for (const estado of [cargando, sinResultados, aviso]) {
    estado.hidden = estado !== elemento;
  }
  if (texto) {
    elemento.textContent = texto;
  }
}

buscador.addEventListener("input", esperarYBuscar);
buscarGatos();
