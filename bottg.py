import logging
from telegram import Update, BotCommand
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import requests
import random
import urllib.parse
import os
from datetime import datetime

# nockerox@gmail.com
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

from config import TOKEN, KINOPOISK_API_KEY

BOT_COMMANDS = [
    BotCommand("start", "Запустить бота"),
    BotCommand("findfilm", "Найти фильм по названию"),
    BotCommand("getrating", "Рейтинг фильма"),
    BotCommand("randomfilm", "Случайный фильм"),
    BotCommand("filmsbygenre", "Фильмы по жанру")
]

genre_mapping = {
    "триллер": 1, "драма": 2, "криминал": 3, "мелодрама": 4, "детектив": 5,
    "фантастика": 6, "приключения": 7, "боевик": 8, "фэнтези": 9,
    "комедия": 10, "военный": 11, "история": 12, "ужасы": 13, "мультфильм": 14
}

def log_to_file(user_id, text, is_bot=False):
    if not os.path.exists("logs"):
        os.makedirs("logs")
    with open(f"logs/{user_id}.log", "a", encoding="utf-8") as f:
        if is_bot:
            f.write(f"{datetime.now()} - Бот: {text}\n")
        else:
            f.write(f"{datetime.now()} - Пользователь: {text}\n")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    log_to_file(user.id, update.message.text)
    reply = f"Привет, {user.first_name}!\n/findfilm - поиск фильма\n/getrating - рейтинг\n/randomfilm - случайный фильм\n/filmsbygenre - подбор по жанру"
    log_to_file(user.id, reply, is_bot=True)
    await update.message.reply_text(reply)


