from flask import Flask, request, jsonify, send_file
import os
import threading
from werkzeug.utils import secure_filename
from detect import detect_helmet_and_triple_riding
from flask_cors import CORS
from mimetypes import guess_type

app = Flask(__name__)
CORS(app)

# ----------------------------
# Handle 413 Request Entity Too Large
# ----------------------------
@app.errorhandler(413)
def request_entity_too_large(error):
    return jsonify({'error': 'File too large. Max size is 100 MB.'}), 413

# ----------------------------
# Folders and Config
# ----------------------------
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'output'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app.config['MAX_CONTENT_LENGTH'] = 800 * 1024 * 1024  # 800 MB max upload
ALLOWED_EXTENSIONS = {'mp4', 'avi', 'mov', 'mkv'}

# ----------------------------
# Helper Functions
# ----------------------------
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def remove_files(*paths):
    for path in paths:
        try:
            os.remove(path)
        except Exception:
            pass

# ----------------------------
# Routes
# ----------------------------
@app.route('/')
def home():
    return "YOLO Backend Server is running!"

@app.route('/upload_video', methods=['POST'])
def upload_video():
    try:
        if 'video' not in request.files:
            return jsonify({'error': 'No video file provided.'}), 400

        video_file = request.files['video']
        if video_file.filename == '':
            return jsonify({'error': 'Empty filename.'}), 400

        if not allowed_file(video_file.filename):
            return jsonify({'error': 'File type not allowed.'}), 400

        filename = secure_filename(video_file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        video_file.save(input_path)

        output_filename = "annotated_" + os.path.splitext(filename)[0] + ".mp4"
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)

        # Run detection with both models
        detect_helmet_and_triple_riding(
            input_path, 
            output_path, 
            model_person_motorcycle_path="yolov8n.pt", 
            model_helmet_path="backend/helmet_nohelmet_yolov8.pt"
        )

        mime_type, _ = guess_type(output_path)
        response = send_file(output_path, mimetype=mime_type or 'application/octet-stream')

        # Clean up files asynchronously after sending
        threading.Thread(target=remove_files, args=(input_path, output_path)).start()

        return response

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ----------------------------
# Main
# ----------------------------
if __name__ == '__main__':
    app.run(debug=True)
