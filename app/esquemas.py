from email_validator import EmailNotValidError, validate_email
from pydantic import BaseModel, ValidationInfo, field_validator

MINIMO_CARACTERES = 8
MAXIMO_BYTES = 72


class RegistroUsuario(BaseModel):
    nombre: str
    apellido: str
    correo: str
    contrasena: str
    confirmacion: str

    @field_validator("nombre", "apellido")
    @classmethod
    def validar_texto(cls, valor: str) -> str:
        limpio = valor.strip()
        if limpio == "":
            raise ValueError("No puede estar vacío")
        return limpio

    @field_validator("correo")
    @classmethod
    def validar_correo(cls, valor: str) -> str:
        limpio = valor.strip()
        if limpio == "":
            raise ValueError("No puede estar vacío")
        try:
            correo = validate_email(limpio, check_deliverability=False)
        except EmailNotValidError:
            raise ValueError("El correo no es válido")
        return correo.normalized.lower()

    @field_validator("contrasena")
    @classmethod
    def validar_contrasena(cls, valor: str) -> str:
        if valor.strip() == "":
            raise ValueError("No puede estar vacío")
        if len(valor) < MINIMO_CARACTERES:
            raise ValueError("Debe tener al menos 8 caracteres")
        if len(valor.encode("utf-8")) > MAXIMO_BYTES:
            raise ValueError("Es demasiado larga")
        return valor

    @field_validator("confirmacion")
    @classmethod
    def validar_confirmacion(cls, valor: str, info: ValidationInfo) -> str:
        if valor.strip() == "":
            raise ValueError("No puede estar vacío")
        contrasena = info.data.get("contrasena")
        if contrasena is not None and valor != contrasena:
            raise ValueError("Las contraseñas no coinciden")
        return valor


class UsuarioCreado(BaseModel):
    id: int
    nombre: str
    apellido: str
    correo: str
