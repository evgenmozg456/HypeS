import os
import telebot
from telebot import types
from gigachat import GigaChat
import psycopg2
conn = psycopg2.connect(
    host = '127.0.0.1',
    user = 'postgres',
    password = "postgresmozg4564563",
    port=5432,
    dbname = 'postgres'
)

if conn:
    print('Connected to PostgreSQL')

cursor = conn.cursor()


giga = GigaChat(credentials="MDE5YzlmMWQtNzgwZC03YTAxLWI2NzgtYzYzZDM0ZDU3YjYxOmMzYjZmNzI1LTYzOTktNDdkMC1hNjY2LTM1ODNiZjY0MTA2MA==",
              verify_ssl_certs=False)
TOKEN = os.environ['TOKEN_HaHbot']
bot = telebot.TeleBot(TOKEN)


@bot.message_handler(commands=["start"])
def handler_start(msg):
    bot.send_message(msg.chat.id, 'введи запрос')
    bot.register_next_step_handler_by_chat_id(msg.chat.id, register_response)

def register_response(msg: types.Message):
    user_text = msg.text
    prompt = f'''Ты — помощник, который преобразует вопросы на русском языке в SQL-запросы к базе данных PostgreSQL.
База данных содержит только две таблицы:
- videos
- video_snapshots

**Важно: В базе данных НЕТ таблицы "creators". Никогда не используй в запросе таблицу "creators". Информация о создателях (креаторах) хранится исключительно в поле creator_id таблицы videos.**

Описание таблиц:

1. videos (
    id BIGINT PRIMARY KEY,
    creator_id BIGINT,  -- идентификатор создателя видео
    video_created_at TIMESTAMP, -- дата и время публикации видео
    views_count BIGINT,
    likes_count BIGINT,
    comments_count BIGINT,
    reports_count BIGINT,
    created_at TIMESTAMP,
    updated_at TIMESTAMP
)

2. video_snapshots (
    id BIGSERIAL PRIMARY KEY,
    video_id BIGINT REFERENCES videos(id),
    views_count BIGINT,
    likes_count BIGINT,
    comments_count BIGINT,
    reports_count BIGINT,
    delta_views_count BIGINT,
    delta_likes_count BIGINT,
    delta_comments_count BIGINT,
    delta_reports_count BIGINT,
    created_at TIMESTAMP, -- время замера
    updated_at TIMESTAMP
)

Правила:
- Отвечай только одним SQL-запросом, без пояснений и без Markdown-разметки (не используй ```sql).
- Запрос должен возвращать одно число (скаляр). Используй агрегатные функции COUNT, SUM и т.д.
- Даты в вопросе могут быть в формате "28 ноября 2025" — преобразуй в ISO формат '2025-11-28'. Для диапазонов используй >= и < с учётом включительности. Например, "с 1 по 5 ноября" означает с '2025-11-01' по '2025-11-06' (так как 5 ноября включительно).
- Если вопрос про прирост (например, "на сколько просмотров выросли", "сумма приростов"), используй таблицу video_snapshots и поля delta_views_count, delta_likes_count и т.д., суммируя за нужный период.
- Если вопрос про количество видео, вышедших у креатора, используй videos.creator_id.
- Если вопрос про количество видео, удовлетворяющих условию (больше N просмотров и т.п.), используй таблицу videos и её поля views_count, likes_count и т.д.
- Все идентификаторы (id креаторов) даны как числа, никаких дополнительных таблиц для преобразования не требуется.

Примеры корректных запросов:

Вопрос: "Сколько всего видео есть в системе?"
Ответ: SELECT COUNT(*) FROM videos;

Вопрос: "Сколько видео у креатора с id 123 вышло с 1 ноября 2025 по 5 ноября 2025 включительно?"
Ответ: SELECT COUNT(*) FROM videos WHERE creator_id = 123 AND video_created_at >= '2025-11-01' AND video_created_at < '2025-11-06';

Вопрос: "Сколько видео набрало больше 100 000 просмотров за всё время?"
Ответ: SELECT COUNT(*) FROM videos WHERE views_count > 100000;

Вопрос: "На сколько просмотров в сумме выросли все видео 28 ноября 2025?"
Ответ: SELECT SUM(delta_views_count) FROM video_snapshots WHERE DATE(created_at) = '2025-11-28';

Вопрос: "Сколько разных видео получали новые просмотры 27 ноября 2025?"
Ответ: SELECT COUNT(DISTINCT video_id) FROM video_snapshots WHERE DATE(created_at) = '2025-11-27' AND delta_views_count > 0;

Вопрос: "Сколько лайков суммарно получили все видео креатора 456?"
Ответ: SELECT SUM(likes_count) FROM videos WHERE creator_id = 456;

Неправильные запросы (их нельзя использовать):
- SELECT * FROM creators WHERE ... (таблицы creators нет)
- SELECT id FROM creators ... (нет такой таблицы)

Теперь вопрос пользователя:
{user_text}
'''


    response = giga.chat(prompt)
    print(response.choices[0].message.content)
    cursor.execute(str(response.choices[0].message.content))
    res = cursor.fetchall()
    res = res[0][0]
    bot.send_message(msg.chat.id, res)
    bot.register_next_step_handler_by_chat_id(msg.chat.id, register_response)

if __name__ == '__main__':
    bot.polling()