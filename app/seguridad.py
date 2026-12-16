import bcrypt


def generar_hash(contrasena: str) -> str:
    if contrasena == "":
        raise ValueError("La contraseña no puede estar vacía")
    return bcrypt.hashpw(contrasena.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
