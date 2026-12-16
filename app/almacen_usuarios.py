import sqlite3
from contextlib import closing
from dataclasses import dataclass, field
from pathlib import Path

RUTA_BASE_DATOS = Path(__file__).resolve().parent.parent / "apicat.db"


class CorreoRepetidoError(Exception):
    pass


@dataclass
class Usuario:
    id: int
    nombre: str
    apellido: str
    correo: str
    contrasena_hash: str = field(repr=False)


class AlmacenUsuarios:
    def __init__(self, ruta: Path = RUTA_BASE_DATOS):
        self._ruta = ruta
        self._crear_tabla()

    def _crear_tabla(self) -> None:
        with closing(sqlite3.connect(self._ruta)) as conexion, conexion:
            conexion.execute(
                """
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    apellido TEXT NOT NULL,
                    correo TEXT NOT NULL UNIQUE,
                    contrasena_hash TEXT NOT NULL,
                    creado_en TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def agregar(self, nombre: str, apellido: str, correo: str, contrasena_hash: str) -> Usuario:
        if "" in (nombre, apellido, correo, contrasena_hash):
            raise ValueError("Faltan datos del usuario")
        with closing(sqlite3.connect(self._ruta)) as conexion, conexion:
            try:
                resultado = conexion.execute(
                    "INSERT INTO usuarios (nombre, apellido, correo, contrasena_hash) VALUES (?, ?, ?, ?)",
                    (nombre, apellido, correo, contrasena_hash),
                )
            except sqlite3.IntegrityError as error:
                raise CorreoRepetidoError("El correo ya está registrado") from error
        return Usuario(resultado.lastrowid, nombre, apellido, correo, contrasena_hash)

    def buscar_por_correo(self, correo: str) -> Usuario | None:
        with closing(sqlite3.connect(self._ruta)) as conexion:
            fila = conexion.execute(
                "SELECT id, nombre, apellido, correo, contrasena_hash FROM usuarios WHERE correo = ?",
                (correo,),
            ).fetchone()
        if fila is None:
            return None
        return Usuario(*fila)


def obtener_almacen() -> AlmacenUsuarios:
    return AlmacenUsuarios()
