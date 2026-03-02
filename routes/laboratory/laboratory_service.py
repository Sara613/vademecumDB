from typing import Any,Dict,List,Tuple, Optional
from flask import request
from contextlib import contextmanager
from db.db import SessionLocal

from db.models import Laboratory

@contextmanager
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def getAll()-> Tuple[List[Laboratory], Any]:
    with get_db() as db:
        laboratory = db.query(Laboratory).all()

        return laboratory, None
    
def createLaboratorys(data: Dict[str, Any]) -> Tuple[Optional[Laboratory], Any]:
     with get_db() as db:
         l = Laboratory(name = data['name'])
         db.add(l)
         db.commit()
         db.refresh(l)
         return l, None

def updateLaboratory(id: int, data: Dict[str, Any]) -> Tuple[Optional[Laboratory], Any]:
    with get_db() as db:
        laboratory = db.query(Laboratory).filter(Laboratory.id == id).first()

        if not laboratory:
            return None, "laboratory not found"


        if "name" in data:
            laboratory.name = data["name"]

        db.commit()
        db.refresh(laboratory)

        return laboratory, None
def deleteLaboratory(id: int) -> Tuple[Optional[Laboratory], Any]:
    with get_db() as db:
        l = db.query(Laboratory).filter(Laboratory.id == id).first()

        if not l:
            return None, "Laboratory no encontrado"

        db.delete(l)
        db.commit()

        return l, None   