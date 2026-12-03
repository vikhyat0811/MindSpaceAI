"""Allowlisted action tools for the software Digital Twin."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ActionTool:
    name: str
    execution_action: str
    target_types: tuple[str, ...]


class ToolRegistry:
    """Resolve only the actions supported by the current virtual devices."""

    def __init__(self):
        self._tools = {
            action: ActionTool(
                name=action,
                execution_action=action,
                target_types=("*",),
            )
            for action in ("TURN_ON", "TURN_OFF")
        }

    def get(self, name: str) -> ActionTool | None:
        return self._tools.get(name)
