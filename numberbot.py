import telebot
import requests
import time
import threading
from telebot import types

# --- CONFIGURATION ---
BOT_TOKEN = '8327890045:AAEnmpSrZMJOrHJouiBQuvLJYLmmXUJDLwo'
PANEL_TOKEN = 'WX-NeneRgIN1f5FFQ05KQkFSU0Q=' 
API_URL = "http://51.77.216.195/crapi/mait/viewstats"
OTP_GROUP_ID = -1003447011506
ADMIN_ID = 8049669100 # Apnar Telegram ID

bot = telebot.TeleBot(BOT_TOKEN)

# Temporary Database
numbers_stock = [] 
user_active_sessions = {} 
last_processed_dt = ""

# --- API Logic for OTP ---
def fetch_otp_from_api():
    global last_processed_dt
    while True:
        try:
            params = {'token': PANEL_TOKEN, 'records': 10}
            response = requests.get(API_URL, params=params)
            if response.status_code == 200:
                data = response.json()
                if data.get('status') == 'success':
                    for item in reversed(data.get('data', [])):
                        num = str(item.get('num'))
                        msg = item.get('message')
                        dt = item.get('dt')

                        if dt != last_processed_dt:
                            # 1. Group-e OTP pathano
                            bot.send_message(OTP_GROUP_ID, f"🔔 **NEW OTP**\n📱 Num: `{num}`\n💬 Code: `{msg}`\n⏰ {dt}", parse_mode='Markdown')
                            
                            # 2. Specific User-ke pathano
                            for uid, info in user_active_sessions.items():
                                if info['number'] == num:
                                    bot.send_message(uid, f"✅ **Your OTP Received:**\n\n`{msg}`", parse_mode='Markdown')
                            
                            last_processed_dt = dt
        except: pass
        time.sleep(5)

# --- Bot commands ---
@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(row_width=2, resize_keyboard=True)
    markup.add("Get Number", "Profile", "Support")
    bot.send_message(message.chat.id, "👋 Welcome to SMS MESTER!", reply_markup=markup)

@bot.message_handler(commands=['add'])
def add_num(message):
    if message.from_user.id == ADMIN_ID:
        try:
            num = message.text.split()[1]
            numbers_stock.append(num)
            bot.reply_to(message, f"📥 Number `{num}` added to stock!")
        except:
            bot.reply_to(message, "Usage: `/add 9594025xxx`")

@bot.message_handler(func=lambda m: m.text == "Get Number")
def get_num(message):
    if numbers_stock:
        num = numbers_stock.pop(0)
        user_active_sessions[message.chat.id] = {'number': num}
        bot.send_message(message.chat.id, f"✅ Number Assigned: `{num}`\nWaiting for OTP...")
    else:
        bot.send_message(message.chat.id, "❌ Stock Empty!")

# --- Start Notification ---
def send_startup_notification():
    start_msg = "🚀 **Bot Started Successfully!**\nMonitoring API for new OTPs..."
    try:
        # Admin-ke notification
        bot.send_message(ADMIN_ID, start_msg, parse_mode='Markdown')
        # OTP Group-e notification
        bot.send_message(OTP_GROUP_ID, start_msg, parse_mode='Markdown')
    except Exception as e:
        print(f"Startup notify error: {e}")

# Threading start
threading.Thread(target=fetch_otp_from_api, daemon=True).start()

if __name__ == "__main__":
    send_startup_notification()
    bot.infinity_polling()