"""Video-based room device suggestions using the YOLOE-26 nano model.

Videos are sampled in memory and are not persisted. The result is a draft for
the user to review; this module never creates or updates room devices.
"""

import os
import threading
from collections import defaultdict

_MODEL = None
_MODEL_LOCK = threading.Lock()
_ANALYSIS_LOCK = threading.Lock()

DEVICE_CLASSES = [
    ("fan", "fan"),
    ("air_conditioner", "air conditioner"),
    ("lamp", "lamp"),
    ("television", "television"),
    ("refrigerator", "refrigerator"),
    ("microwave", "microwave"),
    ("oven", "oven"),
    ("toaster", "toaster"),
    ("washing_machine", "washing machine"),
    ("dishwasher", "dishwasher"),
    ("vacuum_cleaner", "vacuum cleaner"),
    ("electric_kettle", "electric kettle"),
    ("speaker", "speaker"),
    ("computer_monitor", "computer monitor"),
    ("hair_dryer", "hair dryer"),
    ("light_fixture", "ceiling light fixture"),
]
_TYPE_BY_PROMPT = {prompt: device_type for device_type, prompt in DEVICE_CLASSES}

MAX_VIDEO_DURATION_SECONDS = 120
MAX_SAMPLED_FRAMES = 60
FRAME_SAMPLE_INTERVAL_SECONDS = 1.5
DETECTION_CONFIDENCE = 0.20


def _get_model():
    global _MODEL
    if _MODEL is not None:
        return _MODEL
    with _MODEL_LOCK:
        if _MODEL is not None:
            return _MODEL
        try:
            from ultralytics import YOLOE
        except ImportError as exc:
            raise RuntimeError(
                "Room analysis requires the optional Ultralytics package. "
                "Install backend requirements before analyzing a video."
            ) from exc
        model_name = os.getenv("ROOM_CV_MODEL_NAME", "yoloe-26n-seg.pt")
        try:
            model = YOLOE(model_name)
            model.set_classes([prompt for _, prompt in DEVICE_CLASSES])
        except Exception as exc:
            raise RuntimeError(
                "The room-analysis model could not be loaded. Check model access "
                "and allow its initial weights/text-encoder download."
            ) from exc
        _MODEL = model
        return _MODEL


def analyze_room_video(video_path: str) -> dict:
    """Serialize video inference so parallel uploads cannot exhaust the model host."""
    with _ANALYSIS_LOCK:
        return _analyze_room_video(video_path)


def _analyze_room_video(video_path: str) -> dict:
    """Sample a bounded video and aggregate visible-device suggestions by type."""
    try:
        import cv2
    except ImportError as exc:
        raise RuntimeError("OpenCV is required to read room walkthrough videos.") from exc

    capture = cv2.VideoCapture(video_path)
    if not capture.isOpened():
        capture.release()
        raise ValueError("The selected video could not be opened. Try an MP4 or MOV video.")
    try:
        fps = float(capture.get(cv2.CAP_PROP_FPS) or 0)
        frame_total = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if fps <= 0 or frame_total <= 0:
            raise ValueError("The video has no readable frames or duration metadata.")
        duration = frame_total / fps
        if duration > MAX_VIDEO_DURATION_SECONDS:
            raise ValueError(f"Room videos must be {MAX_VIDEO_DURATION_SECONDS} seconds or shorter.")

        desired_interval = max(1, int(fps * FRAME_SAMPLE_INTERVAL_SECONDS))
        max_stride = max(1, frame_total // MAX_SAMPLED_FRAMES)
        stride = max(desired_interval, max_stride)
        model = _get_model()
        found: dict[str, dict] = defaultdict(lambda: {"ranked_confidences": defaultdict(list), "ranked_frames": defaultdict(set)})
        sampled_frames = 0

        for frame_number in range(0, frame_total, stride):
            capture.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
            ok, frame = capture.read()
            if not ok or frame is None:
                continue
            sampled_frames += 1
            results = model.predict(frame, conf=DETECTION_CONFIDENCE, verbose=False)
            if not results:
                continue
            boxes = getattr(results[0], "boxes", None)
            if boxes is None:
                continue
            frame_detections: dict[str, list[float]] = defaultdict(list)
            for box in boxes:
                try:
                    class_index = int(box.cls.item())
                    confidence = float(box.conf.item())
                except (AttributeError, TypeError, ValueError):
                    continue
                prompt = model.names.get(class_index) if isinstance(model.names, dict) else model.names[class_index]
                device_type = _TYPE_BY_PROMPT.get(str(prompt).casefold())
                if device_type is None:
                    continue
                frame_detections[device_type].append(confidence)
            for device_type, confidences in frame_detections.items():
                for rank, confidence in enumerate(sorted(confidences, reverse=True)):
                    found[device_type]["ranked_confidences"][rank].append(confidence)
                    found[device_type]["ranked_frames"][rank].add(frame_number)

        if sampled_frames == 0:
            raise ValueError("No readable frames were found in the selected video.")

        devices = []
        labels = dict(DEVICE_CLASSES)
        for device_type, item in found.items():
            for rank, confidences in item["ranked_confidences"].items():
                label = labels[device_type].replace("_", " ").title()
                if len(item["ranked_confidences"]) > 1:
                    label = f"{label} {rank + 1}"
                devices.append({
                    "device_type": device_type,
                    "label": label,
                    "confidence": round(max(confidences), 4),
                    "frame_sightings": len(item["ranked_frames"][rank]),
                    "instance_number": rank + 1,
                })
        devices.sort(key=lambda item: item["confidence"], reverse=True)
        return {"sampled_frames": sampled_frames, "duration_seconds": round(duration, 2), "detected_devices": devices}
    finally:
        capture.release()
