from common.http import ok, bad_request, created
from routes.family import family_service
from common.http import ok, bad_request, created

def getAll():
    data, err = family_service.getAll()
    if err:
        return bad_request(message="No se pudo obtener los family", errors=err)
    return ok(data=[d.to_dict() for d in data], message="family obtenidas con éxito")


def createFamily(data):
    result, err = family_service.createFamily(data)
    if err:
        return bad_request(message="Error creating family", errors=err)
    return created(data=result.to_dict(), message="Family creado con éxito")



def updateFamily(id, data):
    result, err = family_service.updateFamily(id, data)
    
    if err:
        return bad_request(message="Error updating family", errors=err)
    
    return ok(data=result.to_dict(), message="family actualizado con éxito")
def deleteFamily(id):
    result, err = family_service.deleteFamily(id)
    
    if err:
        return bad_request(message="Error eliminando family", errors=err)
    
    return ok(data=result.to_dict(), message="Family eliminada con éxito")