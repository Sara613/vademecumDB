from typing import Any,Dict,List,Tuple, Optional
from flask import request
from contextlib import contextmanager
from db.db import SessionLocal

from db.models import TherapeuticGroup

@contextmanager
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def getAll()-> Tuple[List[TherapeuticGroup], Any]:
    with get_db() as db:
        therapeutic_groups = db.query(TherapeuticGroup).all()

        return therapeutic_groups, None
    
def createTherapeuticGroups(data: Dict[str, Any]) -> Tuple[Optional[TherapeuticGroup], Any]:
     with get_db() as db:
         t = TherapeuticGroup(name = data['name'])
         db.add(t)
         db.commit()
         db.refresh(t)
         return t, None

def updateTherapeuticGroup(id: int, data: Dict[str, Any]) -> Tuple[Optional[TherapeuticGroup], Any]:
    with get_db() as db:
        therapeutic_group = db.query(TherapeuticGroup).filter(TherapeuticGroup.id == id).first()

        if not therapeutic_group:
            return None, "Therapeutic group not found"


        if "name" in data:
            therapeutic_group.name = data["name"]

        db.commit()
        db.refresh(therapeutic_group)

        return therapeutic_group, None
def deleteTherapeuticGroup(id: int) -> Tuple[Optional[TherapeuticGroup], Any]:
    with get_db() as db:
        t = db.query(TherapeuticGroup).filter(TherapeuticGroup.id == id).first()

        if not t:
            return None, "Therapeutic group no encontrado"

        db.delete(t)
        db.commit()

        return t, None   