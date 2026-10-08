from .models import DeviceState, EnvironmentState


def create_default_environment() -> EnvironmentState:
    """Create the small software-only room used by the prototype.

    Device availability is explicit; the agent must not invent devices.
    """
    return EnvironmentState(
        environment_id="env-001",
        name="MindSpaceAI Demo Room",
        user_position=None,
        user_orientation=None,
        devices={
            "lamp_01": DeviceState(
                device_id="lamp_01",
                name="Lamp",
                device_type="lamp",
                state="OFF",
                position=(3.0, 4.0),
                available_actions=["TURN_ON", "TURN_OFF"],
            ),
            "fan_01": DeviceState(
                device_id="fan_01",
                name="Fan",
                device_type="fan",
                state="OFF",
                speed=1,
                position=(4.1, 3.0),
                available_actions=["TURN_ON", "TURN_OFF", "SET_SPEED"],
            ),
            "tv_01": DeviceState(
                device_id="tv_01",
                name="TV",
                device_type="tv",
                state="OFF",
                position=None,
                available_actions=["TURN_ON", "TURN_OFF"],
            ),
        },
        detected_objects=[],
    )
