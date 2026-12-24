import time
from routes.camera.camera_service import init_camera_service
from routes.camera.yolo_service import get_yolo_service 


def video_stream():
    service = init_camera_service()
    yolo_service = get_yolo_service()
    while True:
        frame_bytes = service.get_frame()
        if frame_bytes is not None:
           processed_frame = yolo_service.process_frame(frame_bytes)
           if processed_frame is not None:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + processed_frame + b'\r\n')
        



   