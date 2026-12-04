import sqlite3
from pathlib import Path

DEFAULT_DB = Path(__file__).resolve().parents[1] / 'boardgameclub.db'

SCHEMA = '''
CREATE TABLE IF NOT EXISTS users (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE,
 role TEXT NOT NULL CHECK(role IN ('Customer','Administrator'))
);
CREATE TABLE IF NOT EXISTS categories (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS board_games (
 id INTEGER PRIMARY KEY, category_id INTEGER NOT NULL REFERENCES categories(id),
 title TEXT NOT NULL, description TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS bookings (
 id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
 board_game_id INTEGER NOT NULL REFERENCES board_games(id),
 start_time TEXT NOT NULL, end_time TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('Pending','Confirmed','Active','Completed','Cancelled')),
 CHECK(end_time > start_time)
);
CREATE TABLE IF NOT EXISTS notifications (
 id INTEGER PRIMARY KEY, booking_id INTEGER NOT NULL REFERENCES bookings(id),
 message TEXT NOT NULL, sent_at TEXT
);
'''

def connect(path):
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA foreign_keys = ON')
    return db

def initialize(path):
    db = connect(path)
    try:
        with db:
            db.executescript(SCHEMA)
            db.execute("INSERT OR IGNORE INTO users VALUES (1,'Demo Customer','customer@example.test','Customer'), (2,'Demo Admin','admin@example.test','Administrator'), (3,'Other Customer','other@example.test','Customer')")
            db.execute("INSERT OR IGNORE INTO categories VALUES (1,'Strategy')")
            db.execute("INSERT OR IGNORE INTO board_games VALUES (1,1,'Catan','Strategy board game'), (2,1,'Carcassonne','Tile placement game')")
    finally:
        db.close()
