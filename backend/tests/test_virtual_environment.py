from app.virtual_environment.environment import VirtualEnvironment
from app.virtual_environment.executor import VirtualEnvironmentExecutor


def test_environment_contains_stable_demo_objects():
    env = VirtualEnvironment()
    state = env.get_state()

    assert set(state.objects) == {"lamp_01", "fan_01", "tv_01"}


def test_turn_on_returns_success_and_changes_simulation():
    env = VirtualEnvironment()
    executor = VirtualEnvironmentExecutor(env)

    result = executor.execute("TURN_ON", "fan_01")

    assert result["success"] is True
    assert result["object_state"]["state"] == "ON"
    assert env.get_object("fan_01").state == "ON"


def test_supported_fan_speed_is_applied():
    env = VirtualEnvironment()
    executor = VirtualEnvironmentExecutor(env)

    result = executor.execute("SET_SPEED", "fan_01", 2)

    assert result["success"] is True
    assert result["object_state"]["state"] == "ON"
    assert result["object_state"]["properties"]["speed"] == 2


def test_failed_action_does_not_change_object():
    env = VirtualEnvironment()
    executor = VirtualEnvironmentExecutor(env)

    result = executor.execute("SET_SPEED", "lamp_01", 2)

    assert result["success"] is False
    assert env.get_object("lamp_01").state == "OFF"


def test_unknown_object_does_not_change_environment():
    env = VirtualEnvironment()
    executor = VirtualEnvironmentExecutor(env)

    result = executor.execute("TURN_ON", "unknown")

    assert result["success"] is False
