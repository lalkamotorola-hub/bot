# config.py
import os

# 🤖 Telegram
TELEGRAM_TOKEN = os.environ.get("TELEGRAM_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")

# 💎 Google Gemini
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY")

# 🖼️ Настройки изображений
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 МБ

# 🧠 Groq (Copilot)
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "YOUR_GROQ_API_KEY")
GROQ_MODEL = "llama3-70b-8192"

# 🌐 Принудительный русский язык
FORCE_RUSSIAN = True

# 🌐 Web UI
WEB_HOST = "0.0.0.0"
WEB_PORT = 10000