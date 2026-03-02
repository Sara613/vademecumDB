from common.http import ok, bad_request, created
from routes.therapeutic_groups import therapeutic_service
from common.http import ok, bad_request, created
from routes.therapeutic_groups import therapeutic_service

def getAll():
    data, err = therapeutic_service.getAll()
    if err:
        return bad_request(message="No se pudo obtener los therapeutic groups", errors=err)
    return ok(data=[d.to_dict() for d in data], message="Therapeutic groups obtenidas con éxito")


def createTherapeuticGroup(data):
    result, err = therapeutic_service.createTherapeuticGroups(data)
    if err:
        return bad_request(message="Error creating therapeutic groups", errors=err)
    return created(data=result.to_dict(), message="Therapeutic groups creado con éxito")


def updateTherapeuticGroup(id, data):
    result, err = therapeutic_service.updateTherapeuticGroup(id, data)
    
    if err:
        return bad_request(message="Error updating therapeutic group", errors=err)
    
    return ok(data=result.to_dict(), message="Therapeutic group actualizado con éxito")
def deleteTherapeuticGroup(id):
    result, err = therapeutic_service.deleteTherapeuticGroup(id)
    
    if err:
        return bad_request(message="Error deleting therapeutic group", errors=err)
    
    return ok(data=result.to_dict(), message="Therapeutic group eliminado con éxito")