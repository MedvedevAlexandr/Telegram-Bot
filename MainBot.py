import telebot
from telebot import types  # предварительно его нужно скачать, введя в terminal команду pip install pyTelegramBotAPI

import time
import httplib2
import gspread
import apiclient.discovery
from oauth2client.service_account import ServiceAccountCredentials


with open('token.txt', 'r') as file:
    TOKEN = file.readline().strip()

with open("table.txt") as inFile:
    temp = inFile.read().split("\n")
    spreadsheet_id = temp[0]
    table_name = temp[1]

CREDENTIALS_FILE = 'creds_bot_1.json'             # путь к файлу от google проекта 
# spreadsheet_id = '1Zt03j6mPCW6EOPMutPri7rQt8klvCaARo_oe3Rbb8zs'     # id таблицы (из ссылки на таблицу)
# table_name = "Malayacasinofan"

bot = telebot.TeleBot(TOKEN)  # сюда нужно вписать ваш API key от официального бота @BotFather
queue = {}
que = set()

# 👉 🙏 👆 👇 😅 👋 🙌 ☺️ ❗ ️‼️ ✌️ 👌 ✊ 👨‍💻  🤖 😉  ☝️ ❤️ 💪 ✍️ 🎯  ⛔  ️✅ 📊📈🧮   🗳️

def get_cols():
    global table_name
    rows = []
    gc = gspread.service_account(filename=CREDENTIALS_FILE)
    sh = gc.open(table_name)
    rows.append(sh.sheet1.col_values(1)[1:])
    rows.append(sh.sheet1.col_values(2)[1:])
    print(17, rows)
    return rows

def push_data(tele_id, data):
    global CREDENTIALS_FILE
    global spreadsheet_id
    credentials = ServiceAccountCredentials.from_json_keyfile_name(
    CREDENTIALS_FILE,
    ['https://www.googleapis.com/auth/spreadsheets',
     'https://www.googleapis.com/auth/drive'])
    httpAuth = credentials.authorize(httplib2.Http())
    service = apiclient.discovery.build('sheets', 'v4', http = httpAuth)
    rows = get_cols()   
    if data in rows[1]:
        return 2
    if tele_id in rows[0]:
        return 1
    values = service.spreadsheets().values().append(
    spreadsheetId=spreadsheet_id,
    range = "A1:B1",
    valueInputOption = "USER_ENTERED",
    body = {
        "range": "A1:B1",
        "majorDimension": "ROWS",
        "values": [[tele_id, data]]
    }).execute()
    return 0


@bot.message_handler(commands=['start'])
def welcome(message):
    chat_id = message.chat.id
    keyboard = telebot.types.InlineKeyboardMarkup()
    button_continue = telebot.types.InlineKeyboardButton(text="Продолжить", callback_data='Continue')
    keyboard.add(button_continue)
    text_a ="""
🖐Привет для подачи заявки на розыгрыш отправь мне свое имя юзера в формате @username.
Username — это уникальное имя, которое человек придумывает себе в социальных сетях или играх. Ник можно установить или изменить. Вы можете удалить никнейм, чтобы другие пользователи не смогли вас найти.

ИНСТРУКЦИЯ ДЛЯ ТЕХ У КОГО ЕЩЕ НЕТ USERNAME
Чтобы установить себе username выполните следующие действия:
                     
⁃ Нажмите на три черточки в правом верхнем углу
                     
⁃ Тапните на «Настройки»
                     
⁃ Коснитесь поля «Имя пользователя»
                     
⁃ Введите уникальное имя
                     
⁃ Для сохранения, нажмите на кнопку в правом углу.
                     
✅Отлично. Жми кнопку "продолжить" для перехода к следующему шагу."""
    photo = open('Imgs/start_img.jpg', 'rb')
    bot.send_photo(chat_id, photo, reply_markup=keyboard, caption=text_a)

@bot.callback_query_handler(func=lambda call: call.data == 'Continue')
def get_username(call):
    message = call.message
    chat_id = message.chat.id
    msg = bot.send_message(chat_id, """✅Отлично. С формальностями разобрались, теперь отправь мне username.""")
    bot.register_next_step_handler(msg,get_username)

