const CODIGO_CORREO_REPETIDO = 409;

const formulario = document.querySelector("form");
const boton = formulario.querySelector("button");
const aviso = document.querySelector("#aviso");
const avisoCuentaCreada = document.querySelector("#cuenta-creada");

async function enviarFormulario(evento) {
  evento.preventDefault();
  limpiarErrores();
  avisoCuentaCreada?.setAttribute("hidden", "");
  boton.disabled = true;
  try {
    const respuesta = await enviarDatos();
    if (respuesta.ok) {
      location.href = formulario.dataset.destino;
      return;
    }
    mostrarErrores(respuesta.status, await respuesta.json());
  } catch (error) {
    console.error("No se pudo completar el envío:", error.name);
    mostrarMensaje(aviso, "No pudimos conectar con el servidor. Intenta de nuevo");
  }
  boton.disabled = false;
}

async function enviarDatos() {
  const datos = Object.fromEntries(new FormData(formulario));
  const respuesta = await fetch(formulario.dataset.api, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(datos),
  });
  console.info(`POST ${formulario.dataset.api} respondió ${respuesta.status}`);
  return respuesta;
}

function mostrarErrores(codigo, { mensaje, campos }) {
  if (codigo === CODIGO_CORREO_REPETIDO) {
    campos = { correo: mensaje };
  }
  if (!campos) {
    mostrarMensaje(aviso, mensaje);
    return;
  }
  for (const [nombre, texto] of Object.entries(campos)) {
    const campo = formulario.elements[nombre];
    if (campo) {
      campo.setAttribute("aria-invalid", "true");
      mostrarMensaje(document.querySelector(`#error-${nombre}`), texto);
    }
  }
  formulario.querySelector("[aria-invalid]")?.focus();
}

function mostrarMensaje(elemento, texto) {
  elemento.textContent = texto;
  elemento.hidden = false;
}

function limpiarErrores() {
  for (const mensaje of formulario.querySelectorAll(".error")) {
    mensaje.hidden = true;
  }
  for (const campo of formulario.querySelectorAll("[aria-invalid]")) {
    campo.removeAttribute("aria-invalid");
  }
}

if (avisoCuentaCreada) {
  avisoCuentaCreada.hidden = !location.search.includes("cuenta=creada");
}
formulario.addEventListener("submit", enviarFormulario);
