
from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai
import os
import subprocess
import imageio_ffmpeg
from urllib.parse import urlparse
app = Flask(__name__)
CORS(app)


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "app": "ClipStudio",
        "status": "online",
        "version": "3.0"
    })


@app.route("/ffmpeg-test", methods=["GET"])
def ffmpeg_test():
    try:
        ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

        result = subprocess.run(
            [ffmpeg_path, "-version"],
            capture_output=True,
            text=True,
            timeout=15
        )

        return jsonify({
            "status": "success",
            "message": "Motor FFmpeg preparado.",
            "version": result.stdout.splitlines()[0]
        })

    except Exception as error:
        print("Error de FFmpeg:", str(error))

        return jsonify({
            "status": "error",
            "message": "No se pudo iniciar FFmpeg."
        }), 500
@app.route("/ai-test", methods=["GET"])
def ai_test():
    try:
        api_key = os.environ.get("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("Falta GEMINI_API_KEY en Render")

        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents="Responde exactamente: Gemini conectado a ClipStudio."
        )

        return jsonify({
            "status": "success",
            "message": response.text
        })

    except Exception as error:
        print("Error de Gemini:", str(error))

        return jsonify({
            "status": "error",
            "message": "No se pudo conectar con Gemini."
        }), 500



@app.route("/process", methods=["POST"])
def process_video():
    data = request.get_json(silent=True) or {}
    video_url = data.get("video_url", "").strip()

    if not video_url:
        return jsonify({
            "error": "Debes introducir un enlace."
        }), 400

    parsed = urlparse(video_url)
    host = (parsed.hostname or "").lower()

    if host not in ["youtube.com", "www.youtube.com",
                    "m.youtube.com", "youtu.be", "www.youtu.be"]:
        return jsonify({
            "error": "Por ahora ClipStudio analiza enlaces públicos de YouTube."
        }), 400

    try:
        api_key = os.environ.get("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("Falta GEMINI_API_KEY")

        client = genai.Client(api_key=api_key)

        interaction = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=[
                {
                    "type": "video",
                    "uri": video_url,
                    "processing": "agentic"
                },
                {
                    "type": "text",
                    "text": (
                        "Analiza este video. Identifica los momentos "
                        "más interesantes para crear clips cortos. "
                        "Indica sus tiempos de inicio y final, "
                        "qué sucede y por qué serían interesantes. "
                        "No inventes tiempos si no puedes determinarlos."
                    )
                }
            ]
        )

        return jsonify({
            "status": "success",
            "platform": "YouTube",
            "analysis": interaction.output_text
        })

    except Exception as error:
        print("Error analizando video:", str(error))

        return jsonify({
            "status": "error",
            "message": "No se pudo analizar el video."
        }), 500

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


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)

