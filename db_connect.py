import psycopg2


def get_connection():
    conn = psycopg2.connect(
        host='127.0.0.1',
        user='postgres',
        password="postgresmozg4564563",
        port=5432,
        dbname='postgres'
    )
    return conn