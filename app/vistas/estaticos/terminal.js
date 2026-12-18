const MAXIMO_DE_CONSULTAS = 5;
const CODIGO_CORRECTO = 200;
const NOMBRE_GUARDADO = "terminal";

const interruptor = document.querySelector("#interruptor-terminal");
const terminal = document.querySelector("#terminal");
const listaConsultas = document.querySelector("#consultas");
const plantillaConsulta = document.querySelector("#plantilla-consulta");

function mostrarTerminal() {
  terminal.hidden = !interruptor.checked;
  localStorage.setItem(NOMBRE_GUARDADO, interruptor.checked ? "prendida" : "apagada");
}

function anotarConsulta({ ruta, codigo, milisegundos }) {
  const resultado = codigo ?? "Sin respuesta";
  console.info(`The Cat API: ${resultado} GET ${ruta} (${milisegundos} ms)`);
  const linea = plantillaConsulta.content.cloneNode(true);
  const textoCodigo = linea.querySelector(".codigo");
  textoCodigo.textContent = resultado;
  textoCodigo.classList.toggle("codigo-malo", codigo !== CODIGO_CORRECTO);
  linea.querySelector(".ruta").textContent = `GET ${ruta}`;
  linea.querySelector(".tiempo").textContent = `${milisegundos} ms`;
  listaConsultas.prepend(linea);
  if (listaConsultas.children.length > MAXIMO_DE_CONSULTAS) {
    listaConsultas.lastElementChild.remove();
  }
}

interruptor.checked = localStorage.getItem(NOMBRE_GUARDADO) === "prendida";
interruptor.addEventListener("change", mostrarTerminal);
mostrarTerminal();
