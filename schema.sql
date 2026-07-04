DROP TABLE IF EXISTS feedback;
DROP TABLE IF EXISTS saved_looks;
DROP TABLE IF EXISTS wardrobe_items;
DROP TABLE IF EXISTS users;

CREATE TABLE users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    user_type TEXT NOT NULL CHECK(user_type IN ('Women','Men','Kids')),
    height REAL,
    shoulder REAL,
    chest REAL,
    waist REAL,
    hips REAL,
    preferred_fit TEXT DEFAULT 'Regular',
    created_at TEXT NOT NULL
);

CREATE TABLE wardrobe_items(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    user_type TEXT NOT NULL,
    category TEXT NOT NULL,
    color TEXT NOT NULL,
    fabric TEXT,
    pattern TEXT,
    occasion TEXT,
    size_label TEXT,
    fit_type TEXT,
    garment_chest REAL,
    garment_waist REAL,
    garment_hips REAL,
    warmth INTEGER DEFAULT 2,
    comfort_score INTEGER DEFAULT 7,
    times_worn INTEGER DEFAULT 0,
    last_worn TEXT,
    notes TEXT,
    FOREIGN KEY(user_id) REFERENCES users(id)
);

CREATE TABLE saved_looks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    occasion TEXT,
    weather TEXT,
    mode TEXT,
    items_json TEXT NOT NULL,
    explanation TEXT,
    comfort INTEGER,
    confidence INTEGER,
    fit_rating INTEGER,
    created_at TEXT NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id)
);

CREATE TABLE feedback(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    look_id INTEGER,
    comfort INTEGER,
    confidence INTEGER,
    satisfaction INTEGER,
    fit_accuracy TEXT,
    notes TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY(user_id) REFERENCES users(id),
    FOREIGN KEY(look_id) REFERENCES saved_looks(id)
);
