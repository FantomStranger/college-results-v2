import os
import psycopg
from fastapi import FastAPI
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI()

def get_connection():
    return psycopg.connect(DATABASE_URL)

@app.get("/students")
def get_students():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT roll_no, name, cgpa, sgpa, branch FROM students")
    rows = cur.fetchall()
    cur.close()
    conn.close()

    students = []
    for row in rows:
        students.append({
            "roll_no": row[0],
            "name": row[1],
            "cgpa": row[2],
            "sgpa": row[3],
            "branch": row[4],
        })
    return students
