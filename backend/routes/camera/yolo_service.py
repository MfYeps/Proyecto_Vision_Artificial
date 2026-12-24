import cv2   #Decodificar cadena de bytes
import json
import time
import numpy as np #la imagen viene comprimida en bytes crudos, opne cv no lee eso asi
from ultralytics import YOLO
from core.memory import memory_bridge
import rclpy
from routes.location.location_service import init_location_service
from std_msgs.msg import String


# Tamaño al que se redimensiona cada fotograma (las coordenadas del JSON quedan en este sistema)
FRAME_W, FRAME_H = 640, 480
# Confianza mínima para PUBLICAR una detección (el controlador decide con qué confianza sigue o se detiene)
PUBLISH_CONF = 0.40
# Confianza mínima para GUARDAR el objeto en la memoria semántica (el valor que ya usabas)
SAVE_CONF = 0.84
# Tópico que lee object_search_controller.py
DETECTIONS_TOPIC = '/yolo/detections'


class YoloService:

    def __init__(self):        #clase que encapsuda el modelo
        self.model = YOLO("/home/barcobasurero/Documentos/Proyecto_vision/Proyecto/interfaz/best.pt")  #cargar el modelo

        # create_node necesita que rclpy esté inicializado; si otro módulo ya lo hizo, no se repite
        if not rclpy.ok():
            rclpy.init()
        self.node = rclpy.create_node('yolo_publisher_node')
        # NUEVO: el publicador que faltaba (antes se usaba self.yolo_pub sin haberlo creado)
        self.yolo_pub = self.node.create_publisher(String, DETECTIONS_TOPIC, 10)

        # NUEVO: el servicio de ubicación se crea una sola vez, no en cada fotograma
        self.location_service = init_location_service()


    def process_frame(self, frame_bytes): #funcion que recibe losn bytes de fotograma de get.frame
        if frame_bytes is None:
            return None

        np_array = np.frombuffer(frame_bytes, np.uint8) #Pasa los bytes crudos en un arreglo unidimencional de enteros de 8 bits ( PIxeles)


        frame= cv2.imdecode(np_array, cv2.IMREAD_COLOR)  #ESTA FUNCION decodifica los bytes para reconstruirlo en una imagen BGR
        if frame is None:
             return None
        frame = cv2.resize(frame, (FRAME_W, FRAME_H))
        resultados = self.model(frame,verbose=False)  #procesa la imagen con el modelo YOLO y devuelve los resultados
                                                      #el verbose evita qeu la terminal se llene con texto cada fotograma

        location = self.location_service.get_location()
        detecciones = []   # NUEVO: todas las detecciones de ESTE fotograma, para un solo JSON

        for caja in resultados[0].boxes:    #recorre las cajas de deteccion en la imagen
            confianza = float(caja.conf[0])  #obtiene la confianza (float: el tensor no se puede pasar a JSON)
            clase_id = int(caja.cls[0])  #obtiene el id de la clase detectada
            clase_nombre = self.model.names[clase_id]  #obtiene el nombre de la clase detectada

            # guardado en la memoria semántica (igual que antes)
            if confianza > SAVE_CONF and location is not None:
                pose_dict = {
                    "x": location["x"],
                    "y": location["y"],
                    "yaw": location["yaw"]
                }
                memory_bridge.save_object_pose(clase_nombre, pose_dict)  #guarda la clase y la ubicacion en la memoria semantica

            # NUEVO: la caja va al JSON
            if confianza >= PUBLISH_CONF:
                xmin, ymin, xmax, ymax = (float(v) for v in caja.xyxy[0].cpu().numpy())
                cx = (xmin + xmax) / 2.0
                detecciones.append({
                    "clase": clase_nombre,
                    "conf": round(confianza, 3),
                    "cx": round(cx, 1),                           # centro de la caja [px]
                    "cy": round((ymin + ymax) / 2.0, 1),
                    "w": round(xmax - xmin, 1),                   # ancho de la caja [px] (más grande = más cerca)
                    "h": round(ymax - ymin, 1),
                    # centro normalizado: -1 = borde izquierdo, 0 = centro, +1 = borde derecho
                    "cx_norm": round((cx - FRAME_W / 2.0) / (FRAME_W / 2.0), 3),
                })

        # NUEVO: se publica UN mensaje por fotograma, aunque la lista vaya vacía.
        # El mensaje vacío le dice al controlador "el backend está vivo y no ve nada";
        # si deja de llegar, el controlador sabe que perdió la cámara.
        msg = String()
        msg.data = json.dumps({
            "stamp": time.time(),
            "frame_w": FRAME_W,
            "frame_h": FRAME_H,
            "detecciones": detecciones,
        })
        self.yolo_pub.publish(msg)

        annnotated_img = resultados[0].plot()  #dibuja las cajas de deteccion en la imagen original y devuelve la imagen anotad
        deteccion, buffer = cv2.imencode('.jpg', annnotated_img, [int(cv2.IMWRITE_JPEG_QUALITY), 50])

        if not deteccion:
            return None

        return buffer.tobytes()   #retorna en bytes la imagen anotada para que Flask la lea


yolo_service = None

def get_yolo_service():
        global yolo_service #Metodo de no borrado, mantiene la variable ya cargada de yolo no reinicia
        if yolo_service is None:
            yolo_service = YoloService()
        return yolo_service