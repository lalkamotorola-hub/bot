# ai_engine.py
import google.generativeai as genai
from groq import Groq
from PIL import Image
import io
import asyncio
import os
from config import GEMINI_API_KEY, GROQ_API_KEY, GROQ_MODEL, FORCE_RUSSIAN
from database import get_history, save_message

# Настройка Gemini
genai.configure(api_key=GEMINI_API_KEY)

# Используем новую модель gemini-2.0-flash
try:
    gemini_text = genai.GenerativeModel("gemini-2.0-flash")
    gemini_vision = genai.GenerativeModel("gemini-2.0-flash")
    print("✅ Используется модель: gemini-2.0-flash")
except Exception as e:
    print(f"⚠️ Ошибка загрузки gemini-2.0-flash: {e}")
    # fallback на доступную модель
    try:
        gemini_text = genai.GenerativeModel("gemini-1.5-flash-latest")
        gemini_vision = genai.GenerativeModel("gemini-1.5-flash-latest")
        print("✅ Используется fallback модель: gemini-1.5-flash-latest")
    except:
        gemini_text = genai.GenerativeModel("gemini-pro")
        gemini_vision = genai.GenerativeModel("gemini-pro-vision")
        print("✅ Используется базовая модель: gemini-pro")

# Groq клиент
groq_client = Groq(api_key=GROQ_API_KEY)

# Принудительный русский
def enforce_russian(prompt):
    if FORCE_RUSSIAN:
        return f"Ответь только на русском языке. {prompt}"
    return prompt

# Gemini текст
async def gemini_text_response(user_id, prompt):
    prompt = enforce_russian(prompt)
    history = get_history(user_id)
    context = "\n".join([f"{m['role']}: {m['content']}" for m in history])
    full = context + f"\nuser: {prompt}"

    try:
        response = await asyncio.get_event_loop().run_in_executor(None, lambda: gemini_text.generate_content(full))
        answer = response.text
        save_message(user_id, "user", prompt)
        save_message(user_id, "assistant", answer)
        return "💎 Gemini: " + answer
    except Exception as e:
        return f"❌ Gemini ошибка: {e}"

# Gemini Vision (изображения)
async def gemini_vision_response(user_id, image_bytes, prompt="Опиши изображение"):
    prompt = enforce_russian(prompt)
    try:
        image = Image.open(io.BytesIO(image_bytes))
        response = await asyncio.get_event_loop().run_in_executor(
            None, lambda: gemini_vision.generate_content([prompt, image])
        )
        answer = response.text
        save_message(user_id, "user", "[изображение]")
        save_message(user_id, "assistant", answer)
        return "🖼️ Gemini Vision: " + answer
    except Exception as e:
        return f"❌ Ошибка изображения: {e}"

# Groq (Copilot - удалённая модель)
async def copilot_response(user_id, prompt):
    prompt = enforce_russian(prompt)
    history = get_history(user_id)
    messages = [{"role": m["role"], "content": m["content"]} for m in history]
    messages.append({"role": "user", "content": prompt})

    try:
        response = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: groq_client.chat.completions.create(
                model=GROQ_MODEL,
                messages=messages,
                temperature=0.7,
                max_tokens=1000
            )
        )
        answer = response.choices[0].message.content
        save_message(user_id, "user", prompt)
        save_message(user_id, "assistant", answer)
        return f"🦙 Copilot (Groq/{GROQ_MODEL}): {answer}"
    except Exception as e:
        return f"❌ Groq ошибка: {e}"