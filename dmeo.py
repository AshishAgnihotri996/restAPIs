import psycopg2
conn = psycopg2.connect(
    database = "flask_mv",
    user="postgres",
    password="admin",
    host="localhost",
    port=5432

)

cursor = conn.cursor()
cursor.execute("SELECT * FROM public.employee")


data = cursor.fetchall()

for d in data:
    print(d)

conn.close()