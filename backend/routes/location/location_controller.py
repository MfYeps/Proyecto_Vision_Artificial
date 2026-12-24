from flask import jsonify
from routes.location.location_service import init_location_service


def get_location_api():

    
    location_service = init_location_service()
    location = location_service.get_location()

    if location is not None:
        return jsonify(location), 200
    else:
        return jsonify({"error": "No se pudo obtener la ubicación"}), 503

