import os
import subprocess
import uuid
from pathlib import Path

import cv2
import imageio_ffmpeg
from ultralytics import YOLO


BASE_DIR = Path(__file__).resolve().parent.parent
VIDEO_DIR = BASE_DIR / "videos"
MODEL_PATH = BASE_DIR / "yolo12n.pt"

VIDEO_DIR.mkdir(exist_ok=True)

_model = None


def load_yolo_model():

    global _model

    if _model is None:

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"YOLO model not found: {MODEL_PATH}"
            )

        _model = YOLO(str(MODEL_PATH))

    return _model


def detect_objects(video_path, progress_callback=None):

    model = load_yolo_model()

    video_path = Path(video_path)

    if not video_path.exists():
        raise FileNotFoundError("Input video not found.")

    cap = cv2.VideoCapture(str(video_path))

    if not cap.isOpened():
        raise ValueError("Unable to open input video.")

    fps = cap.get(cv2.CAP_PROP_FPS)

    if not fps or fps <= 0:
        fps = 25

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    unique_id = uuid.uuid4().hex[:8]

    raw_output = VIDEO_DIR / f"detected_{unique_id}_raw.mp4"

    final_output = VIDEO_DIR / f"detected_{unique_id}.mp4"

    writer = cv2.VideoWriter(
        str(raw_output),
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    if not writer.isOpened():

        cap.release()

        raise ValueError("Unable to create processed video.")

    detected_objects = set()

    frame_count = 0

    try:

        while True:

            ret, frame = cap.read()

            if not ret:
                break

            results = model(frame, verbose=False)

            for result in results:

                for box in result.boxes:

                    class_id = int(box.cls[0])

                    object_name = model.names[class_id]

                    detected_objects.add(object_name)

                annotated_frame = result.plot()

                writer.write(annotated_frame)

            frame_count += 1

            if progress_callback and total_frames > 0:

                progress_callback(
                    min(frame_count / total_frames, 1.0)
                )

    finally:

        cap.release()

        writer.release()

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    command = [
        ffmpeg_exe,
        "-y",
        "-i",
        str(raw_output),
        "-vcodec",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-acodec",
        "aac",
        "-movflags",
        "+faststart",
        str(final_output)
    ]

    try:

        subprocess.run(
            command,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )

    except Exception:

        if raw_output.exists():
            raw_output.unlink()

        raise

    if raw_output.exists():
        raw_output.unlink()

    return str(final_output), detected_objects