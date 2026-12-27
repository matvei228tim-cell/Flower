import json
import os
import socket
from pathlib import Path

import telebot
from telebot.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo

CONFIG_PATH = Path(__file__).with_name("config.json")
config = json.loads(CONFIG_PATH.read_text(encoding="utf-8")) if CONFIG_PATH.exists() else {}

BOT_TOKEN = os.environ.get("BOT_TOKEN") or config.get("bot_token", "")
WEBAPP_URL = os.environ.get("WEBAPP_URL") or config.get("webapp_url", "")
TELEGRAM_IP = os.environ.get("TELEGRAM_IP") or config.get("telegram_ip", "")

if TELEGRAM_IP:
    # локальный DNS отдаёт недоступный адрес api.telegram.org — пинуем рабочий IP только в этом процессе
    _orig_getaddrinfo = socket.getaddrinfo

    def _pinned_getaddrinfo(host, port, *args, **kwargs):
        if host == "api.telegram.org":
            host = TELEGRAM_IP
        return _orig_getaddrinfo(host, port, *args, **kwargs)

    socket.getaddrinfo = _pinned_getaddrinfo

if not BOT_TOKEN:
    raise SystemExit("Укажите bot_token в config.json (токен от @BotFather)")
if not WEBAPP_URL.startswith("https://"):
    raise SystemExit("Укажите webapp_url в config.json — HTTPS-ссылку на index.html")

bot = telebot.TeleBot(BOT_TOKEN)


def send_gift(chat_id):
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("открыть", web_app=WebAppInfo(url=WEBAPP_URL)))
    bot.send_message(chat_id, "для тебя 🌸", reply_markup=kb)
    print(f"«для тебя 🌸» отправлено в чат {chat_id}")


@bot.message_handler(commands=["start", "gift"])
def on_start(message):
    send_gift(message.chat.id)


@bot.message_handler(content_types=["text"])
def on_text(message):
    send_gift(message.chat.id)


if __name__ == "__main__":
    print("Бот запущен. Откройте его в Telegram и отправьте /start")
    bot.infinity_polling()
