# ─────────────────────────────────────────────────────────────
# db/models.py — Modelos de las tablas (ORM con SQLAlchemy)
#
# ¿Qué es un modelo / ORM?
# En lugar de escribir SQL puro (CREATE TABLE...), definimos
# clases Python. SQLAlchemy las convierte automáticamente en
# tablas en PostgreSQL. Esto se llama ORM (Object Relational Mapping).
#
# NORMALIZACIÓN del Vademécum Optometría:
# El Excel original tenía todo junto (nombre del laboratorio, forma
# farmacéutica, posología...) en la misma fila. Eso genera redundancia
# (el mismo laboratorio escrito 30 veces). La normalización lo separa:
#
#   therapeutic_groups ←── family ←── product_details
#   laboratory ─────────────────────────↗
#   pharmaceutical_form ────────────────↗
#   posology ───────────────────────────↗
#
# Relaciones importantes:
#   - therapeutic_groups 1:N family       (un grupo terapéutico tiene muchas familias)
#   - family 1:N product_details          (una familia tiene muchos productos)
#   - laboratory 1:N product_details      (un laboratorio fabrica muchos productos)
#   - pharmaceutical_form 1:N products    (una forma farmacéutica aplica a muchos productos)
#   - posology 1:N products               (una posología aplica a muchos productos)
# ─────────────────────────────────────────────────────────────

from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text
from sqlalchemy.orm import relationship

# Importamos la Base que definimos en db.py
# Todos los modelos deben heredar de ella para que SQLAlchemy los reconozca
from db.db import Base


# ══════════════════════════════════════════════════════════════
# TABLA 1: therapeutic_groups  (Grupos Terapéuticos)
# ══════════════════════════════════════════════════════════════
# Ejemplos de datos: "Antibióticos", "Antialérgicos", "Antiinflamatorios"
# Es la tabla "padre" de la jerarquía de familias.

class TherapeuticGroup(Base):
    __tablename__ = "therapeutic_groups"  # Nombre exacto de la tabla en PostgreSQL

    # Columnas de la tabla
    id   = Column(Integer, primary_key=True, autoincrement=True)
    # primary_key=True → esta columna es la llave primaria (PK), identifica cada fila
    # autoincrement=True → PostgreSQL asigna el número automáticamente (1, 2, 3...)

    name = Column(String(100), nullable=False)
    # nullable=False → este campo es obligatorio, no puede estar vacío

    # ── Relación ORM (no es una columna en la BD, es solo para Python) ──
    # "Un grupo terapéutico tiene MUCHAS familias"
    # back_populates="therapeutic_group" → le dice a Family cómo se llama la relación del otro lado
    families = relationship("Family", back_populates="therapeutic_group")

    def to_dict(self):
        """Convierte el objeto Python a diccionario para poder enviarlo como JSON"""
        return {
            "id":   self.id,
            "name": self.name
        }


# ══════════════════════════════════════════════════════════════
# TABLA 2: laboratory  (Laboratorios farmacéuticos)
# ══════════════════════════════════════════════════════════════
# Ejemplos: "Oftalmoquímica S.A", "Tecnoquímicas S.A"

class Laboratory(Base):
    __tablename__ = "laboratory"

    id   = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(150), nullable=False)

    # "Un laboratorio fabrica MUCHOS productos"
    products = relationship("Product", back_populates="laboratory")

    def to_dict(self):
        return {
            "id":   self.id,
            "name": self.name
        }


# ══════════════════════════════════════════════════════════════
# TABLA 3: pharmaceutical_form  (Forma farmacéutica)
# ══════════════════════════════════════════════════════════════
# Ejemplos: "Solución oftálmica", "Ungüento oftálmico"

class PharmaceuticalForm(Base):
    __tablename__ = "pharmaceutical_form"

    id   = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)

    # "Una forma farmacéutica aplica a MUCHOS productos"
    products = relationship("Product", back_populates="pharmaceutical_form")

    def to_dict(self):
        return {
            "id":   self.id,
            "name": self.name
        }


# ══════════════════════════════════════════════════════════════
# TABLA 4: posology  (Posología / instrucciones de uso)
# ══════════════════════════════════════════════════════════════
# Ejemplos: "Aplicar 1 gota en cada ojo cada 6 horas por 7 días"

