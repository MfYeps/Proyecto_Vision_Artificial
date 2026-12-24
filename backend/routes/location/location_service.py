import math
import threading
import rclpy
from rclpy.node import Node
from tf2_ros import Buffer, TransformListener, TransformException
from rclpy.duration import Duration
from rclpy.executors import SingleThreadedExecutor # <-- EL NUEVO MOTOR INDEPENDIENTE

class LocationService(Node):
    def __init__(self):
        super().__init__('location_service_flask')
        
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.thread = None

    def start(self):
        # Inicia el hilo en segundo plano
        if self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(
                target=self._spin_seguro,
                daemon=True
            )
            self.thread.start()

    def _spin_seguro(self):
        # Le asignamos un motor EXCLUSIVO a este nodo para que no choque con la cámara
        executor = SingleThreadedExecutor()
        executor.add_node(self)
        try:
            executor.spin()
        finally:
            executor.remove_node(self)

    def get_location(self):
        try:
            tf = self.tf_buffer.lookup_transform(
                'map', 
                'base_link', 
                rclpy.time.Time(),
                timeout=Duration(seconds=1.0)
            )
            
            x = tf.transform.translation.x
            y = tf.transform.translation.y
            
            q = tf.transform.rotation
            yaw = math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))
            
            return {
                "x": round(x, 4),
                "y": round(y, 4),
                "yaw": round(yaw, 4)
            }
            
        except TransformException as e:
            self.get_logger().warn(f"TF advierte: {e}")
            
            # Dejamos el debug por si acaso
            frames = self.tf_buffer.all_frames_as_yaml()
            self.get_logger().warn(f"Frames en memoria:\n{frames}")
            
            return None

# ==========================================
# PATRÓN SINGLETON PARA FLASK
# ==========================================
location_service_instance = None

def init_location_service():
    global location_service_instance
    if location_service_instance is None:
        try:
            if not rclpy.ok():
                rclpy.init()
        except RuntimeError:
            pass
            
        location_service_instance = LocationService()
        location_service_instance.start()
        
    return location_service_instance