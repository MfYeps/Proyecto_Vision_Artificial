import threading
from core.memory import memory_bridge
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CompressedImage


class CameraService(Node):

    def __init__(self):
        super().__init__('camera_service')

        self.frame = None
        self.lock = threading.Lock()
        self.thread = None

        self.subscription = self.create_subscription(
            CompressedImage,
            '/video_stream/compressed',
            self.listener_callback,
            qos_profile_sensor_data
        )

        self.get_logger().info("Nodo camera_service iniciado y escuchando /video_stream/compressed...")

    def listener_callback(self, msg):
        # msg.data contiene los bytes directos de la imagen comprimida (JPEG/PNG)
        with self.lock:
            self.frame = bytes(msg.data)

    def get_frame(self):
        with self.lock:
            frame_temp = self.frame
            self.frame = None  #  Lo vaciamos para no enviarlo repetido
            return frame_temp

    def start(self):
        self.thread = threading.Thread(
            target=rclpy.spin,
            args=(self,),
            daemon=True
        )
        self.thread.start()


camera_service = None








def init_camera_service():
    global camera_service

    if camera_service is None:
        if not rclpy.ok():
            rclpy.init()

        camera_service = CameraService()
        camera_service.start()  # <-- LLAMADA NECESARIA PARA INICIAR EL HILO DE ROS 2

    return camera_service