import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from core.ros2_publisher import get_goal_publisher

# 1. Importamos tu memoria compartida
from core.memory import memory_bridge

load_dotenv()

class AIService:

    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("No se encontró OPENAI_API_KEY en el archivo .env")
        self.client = OpenAI(api_key=api_key)
        self.robot_state = "IDLE"

    def request_recognition(self):
        if self.robot_state == "IDLE":
            self.robot_state = "WAITING"
            return True
        return False

    def generate_text(self, prompt: str) -> str:
        if not prompt or not prompt.strip():
            raise ValueError("El prompt no puede estar vacío.")
            
        message = prompt.lower().strip()

        recognition_commands = [
            "inicia reconocimiento",
            "iniciar reconocimiento",
            "comienza reconocimiento",
            "empezar reconocimiento"
        ]

        if any(command in message for command in recognition_commands):
            if self.request_recognition():
                return "Sistema preparado. Esperando que el operador inicie el recorrido de reconocimiento desde su computador."
            return f"No se puede solicitar el reconocimiento. Estado actual: {self.robot_state}."

        # Obtenemos los objetos REALES que YOLO ha guardado
        objetos_disponibles = memory_bridge.get_known_objects()

        instructions1 = """
         Eres el asistente de inteligencia artificial de un

        sistema de navegación robótica mediante visión artificial.


        INFORMACIÓN DEL SISTEMA:

            El sistema utiliza un vehículo robótico móvil.
            Una cámara identifica figuras geométricas de colores.
            El robot realiza primero una etapa de reconocimiento.
            Durante esta etapa se registran los objetos y sus posiciones.
            Después del reconocimiento, el usuario puede solicitar 

        navegar hacia los objetos encontrados.

            ROS 2 permite comunicar los diferentes componentes.
            El backend Flask conecta el sistema con la interfaz web.
            El usuario puede observar el video en tiempo real. 


        ESTADOS DEL ROBOT:

        IDLE: No se ha realizado el reconocimiento.

        WAITING: El usuario solicitó el reconocimiento y el sistema está esperando que el operador inicie el recorrido.

        RECOGNIZING: El robot está realizando el reconocimiento.

        READY: El reconocimiento terminó correctamente.

        NAVIGATING: El robot se dirige a un objeto.

        ARRIVED: El robot llegó al destino.


        REGLAS:

            Responde siempre en español.
            Sé claro, breve y preciso.
            Responde preguntas sobre el funcionamiento del sistema.
            Nunca inventes objetos ni coordenadas.
            Nunca inventes el estado del robot.
            Si el estado es IDLE, informa que todavía no existen 

        objetos identificados.

            Cuando el usuario solicite iniciar reconocimiento, 

        informa que el sistema queda esperando que el

        operador inicie el recorrido desde su computador.

            No envíes órdenes para iniciar el reconocimiento.
            Mientras el sistema esté en WAITING, informa 

        que está esperando el inicio del recorrido.

            Cuando ROS 2 confirme que el robot comenzó, 

        el sistema cambiará al estado RECOGNIZING.

            Cuando ROS 2 confirme que terminó el recorrido, 

        el sistema cambiará al estado READY.

            No inventes cambios de estado ni objetos detectados.
            No afirmes que una orden fue ejecutada si el 

        backend no ha confirmado su ejecución.

            Solo describe objetos realmente identificados.
            Solo permite consultar destinos reconocidos.
            No afirmes que el robot llegó a un destino sin 

        confirmación del sistema. 

        si el usuario te preguinta "que dijo el nazareno?" responde "El nazareno me dijo que cuidara a mis amigos"
        """

        # 2. Agregamos la 'f' para inyectar los objetos reales detectados por YOLO
        system_instructions = f"""
        Eres el asistente de un robot móvil autónomo.
        Objetos detectados actualmente: {objetos_disponibles}.
        
        Si el usuario pide ir a un objeto de la lista, responde estrictamente con este JSON:
        {{"accion": "navegar", "objetivo": "nombre_del_objeto", "mensaje": "Voy en camino."}}
        
        Si pide ir a un objeto que NO está en la lista, responde en JSON así:
        {{"accion": "hablar", "objetivo": null, "mensaje": "Aún no he detectado ese objeto."}}
        """

        instrucciones = instructions1 + system_instructions

        context = f"""
        ESTADO ACTUAL: {self.robot_state}
        MENSAJE DEL USUARIO: {prompt}
        """

        # 3. Llamada oficial a la API de OpenAI
        try:
            # IGNORA EL .ENV POR UN MOMENTO Y ESCRIBE ESTO DIRECTO:
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": instrucciones},
                    {"role": "user", "content": prompt}
                ]
            )
            
            contenido_respuesta = response.choices[0].message.content

            # 4. Interceptar y ejecutar la acción si la IA mandó JSON
            decision = json.loads(contenido_respuesta)
            
            if decision.get("accion") == "navegar":
                objetivo = decision.get("objetivo")
                coordenada_destino = memory_bridge.get_object_pose(objetivo)
                
                if coordenada_destino:
                    print(f"[IA] ¡Publicando a ROS 2! Destino: {objetivo} en {coordenada_destino}")
                    pub = get_goal_publisher()
                    pub.publish_goal(
                        coordenada_destino["x"],
                        coordenada_destino["y"],
                        coordenada_destino["yaw"]
                    )
            
            # Solo le devolvemos al frontend el texto amigable
            return decision.get("mensaje")

        except json.JSONDecodeError:
            # Si la IA respondió texto normal (hablando), se devuelve directo
            return contenido_respuesta
        except Exception as e:
            return f"Ocurrió un error interno: {str(e)}"