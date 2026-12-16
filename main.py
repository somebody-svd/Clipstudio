main.py 
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "app": "ClipStudio",
        "status": "online",
        "message": "Servidor conectado correctamente"
    })

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

@app.route("/process", methods=["POST"])
def process_video():
    data = request.get_json(silent=True) or {}

    video_url = data.get("video_url")

    if not video_url:
        return jsonify({
            "error": "Falta el enlace del video"
        }), 400

    return jsonify({
        "status": "received",
        "message": "Video recibido. Listo para preparar el análisis.",
        "video_url": video_url
    })

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
