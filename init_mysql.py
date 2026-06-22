# init_mysql.py
import os

import pymysql
from dotenv import load_dotenv

load_dotenv()


def get_connection_without_db():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        port=int(os.getenv("DB_PORT", 3306)),
        charset="utf8mb4",
        autocommit=True,
    )


def prepare_database():
    db_name = os.getenv("DB_NAME", "safari_guide_ai")
    conn = get_connection_without_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
            )
            cursor.execute(f"USE `{db_name}`;")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS animal_main (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    eng_name VARCHAR(100) NOT NULL UNIQUE,
                    scientific_name VARCHAR(255),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS animal_translation (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    animal_id INT NOT NULL,
                    language_code VARCHAR(10) NOT NULL,
                    display_name VARCHAR(255) NOT NULL,
                    description TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    UNIQUE KEY uq_animal_language (animal_id, language_code),
                    CONSTRAINT fk_translation_animal
                        FOREIGN KEY (animal_id) REFERENCES animal_main(id)
                        ON DELETE CASCADE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS feedback_photos (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    file_path VARCHAR(500) NOT NULL,
                    predicted_class VARCHAR(100),
                    user_confirmed_class VARCHAR(100),
                    is_approved TINYINT DEFAULT 0 COMMENT '0=pending, 1=approved, -1=rejected/missing',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """)
    finally:
        conn.close()


def get_mysql_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "safari_guide_ai"),
        port=int(os.getenv("DB_PORT", 3306)),
        charset="utf8mb4",
    )


def init_mysql_database():
    print("📡 正在初始化 MySQL 資料庫與資料表...")
    prepare_database()
    conn = get_mysql_connection()

    species_raw_data = [
        ("butterfly", "Lepidoptera", "蝴蝶", "節肢動物門昆蟲綱。翅膀上佈滿色彩斑斕的鱗片，主要以花蜜為食，是植物傳粉的重要媒介。", "Butterfly", "Insects of the order Lepidoptera. Their wings are covered with colorful scales, and they mainly feed on nectar."),
        ("cat", "Felis catus", "家貓", "食肉目貓科動物。平均睡眠時間長達 12–16 小時，感官靈敏，常作為人類的家庭伴侶。", "Cat", "Carnivorous mammals of the family Felidae. They sleep 12–16 hours a day and have keen senses as human companions."),
        ("cow", "Bos taurus", "乳牛 / 家牛", "偶蹄目牛科動物。草食性，擁有四個胃室的反芻系統，是園區內溫馴的大型草食動物。", "Cow", "Herbivorous mammals of the family Bovidae. They are gentle, large ruminants with a four-chambered stomach system."),
        ("dog", "Canis lupus familiaris", "犬隻", "食肉目犬科動物。聽覺與嗅覺發達，是人類最早馴化的夥伴之一。", "Dog", "Carnivorous mammals of the family Canidae. They have highly developed hearing and smell, and are among humans' earliest domesticated partners."),
        ("elephant", "Elephantidae", "大象", "長鼻目象科。現存陸地上最大的哺乳動物，擁有長鼻與發達的象牙，智商極高。", "Elephant", "Mammals of the family Elephantidae. They are the largest land animals, featuring long trunks, tusks, and high intelligence."),
        ("hen", "Gallus gallus domesticus", "母雞", "鳥綱雞形目。屬於雜食性家禽，翅膀退化不擅飛行，主要在地面活動與覓食。", "Hen", "Birds of the order Galliformes. They are omnivorous poultry with reduced wings, mainly living and foraging on the ground."),
        ("horse", "Equus caballus", "馬", "奇蹄目馬科。草食性動物，四肢強健，歷史上常作為運輸、耕作與競賽夥伴。", "Horse", "Odd-toed ungulates of the family Equidae. They are strong herbivores historically used for transportation and racing."),
        ("monkey", "Simiiformes", "猴子", "靈長目動物。大部分具備尾巴，擅長在樹林間攀爬，具備高度的社交與認知能力。", "Monkey", "Primates excluding apes. Most have tails, excel at climbing trees, and possess developed social and cognitive abilities."),
        ("panda", "Ailuropoda melanoleuca", "大熊貓", "食肉目熊科。雖然歸類為食肉目，但主要食物來源為竹子，為珍貴的保育類動物。", "Giant Panda", "Mammals of the family Ursidae. Though classified as carnivores, most of their diet consists of bamboo. They are precious protected animals."),
        ("sheep", "Ovis aries", "綿羊", "偶蹄目牛科。草食性反芻動物，身上覆蓋厚密羊毛，個性溫馴，喜歡群居。", "Sheep", "Herbivorous ruminants of the family Bovidae. Covered with thick wool, they are gentle and highly gregarious animals."),
        ("spider", "Araneae", "蜘蛛", "節肢動物門蜘蛛綱。並非昆蟲，擁有八條腿，大部分種類能吐絲結網，以捕食小型昆蟲為生。", "Spider", "Arachnids of the order Araneae. They are not insects, have eight legs, and most species spin webs to catch insects."),
        ("squirrel", "Sciuridae", "松鼠", "嚙齒目松鼠科。主要以堅果、種子為食，擁有毛茸茸的大尾巴，擅長在樹幹間跳躍。", "Squirrel", "Rodents of the family Sciuridae. They mainly feed on nuts and seeds, featuring bushy tails and excellent tree-climbing skills."),
    ]

    try:
        with conn.cursor() as cursor:
            print("🏗️ 正在清理並重新寫入主從分離資料...")
            cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
            cursor.execute("TRUNCATE TABLE animal_translation;")
            cursor.execute("TRUNCATE TABLE animal_main;")
            cursor.execute("TRUNCATE TABLE feedback_photos;")
            cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

            for eng_name, sci_name, name_zh, desc_zh, name_en, desc_en in species_raw_data:
                cursor.execute(
                    "INSERT INTO animal_main (eng_name, scientific_name) VALUES (%s, %s)",
                    (eng_name, sci_name),
                )
                animal_id = cursor.lastrowid
                cursor.execute(
                    "INSERT INTO animal_translation (animal_id, language_code, display_name, description) VALUES (%s, %s, %s, %s)",
                    (animal_id, "zh", name_zh, desc_zh),
                )
                cursor.execute(
                    "INSERT INTO animal_translation (animal_id, language_code, display_name, description) VALUES (%s, %s, %s, %s)",
                    (animal_id, "en", name_en, desc_en),
                )

            conn.commit()
            print("✅ 成功！12 種物種主資料與中英雙語翻譯已寫入 MySQL。")
    except Exception as e:
        conn.rollback()
        print(f"❌ 初始化發生錯誤，已回滾：{e}")
    finally:
        conn.close()


if __name__ == "__main__":
    init_mysql_database()
