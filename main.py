
from flask import Flask, request, jsonify
from flask_cors import CORS
from google import genai
import os

app = Flask(__name__)
CORS(app)

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "app": "ClipStudio",
        "status": "online",
        "version": "3.0"
    })

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/ai-test", methods=["GET"])
def ai_test():
    try:
        api_key = os.environ.get("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("Falta GEMINI_API_KEY en Render")

        client = genai.Client(api_key=api_key)

        response = client.models.generate_content(
            model="gemini-2.5-flash",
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

api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Render no está encontrando GEMINI_API_KEY")

client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model="gemini-3.8-flash",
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

