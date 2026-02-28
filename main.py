import os
import telebot
from telebot import types
from gigachat import GigaChat
import psycopg2

from db_connect import get_connection
from prompt_file import get_prompt

conn = get_connection()
GIGA_CREDENTIALS = os.environ.get('GIGACHAT_API.txt')
TOKEN = os.environ['TOKEN_HaHbot']
bot = telebot.TeleBot(TOKEN)

cursor = conn.cursor()
with open("GIGACHAT_API.txt", "r") as f:
    GIGA_TOKEN = f.read()
giga = GigaChat(credentials=
                f"{GIGA_TOKEN}",
                verify_ssl_certs=False)


@bot.message_handler()
def register_response(msg: types.Message):
    user_text = msg.text
    prompt = get_prompt() + f' Теперь вопрос пользователя: {user_text}'
    response = giga.chat(prompt)
    cursor.execute(str(response.choices[0].message.content))
    res = cursor.fetchall()
    res = res[0][0]
    bot.send_message(msg.chat.id, res)
    bot.register_next_step_handler_by_chat_id(msg.chat.id, register_response)


if __name__ == '__main__':
    bot.polling()
