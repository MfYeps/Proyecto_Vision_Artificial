from flask import request, jsonify
from core.memory import memory_bridge
from .agent_service import AIService

class AIController:

    def __init__(self):
        self.ai_service = AIService()

    def generate_text(self):
        try:
            data = request.get_json()

            if data is None:
                return jsonify({
                    "ok": False,
                    "message": "No se recibió información."
                }), 400

            prompt = data.get("prompt")

            if not isinstance(prompt, str) or not prompt.strip():
                return jsonify({
                    "ok": False,
                    "message": "Debe enviar un prompt."
                }), 400

            # 1. Obtienes la respuesta de la IA (el texto amigable)
            response_text = self.ai_service.generate_text(prompt)

            # 2. Lees la memoria para actualizar la UI del frontend
            objetos_actuales = memory_bridge.get_known_objects()

            # 3. Empaquetas absolutamente TODO en el return exitoso
            return jsonify({
                "ok": True,
                "message": "Respuesta generada correctamente.",
                "response": response_text,
                "robot_state": self.ai_service.robot_state,
                "detected_objects": objetos_actuales,
                "current_destination": "Cargando..." # O puedes dejarlo vacío por ahora
            }), 200

        except Exception as error:
            return jsonify({
                "ok": False,
                "message": str(error)
            }), 500