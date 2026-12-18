const botonCerrarSesion = document.querySelector("#cerrar-sesion");
const avisoSesion = document.querySelector("#aviso-sesion");

async function cerrarSesion() {
  avisoSesion.hidden = true;
  try {
    const respuesta = await fetch("/api/sesion", { method: "DELETE" });
    console.info(`DELETE /api/sesion respondió ${respuesta.status}`);
    if (!respuesta.ok) {
      throw new Error("El servidor no cerró la sesión");
    }
    location.href = "/inicio-sesion";
  } catch (error) {
    console.error("No se pudo cerrar la sesión:", error.name);
    avisoSesion.textContent = "No pudimos cerrar la sesión. Intenta de nuevo";
    avisoSesion.hidden = false;
  }
}

botonCerrarSesion.addEventListener("click", cerrarSesion);
