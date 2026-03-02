# ─────────────────────────────────────────────────────────────
# db/db.py — Conexión a la base de datos
#
# ¿Qué hace este archivo?
# Configura el "motor" de conexión entre Python y PostgreSQL.
# Solo se configura UNA VEZ aquí, y todos los demás archivos
# lo importan cuando lo necesitan.
#
# Conceptos clave que el profe puede preguntar:
#   - engine: Es el objeto que sabe cómo hablar con PostgreSQL.
#             Usa la URL del .env para conectarse.
#   - Base: Es la clase padre de todos los modelos (tablas).
#           Cada tabla que creemos en models.py hereda de esta Base.
#   - SessionLocal: Una "sesión" es como abrir y cerrar una
#                   conversación con la base de datos para hacer consultas.
# ─────────────────────────────────────────────────────────────

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Cargamos las variables del archivo .env
# Esto debe hacerse ANTES de leer os.getenv(...)
load_dotenv()

# Leemos la URL de conexión desde el .env
# Ejemplo de cómo se ve: postgresql://postgres:contraseña@localhost:5432/vademecumDB
DATABASE_URL = os.getenv("DATABASE_URL")

# Creamos el motor de base de datos
# echo=True hace que SQLAlchemy imprima en consola el SQL que ejecuta
# (muy útil para aprender y depurar; en producción se pone echo=False)
engine = create_engine(DATABASE_URL, echo=True)


# Base es la clase de la que heredan todos nuestros modelos (tablas)
# DeclarativeBase es la forma moderna de hacerlo en SQLAlchemy 2.x
# (en versiones anteriores se usaba declarative_base() — podrías ver eso en tutoriales viejos)
class Base(DeclarativeBase):
    pass


# SessionLocal es la fábrica de sesiones
# autocommit=False → los cambios NO se guardan solos, hay que llamar db.commit()
# autoflush=False  → SQLAlchemy no envía cambios a la BD antes de hacer una consulta
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """
    Genera una sesión de base de datos y la cierra al terminar.
    Se usa como patrón de contexto para garantizar que la sesión
    siempre se cierre, aunque ocurra un error.
    
    En Flask se usa así:
        db = SessionLocal()   ← abre sesión
        ...hacer consultas...
        db.close()            ← cierra sesión (en el bloque finally)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
