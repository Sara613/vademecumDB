# ─────────────────────────────────────────────────────────────
# routes/families/families_routes.py — CRUD de Familias
#
# ¿Qué es un Blueprint en Flask?
# Es como un "mini servidor" dentro del servidor principal.
# Agrupa las rutas de un tema específico (aquí: familias).
# En app.py se "registra" con un prefijo (/families),
# así todas las rutas aquí empiezan con /families/...
#
# ¿Qué es CRUD?
#   C → Create  → POST   → Insertar un nuevo registro
#   R → Read    → GET    → Consultar registros
#   U → Update  → PUT    → Modificar un registro existente
#   D → Delete  → DELETE → Borrar un registro
#
# Esta tabla (family) tiene una FK a therapeutic_groups,
# así que para crear una familia necesitas que el
# id_therapeutic_group ya exista en la tabla therapeutic_groups.
# ─────────────────────────────────────────────────────────────

from flask import Blueprint, request
from db.db import SessionLocal
from db.models import Family
from common import http

# Creamos el Blueprint llamado "families"
# __name__ le dice a Flask en qué módulo está esto (para encontrar templates, etc.)
families_bp = Blueprint("families", __name__)


# ══════════════════════════════════════════════════════════════
# C — CREATE: POST /families/
# ══════════════════════════════════════════════════════════════
@families_bp.route("/", methods=["POST"])
def create_family():
    """
    Crea una nueva familia en la base de datos.
    
    Qué espera recibir (body JSON):
        {
            "name": "Inhibidores de Pared",
            "description": "Descripción opcional...",
            "id_therapeutic_group": 1
        }
    """
    # Abrimos una sesión con la base de datos
    db = SessionLocal()
    try:
        # request.get_json() lee el cuerpo de la petición HTTP como diccionario Python
        body = request.get_json()

        # Validamos que se enviaron los campos obligatorios
        if not body or not body.get("name") or not body.get("id_therapeutic_group"):
            return http.bad_request(
                message="Faltan campos obligatorios",
                errors={"requeridos": ["name", "id_therapeutic_group"]}
            )

        # Creamos un objeto Family con los datos del body
        nueva_familia = Family(
            name=body["name"],
            description=body.get("description"),  # .get() devuelve None si no se envió
            id_therapeutic_group=body["id_therapeutic_group"]
        )

        db.add(nueva_familia)    # Le dice a SQLAlchemy: "quiero guardar este objeto"
        db.commit()              # Ejecuta el INSERT en PostgreSQL
        db.refresh(nueva_familia) # Actualiza el objeto con el id que asignó la BD

        return http.created(
            data=nueva_familia.to_dict(),
            message="Familia creada exitosamente"
        )

    except Exception as e:
        db.rollback()  # Si algo falló, deshacemos el cambio (como Ctrl+Z en la BD)
        return http.internal_server_error(message=str(e))
    finally:
        db.close()  # Siempre cerramos la sesión, haya error o no


# ══════════════════════════════════════════════════════════════
# R — READ: GET /families/   (obtener TODAS)
# ══════════════════════════════════════════════════════════════
@families_bp.route("/", methods=["GET"])
def get_all_families():
    """
    Devuelve todas las familias de la base de datos.
    No necesita body, solo hacer GET a /families/
    """
    db = SessionLocal()
    try:
        # db.query(Family).all() → SELECT * FROM family
        familias = db.query(Family).all()

        # Convertimos cada objeto Family a diccionario con to_dict()
        data = [f.to_dict() for f in familias]

        return http.ok(
            data=data,
            message=f"Se encontraron {len(data)} familias"
        )

    except Exception as e:
        return http.internal_server_error(message=str(e))
    finally:
        db.close()


# ══════════════════════════════════════════════════════════════
# R — READ: GET /families/<id>   (obtener UNA por su ID)
# ══════════════════════════════════════════════════════════════
@families_bp.route("/<int:family_id>", methods=["GET"])
def get_family(family_id):
    """
    Devuelve una familia específica buscada por su ID.
    Ejemplo: GET /families/1
    
    <int:family_id> → Flask convierte automáticamente el número de la URL a entero
    """
    db = SessionLocal()
    try:
        # .filter(Family.id == family_id) → WHERE id = family_id
        # .first() → LIMIT 1 (devuelve el objeto o None si no existe)
        familia = db.query(Family).filter(Family.id == family_id).first()

        if not familia:
            return http.not_found(
                message=f"No se encontró la familia con id {family_id}"
            )

        return http.ok(data=familia.to_dict())

    except Exception as e:
        return http.internal_server_error(message=str(e))
    finally:
        db.close()


# ══════════════════════════════════════════════════════════════
# U — UPDATE: PUT /families/<id>
# ══════════════════════════════════════════════════════════════
@families_bp.route("/<int:family_id>", methods=["PUT"])
def update_family(family_id):
    """
    Actualiza una familia existente.
    Solo se actualizan los campos que se envíen en el body.
    Si no envías "description", ese campo no cambia.
    
    Ejemplo body JSON:
        { "description": "Nueva descripción actualizada" }
    """
    db = SessionLocal()
    try:
        # Primero buscamos si existe
        familia = db.query(Family).filter(Family.id == family_id).first()

        if not familia:
            return http.not_found(
                message=f"No se encontró la familia con id {family_id}"
            )

        body = request.get_json()
        if not body:
            return http.bad_request(message="El cuerpo de la solicitud está vacío")

        # Actualizamos solo los campos que vengan en el body
        # Así el cliente puede enviar solo lo que quiere cambiar
        if "name" in body:
            familia.name = body["name"]
        if "description" in body:
            familia.description = body["description"]
        if "id_therapeutic_group" in body:
            familia.id_therapeutic_group = body["id_therapeutic_group"]

        db.commit()          # Ejecuta el UPDATE en PostgreSQL
        db.refresh(familia)  # Trae los datos actualizados desde la BD

        return http.ok(
            data=familia.to_dict(),
            message="Familia actualizada exitosamente"
        )

    except Exception as e:
        db.rollback()
        return http.internal_server_error(message=str(e))
    finally:
        db.close()


# ══════════════════════════════════════════════════════════════
# D — DELETE: DELETE /families/<id>
# ══════════════════════════════════════════════════════════════
@families_bp.route("/<int:family_id>", methods=["DELETE"])
def delete_family(family_id):
    """
    Elimina una familia por su ID.
    
    ⚠️ Importante: si esa familia tiene productos asociados,
    PostgreSQL lanzará un error por la restricción RESTRICT.
    Esto es correcto — primero hay que borrar los productos.
    """
    db = SessionLocal()
    try:
        familia = db.query(Family).filter(Family.id == family_id).first()

        if not familia:
            return http.not_found(
                message=f"No se encontró la familia con id {family_id}"
            )

        db.delete(familia)  # Marca el objeto para borrar
        db.commit()         # Ejecuta el DELETE en PostgreSQL

        return http.ok(
            message=f"Familia con id {family_id} eliminada exitosamente"
        )

    except Exception as e:
        db.rollback()
        return http.internal_server_error(message=str(e))
    finally:
        db.close()
