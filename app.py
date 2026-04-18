import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET", "change-me")
TELEGRAM_API = f"https://api.telegram.org/bot{BOT_TOKEN}"

def send_message(chat_id, text):
    url = f"{TELEGRAM_API}/sendMessage"
    payload = {
        "chat_id": chat_id,
        "text": text
    }
    requests.post(url, json=payload, timeout=15)

@app.get("/")
def home():
    return "Bot is running!", 200

@app.post("/webhook")
def webhook():
    # بررسی secret header برای اینکه مطمئن شوی درخواست از webhook خودت آمده
    secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token")
    if secret != WEBHOOK_SECRET:
        return jsonify({"ok": False, "error": "unauthorized"}), 403

    update = request.get_json(silent=True) or {}

    message = update.get("message")
    if not message:
        return jsonify({"ok": True})

    chat_id = message["chat"]["id"]
    text = message.get("text", "")

    if text == "/start":
        send_message(chat_id, "سلام 👋\nربات روی Render بالا اومده و آماده است.")
    elif text:
        send_message(chat_id, f"تو نوشتی: {text}")
    else:
        send_message(chat_id, "فعلاً فقط پیام متنی را پشتیبانی می‌کنم.")

    return jsonify({"ok": True})

if __name__ == "__main__":
    port = int(os.getenv("PORT", 10000))
    app.run(host="0.0.0.0", port=port)