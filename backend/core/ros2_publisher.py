import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
import math

class GoalPublisherNode(Node):
    def __init__(self):
        super().__init__('flask_goal_publisher')
        self.publisher_ = self.create_publisher(PoseStamped, '/goal_pose', 10)

    def publish_goal(self, x, y, yaw):
        msg = PoseStamped()
        
        msg.header.frame_id = 'map'
        # Usamos el reloj del nodo para el timestamp
        msg.header.stamp = self.get_clock().now().to_msg()
        
        msg.pose.position.x = float(x)
        msg.pose.position.y = float(y)
        msg.pose.position.z = 0.0
        
        msg.pose.orientation.x = 0.0
        msg.pose.orientation.y = 0.0
        msg.pose.orientation.z = math.sin(yaw / 2.0)
        msg.pose.orientation.w = math.cos(yaw / 2.0)
        
        # Publicación directa sin necesidad de spin
        self.publisher_.publish(msg)

goal_node = None

def get_goal_publisher():
    global goal_node
    
    # 1. Verificamos si la cámara (o alguien más) ya inicializó rclpy globalmente
    if not rclpy.ok():
        rclpy.init()
        
    # 2. Creamos el nodo publicador una sola vez
    if goal_node is None:
        goal_node = GoalPublisherNode()
        
    return goal_node