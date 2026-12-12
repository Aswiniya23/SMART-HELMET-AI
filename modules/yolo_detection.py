
import subprocess
import imageio_ffmpeg
import cv2
from ultralytics import YOLO
import os


def detect_objects(video_path):

    print("Loading YOLOv12 model...")

    model = YOLO("yolo12n.pt")

    cap = cv2.VideoCapture(video_path)

    if not cap.isOpened():
        raise ValueError("Unable to open road video")

    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    os.makedirs("videos", exist_ok=True)

    output_path = "videos/detected_road.mp4"

    writer = cv2.VideoWriter(
        output_path,
        cv2.VideoWriter_fourcc(*"mp4v"),
        fps,
        (width, height)
    )

    if not writer.isOpened():
        cap.release()
        raise ValueError("Unable to create output video")

    detected_objects = set()

    frame_count = 0

    print("Starting video detection...")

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

        if frame_count % 50 == 0:
            print(f"Processed {frame_count}/{total_frames} frames")

    cap.release()
    writer.release()

    print("Video detection completed!")

    # Get FFmpeg executable path
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    # Convert video into browser-compatible MP4
    converted_path = "videos/detected_road_playable.mp4"

    command = [
        ffmpeg_exe,
        "-y",
        "-i", output_path,
        "-vcodec", "libx264",
        "-pix_fmt", "yuv420p",
        "-acodec", "aac",
        "-movflags", "+faststart",
        converted_path
    ]

    print("Converting video for browser playback...")

    subprocess.run(command, check=True)

    print("Video conversion completed!")

    return converted_path, detected_objects
