from common.http import ok, bad_request, created
from routes.laboratory import laboratory_service


def getAll():
    data, err = laboratory_service.getAll()
    if err:
        return bad_request(message="No se pudo obtener los laboratory", errors=err)
    return ok(data=[d.to_dict() for d in data], message="laboratory obtenidas con éxito")


def createLaboratory(data):
    result, err = laboratory_service.createLaboratorys(data)
    if err:
        return bad_request(message="Error creating laboratory", errors=err)
    return created(data=result.to_dict(), message="Laboratory creado con éxito")



def updateLaboratory(id, data):
    result, err = laboratory_service.updateLaboratory(id, data)
    
    if err:
        return bad_request(message="Error updating laboratory", errors=err)
    
    return ok(data=result.to_dict(), message="laboratory actualizado con éxito")
def deleteLaboratory(id):
    result, err = laboratory_service.deleteLaboratory(id)
    
    if err:
        return bad_request(message="Error deleting laboratory", errors=err)
    
    return ok(data=result.to_dict(), message="Laboratory eliminado con éxito")