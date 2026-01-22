// Get DOM elements
const imageUpload = document.getElementById("imageUpload");
const preview = document.getElementById("preview");
const resultsDiv = document.getElementById("results");

// Listen for file input changes (user uploads an image)
imageUpload.addEventListener("change", async (event) => {
  const file = event.target.files[0]; // Get uploaded file
  if (!file) return; // If no file, do nothing

  // Show image preview
  preview.src = URL.createObjectURL(file);

  // Show loading message
  resultsDiv.innerHTML = "Detecting helmets...";

  // Prepare form data for POST request
  const formData = new FormData();
  formData.append("file", file);

  try {
    // Send POST request with image file to backend detect endpoint
    const response = await fetch("http://localhost:8000/detect", {
      method: "POST",
      body: formData,
    });

    // Parse response JSON
    const data = await response.json();

    // Clear previous results and boxes
    resultsDiv.innerHTML = "";
    clearBoundingBoxes();

    // If no detections found
    if (!data.detections || data.detections.length === 0) {
      resultsDiv.innerText = "No helmets detected.";
      return;
    }

    // Draw bounding boxes for all detections
    data.detections.forEach((det) => {
      const bbox = det.bbox; // [x1, y1, x2, y2]
      const className = det.class_name;
      const confidence = (det.confidence * 100).toFixed(1);

      drawBoundingBox(bbox, `${className} (${confidence}%)`);
    });

  } catch (error) {
    // Show error message if fetch fails
    resultsDiv.innerText = "Error: " + error.message;
  }
});

/**
 * Draws a bounding box and label on the screen over the image
 * @param {Array} bbox - Array of [x1, y1, x2, y2]
 * @param {string} label - Label text to show
 */
function drawBoundingBox(bbox, label) {
  const [x1, y1, x2, y2] = bbox;
  const box = document.createElement("div");
  box.classList.add("bbox");

  // Get position and size of the displayed image
  const imgRect = preview.getBoundingClientRect();

  // Calculate scale factors between natural and displayed image size
  const scaleX = imgRect.width / preview.naturalWidth;
  const scaleY = imgRect.height / preview.naturalHeight;

  // Position and size bounding box with scale
  box.style.left = imgRect.left + x1 * scaleX + "px";
  box.style.top = imgRect.top + y1 * scaleY + "px";
  box.style.width = (x2 - x1) * scaleX + "px";
  box.style.height = (y2 - y1) * scaleY + "px";

  box.style.position = "fixed";
  box.style.zIndex = 1000;
  box.style.border = "2px solid red";

  // Create and add label div inside bounding box
  const labelDiv = document.createElement("div");
  labelDiv.style.position = "absolute";
  labelDiv.style.backgroundColor = "red";
  labelDiv.style.color = "white";
  labelDiv.style.padding = "2px 6px";
  labelDiv.style.fontSize = "12px";
  labelDiv.style.fontWeight = "700";
  labelDiv.style.borderRadius = "0 0 4px 4px";
  labelDiv.style.top = "-22px";
  labelDiv.style.left = "0";
  labelDiv.innerText = label;

  box.appendChild(labelDiv);
  document.body.appendChild(box);
}

/**
 * Clears all bounding boxes from the screen
 */
function clearBoundingBoxes() {
  document.querySelectorAll(".bbox").forEach((el) => el.remove());
}
