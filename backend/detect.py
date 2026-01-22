import cv2
from ultralytics import YOLO
import os

def detect_helmet_and_triple_riding(input_video_path, output_video_path,
                                    model_person_motorcycle_path="yolov8n.pt",
                                    model_helmet_path="helmet_nohelmet_yolov8.pt"):
    print(f"Loading models...")
    model_pm = YOLO(model_person_motorcycle_path)
    model_helmet = YOLO(model_helmet_path)

    print("Person/Motorcycle model classes:", model_pm.names)
    print("Helmet model classes:", model_helmet.names)

    os.makedirs(os.path.dirname(output_video_path), exist_ok=True)

    cap = cv2.VideoCapture(input_video_path)
    if not cap.isOpened():
        raise Exception(f"Cannot open video file: {input_video_path}")

    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    if not output_video_path.endswith('.mp4'):
        output_video_path = os.path.splitext(output_video_path)[0] + '.mp4'

    out = cv2.VideoWriter(output_video_path, fourcc, fps, (width, height))
    if not out.isOpened():
        raise Exception(f"Cannot open video writer for: {output_video_path}")

    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1

        # Run first model: person + motorcycle detection
        results_pm = model_pm(frame)[0]
        person_boxes = []
        motorcycle_boxes = []

        for r in results_pm.boxes:
            cls = int(r.cls[0])
            x1, y1, x2, y2 = map(int, r.xyxy[0])
            label = model_pm.names[cls].lower()
            conf = float(r.conf[0])

            if label == "person":
                person_boxes.append((x1, y1, x2, y2))
                color = (0, 255, 0)  # green
            elif label == "motorcycle":
                motorcycle_boxes.append((x1, y1, x2, y2))
                color = (255, 0, 0)  # blue
            else:
                continue

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        # Run second model: helmet / no helmet detection
        results_helmet = model_helmet(frame)[0]
        helmet_boxes = []
        no_helmet_boxes = []

        for r in results_helmet.boxes:
            cls = int(r.cls[0])
            x1, y1, x2, y2 = map(int, r.xyxy[0])
            label_raw = model_helmet.names[cls].lower().strip()
            conf = float(r.conf[0])

            if label_raw == "with helmet" or label_raw == "helmet":
                helmet_boxes.append((x1, y1, x2, y2))
                label = "helmet"
                color = (0, 255, 255)  # yellow
            elif label_raw in ["without helmet", "no helmet"]:
                no_helmet_boxes.append((x1, y1, x2, y2))
                label = "no_helmet"
                color = (0, 0, 255)  # red
            else:
                continue

            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            cv2.putText(frame, f"{label} {conf:.2f}", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

        # Triple riding detection
        for mbox in motorcycle_boxes:
            mx1, my1, mx2, my2 = mbox
            rider_count = 0
            for pbox in person_boxes:
                px1, py1, px2, py2 = pbox
                if px1 > mx1 and px2 < mx2 and py2 > my1:
                    rider_count += 1
            if rider_count > 2:
                cv2.putText(frame, f"⚠️ Triple Riding Detected ({rider_count})", (mx1, my2 + 25),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        # Helmet violation detection
        for pbox in person_boxes:
            px1, py1, px2, py2 = pbox

            # Check if person is on motorcycle
            on_motorcycle = False
            for mbox in motorcycle_boxes:
                mx1, my1, mx2, my2 = mbox
                if px1 > mx1 and px2 < mx2 and py2 > my1:
                    on_motorcycle = True
                    break

            if not on_motorcycle:
                continue

            helmet_found = False
            no_helmet_found = False

            for hbox in helmet_boxes:
                hx1, hy1, hx2, hy2 = hbox
                if hx1 > px1 and hx2 < px2 and hy2 < py2 and hy2 > py1:
                    helmet_found = True
                    break

            for nhbox in no_helmet_boxes:
                nhx1, nhy1, nhx2, nhy2 = nhbox
                if nhx1 > px1 and nhx2 < px2 and nhy2 < py2 and nhy2 > py1:
                    no_helmet_found = True
                    break

            if no_helmet_found and not helmet_found:
                cv2.putText(frame, "🚫 No Helmet Detected!", (px1, py1 - 15),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        if frame_count % 30 == 0:
            print(f"Processed {frame_count} frames...")

        out.write(frame)

    cap.release()
    out.release()
    print(f"Processing complete. Output saved at: {output_video_path}")
