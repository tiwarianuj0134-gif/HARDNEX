import psycopg2

conn = psycopg2.connect(
    host="localhost", port=5432,
    user="postgres", password="Anuj@1234",
    database="postgres"
)
conn.autocommit = True
cur = conn.cursor()

cur.execute("SELECT 1 FROM pg_database WHERE datname='iot_project'")
if cur.fetchone():
    print("Database 'iot_project' already exists.")
else:
    cur.execute("CREATE DATABASE iot_project")
    print("Database 'iot_project' created successfully.")

conn.close()
