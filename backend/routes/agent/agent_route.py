from flask import Blueprint

from .agent_controller import AIController


agent_bp = Blueprint(
    'agent',
    __name__,
    url_prefix='/api/agent'
)

agent_controller = AIController()


@agent_bp.route('/text', methods=['POST'])
def generate_text():
    return agent_controller.generate_text()