class Posology(Base):
    __tablename__ = "posology"

    id   = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    # String(255) porque las instrucciones pueden ser largas

    products = relationship("Product", back_populates="posology")

    def to_dict(self):
        return {
            "id":   self.id,
            "name": self.name
        }


# ══════════════════════════════════════════════════════════════
# TABLA 5: family  (Familias de medicamentos)
# ══════════════════════════════════════════════════════════════
# Esta tabla tiene una LLAVE FORÁNEA (FK) → es la que pide el taller
# como "modelo con relaciones establecidas"
#
# Ejemplos: "Inhibidores de Pared", "Inhibidores de la Membrana Celular"
# Cada familia pertenece a UN grupo terapéutico.

class Family(Base):
    __tablename__ = "family"

    id          = Column(Integer, primary_key=True, autoincrement=True)
    name        = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    # Text (en lugar de String) para textos largos sin límite fijo
    # nullable=True → este campo es opcional

    # ── LLAVE FORÁNEA ──
    # Esta columna almacena el ID del grupo terapéutico al que pertenece esta familia
    # ForeignKey("therapeutic_groups.id") → referencia la PK de la otra tabla
    # ondelete="RESTRICT"  → no se puede borrar un grupo si tiene familias asociadas
    # onupdate="CASCADE"   → si cambia el id del grupo, se actualiza aquí también
    id_therapeutic_group = Column(
        Integer,
        ForeignKey("therapeutic_groups.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False
    )

    # ── Relaciones ORM (en ambas direcciones) ──
    # "Esta familia PERTENECE A un grupo terapéutico"
    therapeutic_group = relationship("TherapeuticGroup", back_populates="families")

    # "Esta familia TIENE MUCHOS productos"
    products = relationship("Product", back_populates="family")

    def to_dict(self):
        return {
            "id":                    self.id,
            "name":                  self.name,
            "description":           self.description,
            "id_therapeutic_group":  self.id_therapeutic_group
        }


# ══════════════════════════════════════════════════════════════
# TABLA 6: product_details  (Productos del vademécum)
# ══════════════════════════════════════════════════════════════
# Esta es la tabla principal. Tiene CUATRO llaves foráneas
# que la conectan con las tablas catálogo (family, laboratory,
# pharmaceutical_form, posology).
#
# Ejemplos: "Altracine-A" (Bacitracina), "Wassetrol" (Polimixina B)

class Product(Base):
    __tablename__ = "product_details"

    id               = Column(Integer, primary_key=True, autoincrement=True)
    commercial_name  = Column(String(200), nullable=False)   # Nombre comercial (marca)
    generic_name     = Column(String(200), nullable=False)   # Principio activo
    action_mechanism = Column(Text, nullable=True)           # Mecanismo de acción
    concentration    = Column(String(50), nullable=True)     # Ej: "0.0005", "1%"
    notes            = Column(Text, nullable=True)           # Notas adicionales
    is_active        = Column(Boolean, default=True)         # ¿Está activo en el vademécum?

    # ── LLAVES FORÁNEAS ──
    # Cada FK conecta este producto con su tabla correspondiente

    id_family = Column(
        Integer,
        ForeignKey("family.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False
    )
    id_laboratory = Column(
        Integer,
        ForeignKey("laboratory.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False
    )
    id_pharmaceutical_form = Column(
        Integer,
        ForeignKey("pharmaceutical_form.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False
    )
    id_posology = Column(
        Integer,
        ForeignKey("posology.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False
    )

    # ── Relaciones ORM ──
    # Permiten acceder a los objetos relacionados desde Python
    # Ejemplo: producto.laboratory.name → da el nombre del laboratorio sin hacer JOIN manual
    family             = relationship("Family",             back_populates="products")
    laboratory         = relationship("Laboratory",         back_populates="products")
    pharmaceutical_form= relationship("PharmaceuticalForm", back_populates="products")
    posology           = relationship("Posology",           back_populates="products")

    def to_dict(self):
        return {
            "id":                    self.id,
            "commercial_name":       self.commercial_name,
            "generic_name":          self.generic_name,
            "action_mechanism":      self.action_mechanism,
            "concentration":         self.concentration,
            "notes":                 self.notes,
            "is_active":             self.is_active,
            "id_family":             self.id_family,
            "id_laboratory":         self.id_laboratory,
            "id_pharmaceutical_form":self.id_pharmaceutical_form,
            "id_posology":           self.id_posology
        }
