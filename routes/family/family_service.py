from typing import Any,Dict,List,Tuple, Optional
from flask import request
from contextlib import contextmanager
from db.db import SessionLocal

from db.models import Family

@contextmanager
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def getAll()-> Tuple[List[Family], Any]:
    with get_db() as db:
        family = db.query(Family).all()
        return family, None
    
def createFamily(data: Dict[str, Any]) -> Tuple[Optional[Family], Any]:
    with get_db() as db:
        f = Family(
            name=data['name'],
            description=data.get('description'),
            id_therapeutic_group=data.get('id_therapeutic_group')
        )

        db.add(f)
        db.commit()
        db.refresh(f)

        return f, None
def updateFamily(id: int, data: Dict[str, Any]) -> Tuple[Optional[Family], Any]:
    with get_db() as db:
        family = db.query(Family).filter(Family.id == id).first()

        if not family:
            return None, "family not found"

        if "name" in data:
            family.name = data["name"]

        if "description" in data:
            family.description = data["description"]

        if "id_therapeutic_group" in data:
            family.id_therapeutic_group = data["id_therapeutic_group"]

        db.commit()
        db.refresh(family)

        return family, None
    
def deleteFamily(id: int) -> Tuple[Optional[Family], Any]:
    with get_db() as db:
        f = db.query(Family).filter(Family.id == id).first()

        if not FileExistsError:
            return None, "Family no encontrado"

        db.delete(f)
        db.commit()

        return f, None   