from flask import Blueprint, Response
from routes.camera.camera_controller import video_stream

camera_bp = Blueprint('camera', __name__)

@camera_bp.route('/video_feed', methods=['GET'])
def video_feed():
    return Response(
        video_stream(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )