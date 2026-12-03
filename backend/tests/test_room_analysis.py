from types import SimpleNamespace

from app.api import routes_virtual_environment
from app.cv import room_analyzer


def test_video_analysis_returns_reviewable_device_suggestions(monkeypatch):
    class Capture:
        frame = -1
        def __init__(self, _path): pass
        def isOpened(self): return True
        def get(self, prop): return {1: 1.0, 2: 2}[prop]
        def set(self, _prop, value): self.frame = int(value)
        def read(self): return True, self.frame
        def release(self): pass

    class Box:
        def __init__(self, cls, confidence):
            self.cls = SimpleNamespace(item=lambda: cls)
            self.conf = SimpleNamespace(item=lambda: confidence)

    class Model:
        names = {0: "fan", 1: "television"}
        def predict(self, frame, **_kwargs):
            boxes = [Box(0, 0.8), Box(0, 0.7)] if frame == 0 else [Box(0, 0.9), Box(1, 0.95)]
            return [SimpleNamespace(boxes=boxes)]

    fake_cv2 = SimpleNamespace(
        VideoCapture=Capture,
        CAP_PROP_FPS=1,
        CAP_PROP_FRAME_COUNT=2,
        CAP_PROP_POS_FRAMES=3,
    )
    monkeypatch.setitem(__import__("sys").modules, "cv2", fake_cv2)
    monkeypatch.setattr(room_analyzer, "_get_model", lambda: Model())

    result = room_analyzer.analyze_room_video("walkthrough.mp4")

    assert result["sampled_frames"] == 2
    assert len(result["detected_devices"]) == 3
    assert [item["label"] for item in result["detected_devices"]] == ["Television", "Fan 1", "Fan 2"]
    assert result["detected_devices"][1]["frame_sightings"] == 2


def test_reviewed_room_import_creates_only_requested_devices(monkeypatch):
    captured = {}
    monkeypatch.setattr(
        routes_virtual_environment,
        "get_or_create_digital_twin_for_user",
        lambda _user_id: {"roomId": "room_default", "objectStates": {"lamp_existing": {}}, "version": 4},
    )
    monkeypatch.setattr(
        routes_virtual_environment,
        "add_devices_for_user",
        lambda _user_id, devices, room_id: captured.update(devices=devices, room_id=room_id) or True,
    )
    request = routes_virtual_environment.RoomDeviceImportRequest.model_validate({
        "devices": [{"device_type": "ceiling fan", "name": "Bedroom fan"}],
    })

    result = routes_virtual_environment.import_reviewed_room_devices(
        request, {"_id": "user-1"}, "room_default",
    )

    assert result["imported_count"] == 1
    assert result["room_id"] == "room_default"
    device = next(iter(captured["devices"].values()))
    assert device["name"] == "Bedroom fan"
    assert device["deviceType"] == "ceiling_fan"
    assert device["state"] == "OFF"
