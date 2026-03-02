# ─────────────────────────────────────────────────────────────
# app.py — Servidor principal de Flask
#
# ¿Qué hace este archivo?
# Es el punto de entrada del proyecto. Aquí:
#   1. Se crea la aplicación Flask
#   2. Se configura CORS (para que Postman y otros puedan conectarse)
#   3. Se crean las tablas en la BD (si no existen)
#   4. Se registran los blueprints (las rutas de cada módulo)
#   5. Se arranca el servidor
#
# Para correrlo:
#   python app.py
# ─────────────────────────────────────────────────────────────

import os
from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

# Importamos los modelos para que SQLAlchemy sepa qué tablas crear
# IMPORTANTE: aunque no usemos Base directamente aquí,
# al importarla nos aseguramos de que todos los modelos estén cargados
from db.db import Base, engine

# Importamos los Blueprints (módulos de rutas)
from routes.families.families_routes import families_bp
from routes.products.products_routes import products_bp
from routes.therapeutic_groups.therapeutic_routes import therapeutic_groups_bp
from routes.laboratory.laboratory_routes import laboratory_bp
from routes.family.family_routes import family_bp


def run_app():
    """
    Función que construye y configura la aplicación Flask.
    Separarlo en una función (en lugar de código suelto) es
    buena práctica porque permite reutilizarlo en pruebas.
    """

    # Cargamos las variables del .env ANTES de usar os.getenv(...)
    load_dotenv()

    # Creamos la aplicación Flask
    app = Flask(__name__)

    # ── Configurar CORS ──────────────────────────────────────
    # CORS = Cross-Origin Resource Sharing
    # Sin esto, solo código del mismo dominio podría hacer peticiones.
    # Al configurarlo así, permitimos peticiones desde cualquier origen
    # (Postman, un frontend en React, etc.)
    CORS(
        app,
        resources={r"/*": {"origins": "*"}},
        supports_credentials=False,
        expose_headers=["Authorization"],
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
    )

    # ── Crear tablas en la BD ─────────────────────────────────
    # app.app_context() es necesario para operaciones de Flask
    # fuera del ciclo de una petición HTTP
    with app.app_context():
        # create_all revisa qué tablas define Base (los modelos)
        # y las crea en PostgreSQL si no existen todavía.
        # Si ya existen, no hace nada (no borra datos).
        Base.metadata.create_all(bind=engine)
        print("✅ Tablas verificadas / creadas en vademecumDB")

    # ── Registrar Blueprints (conectar rutas al servidor) ─────
    # url_prefix="/families" → todas las rutas del blueprint
    #                          empezarán con /families
    # Ejemplo: la ruta "/" del blueprint queda como GET /families/
    app.register_blueprint(families_bp, url_prefix="/families")
    app.register_blueprint(therapeutic_groups_bp, url_prefix="/therapeutic_groups")
    app.register_blueprint(laboratory_bp, url_prefix="/laboratory")
    app.register_blueprint(family_bp, url_prefix="/family")

    app.register_blueprint(products_bp, url_prefix="/products")

    return app


# Construimos la app
app = run_app()

# ── Punto de entrada ──────────────────────────────────────────
# Este bloque solo se ejecuta cuando corremos "python app.py"
# NO se ejecuta si otro módulo importa este archivo
if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        # HOST del .env, o 127.0.0.1 si no está definido
        port=int(os.getenv("PORT", 5000)),
        # PORT del .env convertido a int, o 5000 por defecto
        debug=True
        # debug=True → muestra errores detallados y recarga automáticamente
        #              cuando guardas cambios en el código
        #              En producción esto va en False
    )
