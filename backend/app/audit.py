import sqlite3
import json
from datetime import datetime

class Audit:
    def __init__(self, db_path="audit.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init()

    def _init(self):
        cur = self.conn.cursor()
        cur.execute("""
        CREATE TABLE IF NOT EXISTS audit (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user TEXT,
            prompt TEXT,
            created_at TEXT,
            stage TEXT,
            data TEXT,
            approved INTEGER DEFAULT 0
        )""")
        self.conn.commit()

    def create_entry(self, user, prompt, stage="init"):
        cur = self.conn.cursor()
        now = datetime.utcnow().isoformat()
        cur.execute("INSERT INTO audit (user,prompt,created_at,stage,data) VALUES (?,?,?,?,?)",
                    (user, prompt, now, stage, json.dumps({})))
        self.conn.commit()
        return cur.lastrowid

    def update(self, audit_id, stage, data: dict):
        cur = self.conn.cursor()
        cur.execute("SELECT data FROM audit WHERE id=?", (audit_id,))
        row = cur.fetchone()
        existing = json.loads(row[0]) if row and row[0] else {}
        existing.update(data)
        cur.execute("UPDATE audit SET stage=?, data=? WHERE id=?", (stage, json.dumps(existing), audit_id))
        self.conn.commit()

    def get(self, audit_id):
        cur = self.conn.cursor()
        cur.execute("SELECT data,approved FROM audit WHERE id=?", (audit_id,))
        row = cur.fetchone()
        if not row:
            return None
        data = json.loads(row[0]) if row[0] else {}
        data["approved"] = bool(row[1])
        return data

    def approve(self, audit_id):
        cur = self.conn.cursor()
        cur.execute("UPDATE audit SET approved=1 WHERE id=?", (audit_id,))
        self.conn.commit()
