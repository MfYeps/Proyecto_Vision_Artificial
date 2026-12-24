class SemanticMemory:
    def __init__(self):
        # Diccionario que guardará: {"yellow circle": {"x": 1.2, "y": 0.5, ...}}
        self.discovered_objects = {}

    def save_object_pose(self, class_name, pose_dict):
        """YOLO llamará a esta función para guardar la coordenada"""
        self.discovered_objects[class_name] = pose_dict

    def get_object_pose(self, class_name):
        """El controlador de navegación llamará a esta función para extraer la coordenada"""
        return self.discovered_objects.get(class_name)

    def get_known_objects(self):
        """El agente IA llamará a esta función para saber qué hay en la memoria"""
        return list(self.discovered_objects.keys())

# Creamos UNA SOLA instancia global que importaremos en los demás archivos
memory_bridge = SemanticMemory()