def get_username(message):
    chat_id = message.chat.id
    user_name = message.text

    keyboard = telebot.types.InlineKeyboardMarkup()
    button_change = telebot.types.InlineKeyboardButton(text="Изменить", callback_data='Change_username')
    button_username_cont = telebot.types.InlineKeyboardButton(text="Продолжить", callback_data='Username_cont')
    keyboard.add(button_change, button_username_cont)
    img = open("Imgs/confirm.gif", "rb")
    msg = bot.send_animation(chat_id, img, caption=f"✅{user_name} - принято.✅", reply_markup=keyboard)
    img.close()
    if message.from_user.first_name not in queue:
        queue[message.from_user.username] = ["Name", "Data"]
        queue[message.from_user.username][0] = user_name
    else:
        queue[message.from_user.username][0] = user_name
    print(4, queue)

@bot.callback_query_handler(func=lambda call: call.data == 'Change_username')
def change_username(call):
    message = call.message
    chat_id = message.chat.id
    msg = bot.send_message(chat_id, "Введи новый username.")
    bot.register_next_step_handler(msg,get_username)

@bot.callback_query_handler(func=lambda call: call.data == 'Username_cont')
def get_data(call):
    message = call.message
    chat_id = message.chat.id

    img = open("Imgs/end_bot.gif", "rb")
    msg = bot.send_animation(chat_id, img, caption="🎁 Отправь мне свой вариант слота с функцией покупки.")
    img.close()
    bot.register_next_step_handler(msg,get_data2)

def get_data2(message):
    chat_id = message.chat.id
    data = message.text

    alf = "qwertyuiopasdfghjklzxcvbnm"
    for let in data.lower():
        if let not in alf:
            msg = bot.send_message(chat_id, f"!{data} - не подходит требованиям. Все буквы дожны быть на латинице! Отправь новый слот, подходящий под требования.")
            bot.register_next_step_handler(msg,get_data2)
            return

    keyboard = telebot.types.InlineKeyboardMarkup()
    button_change = telebot.types.InlineKeyboardButton(text="Изменить", callback_data='Change_data')
    button_username_cont = telebot.types.InlineKeyboardButton(text="Продолжить", callback_data='data_cont')
    keyboard.add(button_change, button_username_cont)
    msg = bot.send_message(chat_id, f"✅{data} - принято.✅", reply_markup=keyboard)

    queue[message.from_user.username][1] = data
    print(3, queue)

@bot.callback_query_handler(func=lambda call: call.data == 'Change_data')
def change_username(call):
    message = call.message
    chat_id = message.chat.id
    msg = bot.send_message(chat_id, "🎁 Отправь мне новый вариант слота с функцией покупки.")
    bot.register_next_step_handler(msg,get_data2)

@bot.callback_query_handler(func=lambda call: call.data == 'data_cont')
def push_all(call):
    message = call.message
    # print(call)
    chat_id = message.chat.id

    tele_id = call.from_user.username
    # print(tele_id)
    push_id = queue[tele_id][0] 
    push_d = queue[tele_id][1]

    keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    button_restart = telebot.types.KeyboardButton("/start")
    keyboard.add(button_restart)

    print(2, tele_id, que, str(push_id), str(push_d))
    if tele_id not in que:
        que.add(tele_id)
        res = push_data(str(push_id), str(push_d))
        if res == 0: # good
            img = open("Imgs/cap.gif", "rb")
            bot.send_animation(chat_id, img, caption= """✅ Ура твоя заявка принята. Свою заявку ты можешь отследить перейдя по ссылке с таблицей заявок которая находится в посте с розыгрышем в TG - @casino_malaya.""", reply_markup=keyboard)
            img.close()
        elif res == 1: # id
            bot.send_message(chat_id, "Упс! Кажется, пользователь с таким же username уже отправлял заявку!", reply_markup=keyboard)
        elif res == 2: # data
            bot.send_message(chat_id, "Упс! Кажется, такой слот уже занят!", reply_markup=keyboard)
        que.remove(tele_id)
        del queue[tele_id]

if __name__ == '__main__':
    while True:  
        try:  
            bot.polling(none_stop=True) 
        except IndexError: 
            time.sleep(3) 
            print(1, e) 


