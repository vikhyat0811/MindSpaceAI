from .actions import DigitalTwinActionExecutor, ActionExecutionResult
from .environment import create_default_environment
from .twin import DigitalTwin


class DigitalTwinService:
    """Single service boundary used later by Agentic AI/API layers."""

    def __init__(self):
        self.twin = DigitalTwin(create_default_environment())
        self.executor = DigitalTwinActionExecutor(self.twin)

    def get_state(self):
        return self.twin.get_state()

    def execute_action(self, action: str, target: str, speed=None) -> ActionExecutionResult:
        return self.executor.execute(action=action, target=target, speed=speed)


digital_twin_service = DigitalTwinService()
