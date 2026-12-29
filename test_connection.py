import psycopg2
from getpass import getpass

conn = psycopg2.connect(
    host="127.0.0.1",
    port=5432,
    database="postgres",
    user="teukuakhdansyah",
    password='admin'
)

cur = conn.cursor()

cur.execute("SELECT version();")

print(cur.fetchone())

cur.close()
conn.close()