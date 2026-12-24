from flask import Flask,send_from_directory
from flask_cors import CORS
from routes.camera.camera_route import camera_bp
from routes.agent.agent_route import agent_bp
from routes.camera.camera_service import init_camera_service
from routes.location.location_routes import location_bp
import rclpy
import os


def create_app():

    FRONTEND_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__), '../frontend'))

    app = Flask(__name__, static_folder=FRONTEND_FOLDER)

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": [
                    "http://localhost:4200",
                    "http://127.0.0.1:4200"
                ]
            }
        }
    )
    
    # Registrar las rutas de la cámara con el prefijo correcto
    app.register_blueprint(camera_bp, url_prefix='/api/camera')
    app.register_blueprint(location_bp)
    app.register_blueprint(agent_bp)

    @app.route('/')
    def serve_index():
        return send_from_directory(app.static_folder, 'index.html')

    @app.route('/<path:filename>')
    def serve_static_files(filename):
        return send_from_directory(app.static_folder, filename)


    

    @app.get("/health")
    def health():
        return {
            "status": "ok",
            "message": "Backend de Vision Artificial funcionando"
        }, 200

    return app

app = create_app()

if __name__ == "__main__":

    # Inicializar ROS 2 y comenzar a recibir imágenes
    # (El método start() ya se ejecuta internamente dentro de init_camera_service)
    init_camera_service()

    # Iniciar el servidor Flask sin el reloader para evitar duplicar nodos de ROS 2
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        threaded=True,
        use_reloader=False
    )