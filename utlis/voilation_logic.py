# utils/violation_logic.py

def detect_violations(results, model_names):
    person_boxes = []
    motorcycle_boxes = []

    for box in results.boxes:
        cls = int(box.cls[0])
        label = model_names[cls]

        x1, y1, x2, y2 = map(int, box.xyxy[0])
        box_coords = (x1, y1, x2, y2)

        if label == "person":
            person_boxes.append(box_coords)
        elif label == "motorcycle":
            motorcycle_boxes.append(box_coords)

    violations = []

    for mbox in motorcycle_boxes:
        px1, py1, px2, py2 = mbox
        rider_count = 0

        for pbox in person_boxes:
            x1, y1, x2, y2 = pbox

            # Check overlap of person with motorcycle box (IoU logic simplified)
            if x1 > px1 and x2 < px2 and y2 > py1:
                rider_count += 1

        if rider_count > 2:
            violations.append({
                "motorcycle_box": mbox,
                "violation": f"Triple Riding Detected ({rider_count})"
            })

    return violations
