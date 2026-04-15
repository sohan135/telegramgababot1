import os
import telebot
import requests
from flask import Flask, request

# Environment variables (set these in Render dashboard)
BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")
HF_TOKEN = os.environ.get("HF_TOKEN")

# Telegram bot setup
bot = telebot.TeleBot(BOT_TOKEN)

# Flask app (for webhook)
app = Flask(__name__)

# Hugging Face API config
HF_API_URL = "https://router.huggingface.co/v1/chat/completions"
MODEL = "deepseek-ai/DeepSeek-R1:hyperbolic"

headers = {
    "Authorization": f"Bearer {HF_TOKEN}",
    "Content-Type": "application/json"
}

# Function to get AI response
def get_ai_response(user_message):
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": user_message}
        ]
    }

    try:
        response = requests.post(HF_API_URL, headers=headers, json=payload)
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"Error: {str(e)}"

# Telegram message handler
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_text = message.text
    reply = get_ai_response(user_text)
    bot.reply_to(message, reply)

# Webhook route
@app.route(f"/{BOT_TOKEN}", methods=["POST"])
def webhook():
    json_str = request.get_data().decode("UTF-8")
    update = telebot.types.Update.de_json(json_str)
    bot.process_new_updates([update])
    return "OK", 200

# Home route
@app.route("/")
def home():
    return "Bot is running!"

# Start webhook
if __name__ == "__main__":
    bot.remove_webhook()
    
    # Replace with your Render app URL
    RENDER_URL = os.environ.get("RENDER_EXTERNAL_URL")
    
    bot.set_webhook(url=f"{RENDER_URL}/{BOT_TOKEN}")
    
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
