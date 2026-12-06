"""One persistent conversation per user. Local SQLite, no external data service."""
from contextlib import closing
from database import get_connection


def init_chat():
    with closing(get_connection()) as db, db:
        db.execute('''CREATE TABLE IF NOT EXISTS chat_turns (
            turn_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL REFERENCES users(user_id),
            question TEXT NOT NULL, answer TEXT NOT NULL,
            intent TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)''')
        db.execute('CREATE INDEX IF NOT EXISTS idx_chat_user ON chat_turns(user_id, turn_id)')


def get_history(user_id, limit=30):
    init_chat()
    with closing(get_connection()) as db:
        rows = db.execute('SELECT turn_id, question, answer, intent, created_at FROM chat_turns WHERE user_id=? ORDER BY turn_id DESC LIMIT ?', (user_id, max(1, min(100, int(limit))))).fetchall()
    return [dict(row) for row in reversed(rows)]


def save_turn(user_id, question, answer, intent):
    init_chat()
    with closing(get_connection()) as db, db:
        db.execute('INSERT INTO chat_turns(user_id, question, answer, intent) VALUES (?,?,?,?)', (user_id, question, answer, intent))


def clear_history(user_id):
    init_chat()
    with closing(get_connection()) as db, db:
        db.execute('DELETE FROM chat_turns WHERE user_id=?', (user_id,))
