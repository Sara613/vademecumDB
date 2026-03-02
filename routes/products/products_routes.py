# ─────────────────────────────────────────────────────────────
# routes/products/products_routes.py — CRUD de Productos
#
# Esta es la tabla principal del vademécum: product_details.
# Tiene 4 llaves foráneas, así que ANTES de insertar un producto
# debes tener datos en estas tablas:
#   • family                (al menos 1 familia)
#   • laboratory            (al menos 1 laboratorio)
#   • pharmaceutical_form   (al menos 1 forma farmacéutica)
#   • posology              (al menos 1 posología)
#
# Si no existen esos datos, PostgreSQL lanzará un error de FK.
# ─────────────────────────────────────────────────────────────

from flask import Blueprint, request
from db.db import SessionLocal
from db.models import Product
from common import http

products_bp = Blueprint("products", __name__)


# ══════════════════════════════════════════════════════════════
# C — CREATE: POST /products/
# ══════════════════════════════════════════════════════════════
@products_bp.route("/", methods=["POST"])
def create_product():
    """
    Crea un nuevo producto en la base de datos.
    
    Qué espera recibir (body JSON):
        {
            "commercial_name":       "Altracine-A",
            "generic_name":          "Bacitracina",
            "action_mechanism":      "Bactericida",    (opcional)
            "concentration":         "0.0005",         (opcional)
            "notes":                 "Notas...",        (opcional)
            "is_active":             true,              (opcional, default: true)
            "id_family":             1,
            "id_laboratory":         1,
            "id_pharmaceutical_form":1,
            "id_posology":           1
        }
    """
    db = SessionLocal()
    try:
        body = request.get_json()

        # Campos que DEBEN enviarse obligatoriamente
        campos_requeridos = [
            "commercial_name", "generic_name",
            "id_family", "id_laboratory",
            "id_pharmaceutical_form", "id_posology"
        ]

        # Buscamos cuáles campos faltan
        faltantes = [campo for campo in campos_requeridos
                     if not body or not body.get(campo)]

        if faltantes:
            return http.bad_request(
                message="Faltan campos obligatorios",
                errors={"requeridos": faltantes}
            )

        nuevo_producto = Product(
            commercial_name        = body["commercial_name"],
            generic_name           = body["generic_name"],
            action_mechanism       = body.get("action_mechanism"),
            concentration          = body.get("concentration"),
            notes                  = body.get("notes"),
            is_active              = body.get("is_active", True),  # Default: True
            id_family              = body["id_family"],
            id_laboratory          = body["id_laboratory"],
            id_pharmaceutical_form = body["id_pharmaceutical_form"],
            id_posology            = body["id_posology"]
        )

        db.add(nuevo_producto)
        db.commit()
        db.refresh(nuevo_producto)

        return http.created(
            data=nuevo_producto.to_dict(),
            message="Producto creado exitosamente"
        )

    except Exception as e:
        db.rollback()
        return http.internal_server_error(message=str(e))
    finally:
        db.close()


# ══════════════════════════════════════════════════════════════
# R — READ: GET /products/   (obtener TODOS)
# ══════════════════════════════════════════════════════════════
@products_bp.route("/", methods=["GET"])
def get_all_products():
    """
    Devuelve todos los productos del vademécum.
    """
    db = SessionLocal()
    try:
        productos = db.query(Product).all()
        data = [p.to_dict() for p in productos]

        return http.ok(
            data=data,
            message=f"Se encontraron {len(data)} productos"
        )

    except Exception as e:
        return http.internal_server_error(message=str(e))
    finally:
        db.close()


# ══════════════════════════════════════════════════════════════
# R — READ: GET /products/<id>   (obtener UNO por ID)
# ══════════════════════════════════════════════════════════════
@products_bp.route("/<int:product_id>", methods=["GET"])
def get_product(product_id):
    """
    Devuelve un producto específico por su ID.
    Ejemplo: GET /products/5
    """
    db = SessionLocal()
    try:
        producto = db.query(Product).filter(Product.id == product_id).first()

        if not producto:
            return http.not_found(
                message=f"No se encontró el producto con id {product_id}"
            )

        return http.ok(data=producto.to_dict())

    except Exception as e:
        return http.internal_server_error(message=str(e))
    finally:
        db.close()


# ══════════════════════════════════════════════════════════════
# U — UPDATE: PUT /products/<id>
# ══════════════════════════════════════════════════════════════
@products_bp.route("/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    """
    Actualiza un producto existente.
    Puedes enviar solo los campos que quieras cambiar.
    
    Ejemplo para desactivar un producto:
        { "is_active": false }
    """
    db = SessionLocal()
    try:
        producto = db.query(Product).filter(Product.id == product_id).first()

        if not producto:
            return http.not_found(
                message=f"No se encontró el producto con id {product_id}"
            )

        body = request.get_json()
        if not body:
            return http.bad_request(message="El cuerpo de la solicitud está vacío")

        # Lista de todos los campos que se pueden actualizar
        campos_actualizables = [
            "commercial_name", "generic_name", "action_mechanism",
            "concentration", "notes", "is_active",
            "id_family", "id_laboratory", "id_pharmaceutical_form", "id_posology"
        ]

        # setattr(objeto, "nombre_campo", valor) → es como hacer producto.campo = valor
        # pero de forma dinámica (sin if para cada campo)
        for campo in campos_actualizables:
            if campo in body:
                setattr(producto, campo, body[campo])

        db.commit()
        db.refresh(producto)

        return http.ok(
            data=producto.to_dict(),
            message="Producto actualizado exitosamente"
        )

    except Exception as e:
        db.rollback()
        return http.internal_server_error(message=str(e))
    finally:
        db.close()


# ══════════════════════════════════════════════════════════════
# D — DELETE: DELETE /products/<id>
# ══════════════════════════════════════════════════════════════
@products_bp.route("/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    """
    Elimina un producto por su ID.
    """
    db = SessionLocal()
    try:
        producto = db.query(Product).filter(Product.id == product_id).first()

        if not producto:
            return http.not_found(
                message=f"No se encontró el producto con id {product_id}"
            )

        db.delete(producto)
        db.commit()

        return http.ok(
            message=f"Producto con id {product_id} eliminado exitosamente"
        )

    except Exception as e:
        db.rollback()
        return http.internal_server_error(message=str(e))
    finally:
        db.close()
