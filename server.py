import os
from flask import Flask, request, jsonify, send_from_directory
import anthropic

app = Flask(__name__, static_folder=None)
client = anthropic.Anthropic()  # legge ANTHROPIC_API_KEY dall'ambiente
PASSWORD = os.environ["JARVIS_PASSWORD"]  # obbligatoria: protegge i tuoi crediti API
MODEL = os.environ.get("JARVIS_MODEL", "claude-sonnet-5-5")


@app.get("/")
def index():
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), "index.html")


@app.post("/api/chat")
def chat():
    if request.headers.get("X-Pass") != PASSWORD:
        return jsonify(error="unauthorized"), 401
    prompt = (request.get_json(silent=True) or {}).get("prompt", "")[:8000]
    if not prompt:
        return jsonify(error="empty"), 400
    resp = client.messages.create(
        model=MODEL,
        max_tokens=500,
        tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 3}],
        messages=[{"role": "user", "content": prompt}],
    )
    text = "".join(b.text for b in resp.content if b.type == "text").strip()
    return jsonify(text=text)
