from flask import Blueprint, request
from routes.laboratory import laboratory_controller

laboratory_bp = Blueprint("laboratory_bp", __name__)


@laboratory_bp.route("/getAll", methods=["GET"])
def getAll():
    return laboratory_controller.getAll()


@laboratory_bp.route("/createLaboratory", methods=["POST"])
def createLaboratory():
    return laboratory_controller.createLaboratory(request.get_json() or {})



@laboratory_bp.route("/updateLaboratory/<int:id>", methods=["PUT"])
def updateLaboratory(id):
    return laboratory_controller.updateLaboratory(id, request.get_json() or {})
@laboratory_bp.route("/deleteLaboratory/<int:id>", methods=["DELETE"])
def deleteLaboratory(id):
    return laboratory_controller.deleteLaboratory(id)