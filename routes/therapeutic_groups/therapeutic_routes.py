from flask import Blueprint, request
from routes.therapeutic_groups import therapeutic_controller

therapeutic_groups_bp = Blueprint("therapeutic_groups_bp", __name__)

@therapeutic_groups_bp.route("/getAll", methods=["GET"])
def getAll():
    return therapeutic_controller.getAll()


@therapeutic_groups_bp.route("/createTherapeuticGroup", methods=["POST"])
def createTherapeuticGroup():
    return therapeutic_controller.createTherapeuticGroup(request.get_json() or {})



@therapeutic_groups_bp.route("/updateTherapeuticGroup/<int:id>", methods=["PUT"])
def updateTherapeuticGroup(id):
    return therapeutic_controller.updateTherapeuticGroup(id, request.get_json() or {})
@therapeutic_groups_bp.route("/deleteTherapeuticGroup/<int:id>", methods=["DELETE"])
def deleteTherapeuticGroup(id):
    return therapeutic_controller.deleteTherapeuticGroup(id)