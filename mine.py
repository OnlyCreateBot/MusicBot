import os
import logging
from flask import Flask
from threading import Thread
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackQueryHandler, MessageHandler, Filters, CallbackContext
from pytube import YouTube
import urllib.parse

# Конфигурация
TOKEN = os.environ['TOKEN']  # Получим из Secrets
app = Flask(__name__)

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Меню
GENRES = ["Рок", "Поп", "Джаз", "Классика", "Хип-хоп", "Ретро", "Народная"]
COUNTRIES = ["Русская", "Американская", "Казахская", "Международная", "Старинная"]

# Поиск музыки в YouTube
def search_youtube(query):
    try:
        search_query = urllib.parse.quote(query)
        search_url = f"https://www.youtube.com/results?search_query={search_query}"
        
        # Ищем первое подходящее видео
        yt = YouTube(f"https://www.youtube.com/results?search_query={query}")
        stream = yt.streams.filter(only_audio=True).first()
        
        return stream.url, search_url
        
    except Exception as e:
        logger.error(f"Ошибка поиска: {e}")
        search_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(query)}"
        return None, search_url

# Команда /start
def start(update: Update, context: CallbackContext) -> None:
    keyboard = [
        [InlineKeyboardButton("🎵 Выбрать жанр", callback_data='genre_menu')],
        [InlineKeyboardButton("🌍 Выбрать страну", callback_data='country_menu')],
        [InlineKeyboardButton("🦁 О создателе", callback_data='about')]
    ]
    update.message.reply_text(
        "🎧 Привет! Я музыкальный бот-лев!\n"
        "Выбери категорию или просто напиши название трека:\n\n"
        "Создатель: Лев-программист 🦁",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# Обработка кнопок
def button_handler(update: Update, context: CallbackContext) -> None:
    query = update.callback_query
    query.answer()
    
    if query.data == 'genre_menu':
        buttons = [[InlineKeyboardButton(g, callback_data=f"type_{g}")] for g in GENRES]
        query.edit_message_text("🎸 Выбери жанр:", reply_markup=InlineKeyboardMarkup(buttons))
    
    elif query.data == 'country_menu':
        buttons = [[InlineKeyboardButton(c, callback_data=f"type_{c}")] for c in COUNTRIES]
        query.edit_message_text("🌎 Выбери страну:", reply_markup=InlineKeyboardMarkup(buttons))
    
    elif query.data == 'about':
        query.edit_message_text(
            "🦁 Я - музыкальный бот!\n"
            "Создан львом-программистом\n\n"
            "Особенности:\n"
            "• Ищу музыку в YouTube\n"
            "• Работаю 24/7 бесплатно\n"
            "• Всегда готов помочь!\n\n"
            "С любовью, ваш Лев 🦁"
        )
    
    elif query.data.startswith('type_'):
        music_type = query.data[5:]
        context.user_data['music_type'] = music_type
        query.edit_message_text(
            f"🦁 Отлично! Ты выбрал: {music_type}\n"
            "Теперь напиши название трека или исполнителя:"
        )

# Обработка текста
def handle_text(update: Update, context: CallbackContext) -> None:
    text = update.message.text
    music_type = context.user_data.get('music_type', '')
    full_query = f"{music_type} {text}" if music_type else text
    
    try:
        audio_url, search_url = search_youtube(full_query)
        
        if audio_url:
            update.message.reply_audio(
                audio=audio_url,
                title=text,
                performer=music_type or "Музыкальный бот",
                caption=f"🎧 {text}\nПо запросу: {full_query}\n\nСоздатель: Лев 🦁"
            )
        else:
            update.message.reply_text(
                f"🦁 Я не смог найти аудио для '{text}'\n\n"
                f"🔍 Но ты можешь послушать здесь:\n{search_url}\n\n"
                "Если ссылка не открывается, скопируй запрос:\n"
                f"`{full_query}`\n\n"
                "С любовью, ваш Лев 🦁",
                parse_mode="Markdown"
            )
    except Exception as e:
        logger.error(f"Ошибка: {e}")
        update.message.reply_text(
            "🦁 Ошибка! Попробуй другой запрос\n"
            "Или напиши создателю: @username\n\n"
            "Лев расстроен 😢"
        )

# Веб-сервер для 24/7 работы
@app.route('/')
def home():
    return "🦁 Music Bot работает! Создатель: Лев-программист"

def run_bot():
    updater = Updater(TOKEN)
    dp = updater.dispatcher
    
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CallbackQueryHandler(button_handler))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_text))
    
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    # Запускаем бот в отдельном потоке
    Thread(target=run_bot).start()
    
    # Запускаем Flask-сервер
    app.run(host='0.0.0.0', port=8080)
