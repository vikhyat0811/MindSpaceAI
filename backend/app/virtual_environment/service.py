from .environment import VirtualEnvironment
from .executor import VirtualEnvironmentExecutor


class VirtualEnvironmentService:
    """Stable service boundary for future Agentic AI and API integration."""

    def __init__(self):
        self.environment = VirtualEnvironment()
        self.executor = VirtualEnvironmentExecutor(self.environment)

    def get_state(self):
        return self.environment.get_state()

    def execute_action(self, action: str, target: str, value=None) -> dict:
        return self.executor.execute(action, target, value)


virtual_environment_service = VirtualEnvironmentService()
