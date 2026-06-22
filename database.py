# database.py
import os

import pymysql
from dotenv import load_dotenv

load_dotenv()


def get_mysql_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "safari_guide_ai"),
        port=int(os.getenv("DB_PORT", 3306)),
        charset="utf8mb4",
    )


def fetch_animal_guide_3nf(eng_name: str, lang: str = "zh"):
    """Fetch animal guide content from 3NF tables."""
    conn = get_mysql_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    sql = """
        SELECT
            m.scientific_name,
            t.display_name,
            t.description
        FROM animal_main m
        LEFT JOIN animal_translation t
            ON m.id = t.animal_id AND t.language_code = %s
        WHERE m.eng_name = %s
    """

    try:
        cursor.execute(sql, (lang, eng_name))
        row = cursor.fetchone()
        if row and row["display_name"]:
            status_text = "一般類" if lang == "zh" else "General"
            return {
                "display_name": row["display_name"],
                "status": status_text,
                "scientific_name": row["scientific_name"],
                "description": row["description"],
            }
        return None
    except Exception as e:
        print(f"❌ 查詢多國語言資料庫時發生錯誤: {e}")
        return None
    finally:
        cursor.close()
        conn.close()


def save_user_feedback(file_path: str, predicted_class: str, final_user_label: str):
    """Save visitor feedback into the staging table for the data flywheel."""
    conn = get_mysql_connection()
    cursor = conn.cursor()
    insert_query = """
        INSERT INTO feedback_photos (file_path, predicted_class, user_confirmed_class, is_approved)
        VALUES (%s, %s, %s, 0)
    """
    try:
        cursor.execute(insert_query, (file_path, predicted_class, final_user_label))
        conn.commit()
    finally:
        cursor.close()
        conn.close()


def fetch_all_species_main():
    """Fetch all species for admin dropdowns."""
    conn = get_mysql_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    try:
        cursor.execute("SELECT id, eng_name, scientific_name FROM animal_main")
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def insert_new_translation(animal_id: int, lang_code: str, display_name: str, description: str):
    """Insert or update a translation row."""
    conn = get_mysql_connection()
    cursor = conn.cursor()
    sql = """
        INSERT INTO animal_translation (animal_id, language_code, display_name, description)
        VALUES (%s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE display_name=%s, description=%s
    """
    try:
        cursor.execute(sql, (animal_id, lang_code, display_name, description, display_name, description))
        conn.commit()
        return True
    except Exception as e:
        print(f"新增語言失敗: {e}")
        return False
    finally:
        cursor.close()
        conn.close()
