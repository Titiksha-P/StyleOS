"""Regenerate the StyleOS demo database.
Run: python seed.py
This creates instance/styleos.db with Indian demo users, wardrobe items, saved looks, feedback, and analytics-ready data.
"""
import json, os, random, sqlite3
from datetime import datetime, timedelta
from pathlib import Path
import hashlib, secrets

def generate_password_hash(password: str) -> str:
    salt = secrets.token_hex(8)
    iterations = 1000000
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations).hex()
    return f"pbkdf2:sha256:{iterations}${salt}${digest}"

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "instance" / "styleos.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"
random.seed(42)

USERS = [
    ("StyleOS Admin", "admin@styleos.com", "admin123", "Women", 165, 38, 86, 70, 94, "Regular"),
    ("Aarav Sharma", "aarav@styleos.com", "demo123", "Men", 176, 44, 98, 84, 96, "Regular"),
    ("Ananya Iyer", "ananya@styleos.com", "demo123", "Women", 160, 37, 84, 68, 92, "Comfort"),
    ("Rohan Mehta", "rohan@styleos.com", "demo123", "Men", 172, 43, 96, 82, 94, "Relaxed"),
    ("Ishita Sen", "ishita@styleos.com", "demo123", "Women", 158, 36, 82, 66, 90, "Regular"),
    ("Kabir Malhotra", "kabir@styleos.com", "demo123", "Men", 178, 45, 100, 86, 98, "Regular"),
    ("Meera Nair", "meera@styleos.com", "demo123", "Women", 163, 38, 88, 72, 96, "Relaxed"),
    ("Vihaan Kapoor", "vihaan@styleos.com", "demo123", "Kids", 135, 31, 68, 60, 72, "Comfort"),
    ("Sara Khan", "sara@styleos.com", "demo123", "Kids", 128, 30, 64, 58, 70, "Comfort"),
    ("Demo User", "demo@styleos.com", "demo123", "Women", 162, 37, 86, 70, 92, "Regular"),
]

ITEM_BANK = {
    "Women": [
        ("White Cotton Shirt","Topwear","white","cotton","plain","Presentation","M","Regular",94,78,96),
        ("Navy Formal Trousers","Bottomwear","navy","polyester","plain","Office","M","Regular",None,76,98),
        ("Black Kurti","Ethnic","black","rayon","solid","College","M","Regular",92,78,100),
        ("Maroon Anarkali","Ethnic","maroon","georgette","embroidered","Festival","M","Relaxed",96,82,106),
        ("Blue Denim Jacket","Outerwear","blue","denim","solid","Casual Outing","M","Relaxed",100,86,104),
        ("Cream Palazzo","Bottomwear","cream","cotton","plain","Festival","M","Relaxed",None,82,110),
        ("Pink Casual Top","Topwear","pink","cotton","floral","Casual Outing","M","Regular",92,76,96),
        ("Black Heels","Footwear","black","synthetic","plain","Party","7","Regular",None,None,None),
        ("White Sneakers","Footwear","white","canvas","plain","College","7","Regular",None,None,None),
        ("Silver Earrings","Jewellery","silver","metal","minimal","Presentation","Free","Regular",None,None,None),
        ("Gold Jhumkas","Jewellery","gold","metal","traditional","Wedding","Free","Regular",None,None,None),
        ("Structured Black Bag","Bag","black","leather","plain","Office","Medium","Regular",None,None,None),
        ("Rose Lip Tint","Makeup","rose","cream","solid","Party","Free","Regular",None,None,None),
        ("Pearl Hair Clip","Hair Accessory","white","pearl","minimal","Family Function","Free","Regular",None,None,None),
    ],
    "Men": [
        ("White Oxford Shirt","Topwear","white","cotton","plain","Office","M","Regular",104,96,104),
        ("Navy Chinos","Bottomwear","navy","cotton","plain","Office","32","Regular",None,86,102),
        ("Black Formal Shirt","Topwear","black","cotton","plain","Presentation","M","Regular",102,94,102),
        ("Beige Linen Shirt","Topwear","beige","linen","plain","Travel","M","Relaxed",106,98,106),
        ("Dark Jeans","Bottomwear","blue","denim","solid","Casual Outing","32","Regular",None,86,102),
        ("Grey Blazer","Outerwear","grey","blend","solid","Presentation","M","Regular",108,100,108),
        ("Brown Loafers","Footwear","brown","leather","plain","Office","9","Regular",None,None,None),
        ("White Sneakers","Footwear","white","canvas","plain","College","9","Regular",None,None,None),
        ("Black Belt","Belt","black","leather","plain","Office","Free","Regular",None,None,None),
        ("Silver Watch","Watch","silver","metal","minimal","Presentation","Free","Regular",None,None,None),
        ("Nehru Jacket","Ethnic","royal blue","silk blend","textured","Festival","M","Regular",106,98,106),
        ("Cream Kurta","Ethnic","cream","cotton","plain","Festival","M","Relaxed",108,100,110),
    ],
    "Kids": [
        ("Yellow T-shirt","Topwear","yellow","cotton","graphic","Casual Outing","10Y","Regular",72,66,76),
        ("Blue Shorts","Bottomwear","blue","cotton","plain","Sports","10Y","Comfort",None,64,78),
        ("Red Party Frock","One-piece","red","cotton blend","floral","Party","9Y","Regular",70,62,82),
        ("Green Kurta Set","Ethnic","green","cotton","printed","Festival","10Y","Relaxed",74,68,82),
        ("Navy School Shirt","Topwear","navy","cotton","plain","School","10Y","Regular",72,66,76),
        ("Grey School Trousers","Bottomwear","grey","cotton","plain","School","10Y","Regular",None,64,78),
        ("Rain Jacket","Outerwear","blue","quick-dry","solid","Travel","10Y","Relaxed",78,72,84),
        ("Sports Shoes","Footwear","black","mesh","plain","Sports","3","Regular",None,None,None),
        ("White Sneakers","Footwear","white","canvas","plain","Casual Outing","3","Regular",None,None,None),
        ("Cartoon Cap","Other Accessory","red","cotton","graphic","Travel","Free","Regular",None,None,None),
    ],
}

