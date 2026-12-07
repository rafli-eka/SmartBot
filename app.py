import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from db import init_db, create_chat, list_chats, get_messages, save_message, delete_chat
from ai import generate_reply

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "change-this-secret-key")

with app.app_context():
    init_db()

@app.get("/")
def index():
    chats = list_chats()
    active_id = request.args.get("chat_id", type=int)
    if active_id and not any(c["id"] == active_id for c in chats):
        active_id = None
    if not active_id and chats:
        active_id = chats[0]["id"]
    if not active_id:
        active_id = create_chat()
        chats = list_chats()
    messages = get_messages(active_id)
    return render_template("index.html", chats=chats, active_id=active_id, messages=messages)

@app.post("/api/chats")
def new_chat():
    chat_id = create_chat()
    return jsonify({"chat_id": chat_id})

@app.get("/api/chats/<int:chat_id>/messages")
def chat_messages(chat_id):
    return jsonify({"messages": get_messages(chat_id)})

@app.post("/api/chats/<int:chat_id>/messages")
def send_message(chat_id):
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Pesan tidak boleh kosong."}), 400
    if len(message) > 8000:
        return jsonify({"error": "Pesan terlalu panjang (maksimal 8.000 karakter)."}), 400

    history = get_messages(chat_id)
    if not history and not any(c["id"] == chat_id for c in list_chats()):
        return jsonify({"error": "Percakapan tidak ditemukan."}), 404

    save_message(chat_id, "user", message)
    # Kirim riwayat terbaru agar AI memahami konteks percakapan.
    context = history[-20:] + [{"role": "user", "content": message}]
    try:
        answer = generate_reply(context)
    except RuntimeError as exc:
        return jsonify({"error": str(exc)}), 503
    except Exception:
        app.logger.exception("Gagal menghubungi layanan AI")
        return jsonify({"error": "Terjadi kesalahan saat menghubungi AI. Periksa koneksi dan konfigurasi API."}), 502

    save_message(chat_id, "assistant", answer)
    return jsonify({"reply": answer})

@app.delete("/api/chats/<int:chat_id>")
def remove_chat(chat_id):
    delete_chat(chat_id)
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG", "1") == "1")
