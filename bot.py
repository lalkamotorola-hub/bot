# bot.py
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
from telegram.request import HTTPXRequest
import asyncio
import nest_asyncio
from config import TELEGRAM_TOKEN
from ai_engine import gemini_text_response, gemini_vision_response, copilot_response
from database import init_db, clear_history, set_user_model_choice, get_user_model_choice

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Привет! Я — бот с ИИ, отвечаю только на русском.\n"
        "Команды:\n"
        "/gemini — выбрать Gemini\n"
        "/copilot — выбрать Copilot (Llama 3 70B)\n"
        "/current — узнать текущую модель\n"
        "/clear — очистить историю\n"
        "Просто напиши сообщение — отвечу выбранной моделью!\n"
        "Отправь фото — проанализирую!"
    )

async def set_gemini(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    set_user_model_choice(user_id, "gemini")
    await update.message.reply_text("✅ Выбран: Gemini")

async def set_copilot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    set_user_model_choice(user_id, "copilot")
    await update.message.reply_text("✅ Выбран: Copilot (Llama 3 70B)")

async def current_model(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    choice = get_user_model_choice(user_id)
    model_name = "Gemini" if choice == "gemini" else "Copilot (Llama 3 70B)"
    await update.message.reply_text(f"🧠 Текущая модель: {model_name}")

async def cmd_gemini_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = " ".join(context.args)
    if not prompt:
        return await update.message.reply_text("UsageId: /ask_gemini Как работает ИИ?")
    await update.message.reply_text("💎 Gemini думает...")
    response = await gemini_text_response(update.effective_user.id, prompt)
    await update.message.reply_text(response)

async def cmd_copilot_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    prompt = " ".join(context.args)
    if not prompt:
        return await update.message.reply_text("UsageId: /ask_copilot Как оптимизировать код?")
    await update.message.reply_text("🦙 Copilot думает...")
    response = await copilot_response(update.effective_user.id, prompt)
    await update.message.reply_text(response)

async def clear_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    clear_history(update.effective_user.id)
    await update.message.reply_text("🗑️ История очищена.")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    user_id = update.effective_user.id
    
    # Получаем выбор пользователя
    choice = get_user_model_choice(user_id)
    model_name = "Gemini" if choice == "gemini" else "Copilot"
    await update.message.reply_text(f"🧠 Используется: {model_name}")

    if choice == "gemini":
        await update.message.reply_text("💎 Gemini думает...")
        response = await gemini_text_response(user_id, text)
    else:
        await update.message.reply_text("🦙 Copilot думает...")
        response = await copilot_response(user_id, text)
    await update.message.reply_text(response)

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        image_bytes = await file.download_as_bytearray()
        prompt = update.message.caption or "Опиши изображение"
        await update.message.reply_text("🖼️ Gemini Vision анализирует...")
        response = await gemini_vision_response(update.effective_user.id, bytes(image_bytes), prompt)
        await update.message.reply_text(response)
    except Exception as e:
        await update.message.reply_text(f"❌ Ошибка обработки фото: {str(e)}")

async def main():
    try:
        # Инициализация базы данных
        init_db()
        
        # Создание HTTP запроса с увеличенными таймаутами
        request = HTTPXRequest(
            connection_pool_size=3,
            connect_timeout=20.0,
            read_timeout=20.0,
            write_timeout=20.0,
            pool_timeout=20.0
        )
        
        # Создание приложения
        app = ApplicationBuilder() \
            .token(TELEGRAM_TOKEN) \
            .request(request) \
            .build()

        # Добавление обработчиков
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("gemini", set_gemini))
        app.add_handler(CommandHandler("copilot", set_copilot))
        app.add_handler(CommandHandler("current", current_model))
        app.add_handler(CommandHandler("ask_gemini", cmd_gemini_question))
        app.add_handler(CommandHandler("ask_copilot", cmd_copilot_question))
        app.add_handler(CommandHandler("clear", clear_cmd))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
        app.add_handler(MessageHandler(filters.PHOTO, handle_photo))

        print("🚀 Бот запущен...")
        await app.run_polling(drop_pending_updates=True)
        
    except Exception as e:
        print(f"❌ Критическая ошибка в main(): {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    try:
        nest_asyncio.apply()
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Бот остановлен пользователем")
    except Exception as e:
        print(f"\n❌ Фатальная ошибка: {e}")
        import traceback
        traceback.print_exc()