OCCASIONS = ["College","Office","Presentation","Casual Outing","Party","Wedding","Festival","Travel","Sports","School","Family Function"]
WEATHER = ["hot","rainy","cold","normal"]
MODES = ["Safe Match","Balanced Variation","Style Experiment"]


def connect():
    DB_PATH.parent.mkdir(exist_ok=True)
    return sqlite3.connect(DB_PATH)


def reset_database():
    con = connect()
    con.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
    con.commit()
    return con


def add_users(con):
    for name, email, password, user_type, height, shoulder, chest, waist, hips, fit in USERS:
        con.execute(
            """INSERT INTO users(name,email,password_hash,user_type,height,shoulder,chest,waist,hips,preferred_fit,created_at)
               VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
            (name, email, generate_password_hash(password), user_type, height, shoulder, chest, waist, hips, fit,
             (datetime.now() - timedelta(days=random.randint(5, 60))).isoformat(timespec="seconds")),
        )
    con.commit()


def add_wardrobe(con):
    users = con.execute("SELECT id,user_type FROM users").fetchall()
    count = 0
    for user_id, user_type in users:
        bank = ITEM_BANK[user_type]
        for idx in range(10):
            base = bank[idx % len(bank)]
            name, category, color, fabric, pattern, occasion, size, fit, chest, waist, hips = base
            if idx >= len(bank):
                name = f"{random.choice(['Soft','Classic','Daily','Smart'])} {name}"
            con.execute(
                """INSERT INTO wardrobe_items(user_id,name,user_type,category,color,fabric,pattern,occasion,size_label,fit_type,
                   garment_chest,garment_waist,garment_hips,warmth,comfort_score,times_worn,last_worn,notes)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (user_id, name, user_type, category, color, fabric, pattern, occasion, size, fit,
                 chest, waist, hips, random.randint(1, 4), random.randint(7, 10), random.randint(0, 12),
                 (datetime.now() - timedelta(days=random.randint(1, 45))).date().isoformat(),
                 "Seeded demo item for testing recommendations."),
            )
            count += 1
    con.commit()
    return count


def choose_items_for_user(con, user_id):
    rows = con.execute("SELECT * FROM wardrobe_items WHERE user_id=?", (user_id,)).fetchall()
    categories = {}
    for row in rows:
        categories.setdefault(row[4], []).append(row)  # category index
    chosen = []
    for cat in ["Topwear", "Ethnic", "One-piece", "Bottomwear", "Footwear", "Jewellery", "Bag", "Watch", "Belt", "Makeup", "Hair Accessory", "Other Accessory"]:
        if cat in categories and len(chosen) < 5:
            chosen.append(random.choice(categories[cat]))
    return chosen or rows[:3]


def add_looks_and_feedback(con):
    users = con.execute("SELECT id,name,user_type FROM users").fetchall()
    look_count = feedback_count = 0
    for user_id, name, user_type in users:
        for i in range(5 if user_id <= 9 else 4):
            chosen = choose_items_for_user(con, user_id)
            item_dicts = [
                {"id": r[0], "name": r[3], "category": r[4], "color": r[5], "fabric": r[6], "occasion": r[8]}
                for r in chosen
            ]
            occasion = random.choice(OCCASIONS)
            weather = random.choice(WEATHER)
            mode = random.choice(MODES)
            title = f"{mode} for {occasion}"
            explanation = f"This look was generated for {occasion}. It uses available wardrobe items, weather suitability, color matching, and comfort history."
            created = datetime.now() - timedelta(days=random.randint(1, 50))
            cur = con.execute(
                """INSERT INTO saved_looks(user_id,title,occasion,weather,mode,items_json,explanation,comfort,confidence,fit_rating,created_at)
                   VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (user_id, title, occasion, weather, mode, json.dumps(item_dicts), explanation,
                 random.randint(7, 10), random.randint(7, 10), random.randint(7, 10), created.isoformat(timespec="seconds")),
            )
            look_id = cur.lastrowid
            look_count += 1
            if random.random() < 0.9:
                con.execute(
                    """INSERT INTO feedback(user_id,look_id,comfort,confidence,satisfaction,fit_accuracy,notes,created_at)
                       VALUES(?,?,?,?,?,?,?,?)""",
                    (user_id, look_id, random.randint(7, 10), random.randint(6, 10), random.randint(7, 10),
                     random.choice(["High", "Moderate", "Needs checking"]),
                     random.choice(["Comfortable for the occasion.", "Good color combination.", "Would wear again.", "Fit can be improved slightly."]),
                     (created + timedelta(hours=5)).isoformat(timespec="seconds")),
                )
                feedback_count += 1
    con.commit()
    return look_count, feedback_count


def main():
    con = reset_database()
    add_users(con)
    item_count = add_wardrobe(con)
    look_count, feedback_count = add_looks_and_feedback(con)
    con.close()
    print(f"Created {DB_PATH}")
    print("Demo credentials:")
    print("  Admin: admin@styleos.com / admin123")
    print("  Demo:  demo@styleos.com / demo123")
    print(f"Rows: 10 users, {item_count} wardrobe items, {look_count} saved looks, {feedback_count} feedback records")

if __name__ == "__main__":
    main()
