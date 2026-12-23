import json
import os
import telebot
from telebot import types

TOKEN = os.getenv("BOT_TOKEN", "9098951141:AAEN1AqjKgdz_A_VsUW3zCxKuYLX11CnMbE")
ADMIN_ID = 5827881677
DATA_FILE = "data.json"

bot = telebot.TeleBot(TOKEN)


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"rate": None, "users": [], "alerts": {}}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def main_keyboard(alert_on: bool):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn_rate = types.KeyboardButton("السعر الحالي الآن")
    btn_toggle = types.KeyboardButton("إيقاف التنبيهات" if alert_on else "تفعيل التنبيهات")
    kb.row(btn_rate, btn_toggle)
    return kb


@bot.message_handler(commands=["start"])
def handle_start(message):
    uid = str(message.from_user.id)
    data = load_data()
    if uid not in data["users"]:
        data["users"].append(uid)
    if uid not in data["alerts"]:
        data["alerts"][uid] = True
    save_data(data)

    rate_text = f"{data['rate']}" if data["rate"] is not None
