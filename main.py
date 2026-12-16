
from flask import Flask, request, jsonify
from flask_cors import CORS
import os

app = Flask(__name__)
CORS(app)

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "app": "ClipStudio",
        "status": "online",
        "version": "2.0"
    })

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/process", methods=["POST"])
def process_video():
    data = request.get_json(silent=True) or {}
    video_url = data.get("video_url", "").strip()

    if not video_url:
        return jsonify({
            "error": "Debes introducir un enlace."
        }), 400

    platforms = {
        "youtube.com": "YouTube",
        "youtu.be": "YouTube",
        "twitch.tv": "Twitch",
        "kick.com": "Kick",
        "tiktok.com": "TikTok",
        "instagram.com": "Instagram",
        "facebook.com": "Facebook"
    }

    platform = "Otra plataforma"

    for domain, name in platforms.items():
        if domain in video_url.lower():
            platform = name
            break

    return jsonify({
        "status": "received",
        "message": "Solicitud recibida correctamente.",
        "video_url": video_url,
        "platform": platform
    })

    content_type = data.get("content_type", "recorded")

    if not video_url:
        "platform": platform
        return jsonify({
            "error": "Debes introducir un enlace."
        }), 400

    if content_type not in ["recorded", "live"]:
        return jsonify({
            "error": "Tipo de contenido no válido."
        }), 400

    return jsonify({
        "status": "received",
        "message": "Solicitud recibida correctamente.",
        "content_type": content_type,
        "video_url": video_url
    })

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)


