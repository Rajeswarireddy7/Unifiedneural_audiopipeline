from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
import os
from scripts.run_pipeline import unified_pipeline

app = Flask(__name__, template_folder="templates", static_folder="static")
CORS(app)

UPLOAD_FOLDER = "data"
OUTPUT_FOLDER = "outputs"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/run", methods=["POST"])
def run():
    mixture = request.files.get("mixture")
    target = request.files.get("target")
    if mixture is None or target is None:
        return jsonify({"error":"Please upload both mixture and target files."}), 400

    mix_path = os.path.join(UPLOAD_FOLDER, "mixture_upload.wav")
    target_path = os.path.join(UPLOAD_FOLDER, "target_upload.wav")

    mixture.save(mix_path)
    target.save(target_path)

    result = unified_pipeline(mix_path, target_path, OUTPUT_FOLDER)

    # Convert numpy arrays to lists if needed (run_pipeline already does that)
    return jsonify(result)

@app.route("/download", methods=["GET"])
def download():
    path = os.path.join("outputs", "target_speaker.wav")
    if os.path.exists(path):
        return send_file(path, as_attachment=True)
    return ("File not found", 404)

if __name__ == "__main__":
    app.run(debug=True)
