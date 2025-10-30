from flask import Flask, request, jsonify
from yt_dlp import YoutubeDL
import os, base64, tempfile

app = Flask(__name__)

# Optional: Instagram cookie file (for private/login-required videos)
COOKIES_B64 = os.getenv("INSTA_COOKIES_B64")
COOKIES_FILE = None

if COOKIES_B64:
    try:
        COOKIES_FILE = tempfile.NamedTemporaryFile(delete=False)
        COOKIES_FILE.write(base64.b64decode(COOKIES_B64))
        COOKIES_FILE.flush()
        print("✅ Cookies loaded successfully")
    except Exception as e:
        print("⚠️ Error loading cookies:", e)

def fetch_video_url(url: str):
    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "forceurl": True,
        "format": "best"
    }
    if COOKIES_FILE:
        ydl_opts["cookiefile"] = COOKIES_FILE.name

    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            if isinstance(info, dict):
                if "url" in info:
                    return info["url"]
                if "formats" in info and len(info["formats"]) > 0:
                    return info["formats"][-1]["url"]
    except Exception as e:
        print("yt-dlp error:", e)
    return None

@app.route("/", methods=["GET"])
def home():
    return jsonify({"status": "ok", "message": "Instagram Downloader API ready 🚀"}), 200

@app.route("/api/download", methods=["GET"])
def download():
    url = request.args.get("url", "").strip()
    if not url:
        return jsonify({"success": False, "error": "Missing url parameter"}), 400

    video_url = fetch_video_url(url)
    if video_url:
        return jsonify({"success": True, "video_url": video_url}), 200
    return jsonify({"success": False, "error": "Failed to fetch video"}), 404

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
