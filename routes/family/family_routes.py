from flask import Blueprint, request
from routes.family import family_controller

family_bp = Blueprint("family_bp", __name__)


@family_bp.route("/getAll", methods=["GET"])
def getAll():
    return family_controller.getAll()


@family_bp.route("/createFamily", methods=["POST"])
def createfamily():
    return family_controller.createFamily(request.get_json() or {})


@family_bp.route("/updateFamily/<int:id>", methods=["PUT"])
def updateFamily(id):
    return family_controller.updateFamily(id, request.get_json() or {})
@family_bp.route("/deleteFamily/<int:id>", methods=["DELETE"])
def deleteFamily(id):
    return family_controller.deleteFamily(id)