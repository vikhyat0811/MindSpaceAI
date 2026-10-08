from app.digital_twin.environment import create_default_environment
from app.digital_twin.twin import DigitalTwin
from app.digital_twin.actions import DigitalTwinActionExecutor


def test_default_environment_creation():
    environment = create_default_environment()

    assert environment.environment_id == "env-001"
    assert "lamp_01" in environment.devices
    assert "fan_01" in environment.devices
    assert "tv_01" in environment.devices


def test_digital_twin_reads_state():
    environment = create_default_environment()
    twin = DigitalTwin(environment)

    state = twin.get_state()

    assert state.environment.environment_id == "env-001"
    assert "lamp_01" in state.environment.devices


def test_successful_action_updates_twin():
    environment = create_default_environment()
    twin = DigitalTwin(environment)
    executor = DigitalTwinActionExecutor(twin)

    result = executor.execute(
        action="TURN_ON",
        target="lamp_01"
    )

    assert result.success is True
    assert twin.get_device("lamp_01").state == "ON"


def test_failed_action_does_not_update_twin():
    environment = create_default_environment()
    twin = DigitalTwin(environment)
    executor = DigitalTwinActionExecutor(twin)

    result = executor.execute(
        action="UNKNOWN_ACTION",
        target="lamp_01"
    )

    assert result.success is False
    assert twin.get_device("lamp_01").state == "OFF"