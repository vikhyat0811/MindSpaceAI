from app.virtual_environment.environment import VirtualEnvironment
from app.virtual_environment.executor import VirtualEnvironmentExecutor
from app.virtual_environment.models import VirtualObject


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


def test_configured_device_property_updates_without_changing_power_state():
    env = VirtualEnvironment()
    env._state.objects["air_conditioner_01"] = VirtualObject(
        object_id="air_conditioner_01",
        name="Bedroom AC",
        object_type="air_conditioner",
        state="OFF",
        properties={"mode": "Cool"},
        property_options={"mode": ["Cool", "Heat", "Fan"]},
        property_labels={"mode": "Mode"},
        available_actions=["TURN_ON", "TURN_OFF", "SET_PROPERTY"],
    )

    result = VirtualEnvironmentExecutor(env).execute(
        "SET_PROPERTY", "air_conditioner_01", property_name="mode", property_value="Heat"
    )

    updated = env.get_object("air_conditioner_01")
    assert result["success"] is True
    assert updated.state == "OFF"
    assert updated.properties["mode"] == "Heat"


def test_configured_device_property_rejects_unlisted_values():
    env = VirtualEnvironment()
    env._state.objects["lamp_custom"] = VirtualObject(
        object_id="lamp_custom",
        name="Desk Lamp",
        object_type="lamp",
        state="OFF",
        properties={"brightness": "Low"},
        property_options={"brightness": ["Low", "High"]},
        available_actions=["TURN_ON", "TURN_OFF", "SET_PROPERTY"],
    )

    result = VirtualEnvironmentExecutor(env).execute(
        "SET_PROPERTY", "lamp_custom", property_name="brightness", property_value="Maximum"
    )

    assert result["success"] is False
    assert env.get_object("lamp_custom").properties["brightness"] == "Low"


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
