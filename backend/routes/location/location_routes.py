from flask import jsonify
from routes.location.location_controller import  get_location_api

from flask import Blueprint

# Creamos el Blueprint para la ubicación
location_bp = Blueprint('location_bp', __name__)

# Definimos la ruta tipo GET
@location_bp.route('/api/location', methods=['GET'])
def location_endpoint():
    return get_location_api()