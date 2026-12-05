from .environment import VirtualEnvironment


class VirtualEnvironmentExecutor:
    """Controlled action boundary for the Agent/API layers."""

    def __init__(self, environment: VirtualEnvironment):
        self.environment = environment

    def execute(self, action: str, target: str, value=None, property_name=None, property_value=None) -> dict:
        return self.environment.execute(
            action=action,
            target=target,
            value=value,
            property_name=property_name,
            property_value=property_value,
        )
