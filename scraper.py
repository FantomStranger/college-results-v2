from playwright.sync_api import sync_playwright
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")
RESULTS_URL = "https://sis.vce.ac.in/be-results-15-07-2026/"
def get_connection():
    return psycopg.connect(DATABASE_URL)

def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS students (
            roll_no TEXT PRIMARY KEY,
            name TEXT,
            cgpa REAL,
            sgpa REAL,
            branch TEXT
        )
    """)
    conn.commit()
    cur.close()
    conn.close()
def get_result(roll_no):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(RESULTS_URL)
        page.fill("#txtHTNO", roll_no)
        page.click("#btnResults")
        page.wait_for_load_state("networkidle")

        try:
            name = page.locator("#lblStudName").inner_text(timeout=3000)
            cgpa = page.locator("#lblCGPA").inner_text(timeout=3000).split(":")[-1].strip()
            sgpa = page.locator("#lblSGPa").inner_text(timeout=3000).split(":")[-1].strip()
        except Exception:
            name = cgpa = sgpa = None

        browser.close()
        return {"roll": roll_no, "name": name, "cgpa": cgpa, "sgpa": sgpa}

BRANCHES = {
    "733": {"name": "CSE",   "max_roll": 200},
    "748": {"name": "CSM",   "max_roll": 65},
    "735": {"name": "ECE",   "max_roll": 200},
    "737": {"name": "IT",    "max_roll": 200},
    "734": {"name": "EEE",   "max_roll": 65},
    "732": {"name": "CIVIL", "max_roll": 65},
    "736": {"name": "MECH",  "max_roll": 65},
}

def scrape_branch(conn, cur, branch_code, branch_name, max_roll):
    misses = 0
    for roll in range(1, max_roll + 1):
        roll_no = f"1602-25-{branch_code}-{roll:03d}"
        data = get_result(roll_no)

        if data["name"] is None:
            misses += 1
            print(roll_no, "-> invalid, miss streak:", misses)
            if misses > 5:
                print(f"{branch_name} ended after {misses} consecutive misses")
                break
            continue

        misses = 0
        cur.execute("""
            INSERT INTO students (roll_no, name, cgpa, sgpa, branch)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (roll_no) DO NOTHING
        """, (roll_no, data["name"], data["cgpa"], data["sgpa"], branch_name))
        conn.commit()
        print(roll_no, data["name"], data["cgpa"], data["sgpa"], "saved")


if __name__ == "__main__":
    init_db()
    conn = get_connection()
    cur = conn.cursor()

    for code, info in BRANCHES.items():
        print(f"--- Starting {info['name']} ---")
        scrape_branch(conn, cur, code, info["name"], info["max_roll"])

    cur.close()
    conn.close()