async def find_film(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    log_to_file(user_id, update.message.text)

    if not context.args:
        reply = "Пример: /findfilm Матрица"
        log_to_file(user_id, reply, is_bot=True)
        await update.message.reply_text(reply)
        return

    name = ' '.join(context.args)
    log_to_file(user_id, f"Ищу {name}...", is_bot=True)
    await update.message.reply_text(f"Ищу {name}...")

    try:
        url = f"https://kinopoiskapiunofficial.tech/api/v2.1/films/search-by-keyword?keyword={urllib.parse.quote_plus(name)}"
        headers = {"X-API-KEY": KINOPOISK_API_KEY, "Content-Type": "application/json"}
        r = requests.get(url, headers=headers, timeout=30)

        if r.status_code != 200:
            reply = "Ошибка API"
            log_to_file(user_id, reply, is_bot=True)
            await update.message.reply_text(reply)
            return

        data = r.json()
        if not data.get('films'):
            reply = "Не нашёл("
            log_to_file(user_id, reply, is_bot=True)
            await update.message.reply_text(reply)
            return

        film = data['films'][0]
        msg = f"{film.get('nameRu', 'Нет названия')}\n{film.get('year', 'Нет данных')}\nРейтинг: {film.get('rating', 'Нет данных')}"
        log_to_file(user_id, msg, is_bot=True)
        await update.message.reply_text(msg)

    except Exception as e:
        reply = f"Ошибка: {str(e)[:100]}"
        log_to_file(user_id, reply, is_bot=True)
        await update.message.reply_text(reply)


async def random_film(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    log_to_file(user_id, update.message.text)

    log_to_file(user_id, "Дай подумаю...", is_bot=True)
    await update.message.reply_text("Дай подумаю...")

    try:
        headers = {"X-API-KEY": KINOPOISK_API_KEY, "Content-Type": "application/json"}
        url = "https://kinopoiskapiunofficial.tech/api/v2.2/films/top?type=TOP_250_BEST_FILMS&page=1"
        r = requests.get(url, headers=headers, timeout=30)
        data = r.json()

        films = data.get('films', [])
        if not films:
            reply = "Не могу получить список"
            log_to_file(user_id, reply, is_bot=True)
            await update.message.reply_text(reply)
            return

        film = random.choice(films)
        msg = f"{film.get('nameRu', 'Нет названия')}\n{film.get('year', 'Нет данных')}"
        log_to_file(user_id, msg, is_bot=True)
        await update.message.reply_text(msg)

    except Exception as e:
        reply = f"Ошибка: {str(e)[:100]}"
        log_to_file(user_id, reply, is_bot=True)
        await update.message.reply_text(reply)


async def get_rating(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    log_to_file(user_id, update.message.text)

    if not context.args:
        reply = "Пример: /getrating Матрица"
        log_to_file(user_id, reply, is_bot=True)
        await update.message.reply_text(reply)
        return

    name = ' '.join(context.args)

    try:
        headers = {"X-API-KEY": KINOPOISK_API_KEY, "Content-Type": "application/json"}
        search_url = f"https://kinopoiskapiunofficial.tech/api/v2.1/films/search-by-keyword?keyword={urllib.parse.quote_plus(name)}"
        r = requests.get(search_url, headers=headers, timeout=30)
        data = r.json()

        if not data.get('films'):
            reply = "Не нашёл"
            log_to_file(user_id, reply, is_bot=True)
            await update.message.reply_text(reply)
            return

        film = data['films'][0]
        film_id = film['filmId']
        film_url = f"https://kinopoiskapiunofficial.tech/api/v2.2/films/{film_id}"
        r2 = requests.get(film_url, headers=headers, timeout=30)
        film_data = r2.json()

        rating = film_data.get('ratingKinopoisk', 'Нет данных')
        reply = f"Рейтинг: {rating}/10"
        log_to_file(user_id, reply, is_bot=True)
        await update.message.reply_text(reply)

    except Exception as e:
        reply = f"Ошибка: {str(e)[:100]}"
        log_to_file(user_id, reply, is_bot=True)
        await update.message.reply_text(reply)


async def films_by_genre(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    log_to_file(user_id, update.message.text)

    if not context.args:
        reply = "Пример: /filmsbygenre комедия"
        log_to_file(user_id, reply, is_bot=True)
        await update.message.reply_text(reply)
        return

    genre = ' '.join(context.args).lower()

    genre_id = None
    for k, v in genre_mapping.items():
        if genre in k or k in genre:
            genre_id = v
            break

    if not genre_id:
        reply = f"Жанр не найден. Доступны: {', '.join(genre_mapping.keys())}"
        log_to_file(user_id, reply, is_bot=True)
        await update.message.reply_text(reply)
        return

    try:
        headers = {"X-API-KEY": KINOPOISK_API_KEY, "Content-Type": "application/json"}
        url = f"https://kinopoiskapiunofficial.tech/api/v2.2/films?genres={genre_id}&order=RATING&type=FILM&page=1"
        r = requests.get(url, headers=headers, timeout=30)
        data = r.json()

        films = data.get('items', [])[:5]
        if not films:
            reply = "Ничего не нашёл"
            log_to_file(user_id, reply, is_bot=True)
            await update.message.reply_text(reply)
            return

        msg = f"Топ-5 в жанре {genre}:\n\n"
        for i, f in enumerate(films, 1):
            name = f.get('nameRu', 'Без названия')
            year = f.get('year', '')
            rating = f.get('ratingKinopoisk', 'Нет данных')
            msg += f"{i}. {name} ({year}) - {rating}\n"

        log_to_file(user_id, msg, is_bot=True)
        await update.message.reply_text(msg)

    except Exception as e:
        reply = f"Ошибка: {str(e)[:100]}"
        log_to_file(user_id, reply, is_bot=True)
        await update.message.reply_text(reply)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    log_to_file(user_id, update.message.text)

    if update.message.text.startswith('/'):
        return
    reply = "Я работаю только по командам. /start"
    log_to_file(user_id, reply, is_bot=True)
    await update.message.reply_text(reply)


async def setup_commands(app):
    await app.bot.set_my_commands(BOT_COMMANDS)


def main():
    app = Application.builder().token(TOKEN).build()
    app.post_init = setup_commands

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("findfilm", find_film))
    app.add_handler(CommandHandler("getrating", get_rating))
    app.add_handler(CommandHandler("randomfilm", random_film))
    app.add_handler(CommandHandler("filmsbygenre", films_by_genre))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Бот запущен")
    app.run_polling()


if __name__ == '__main__':
    main()