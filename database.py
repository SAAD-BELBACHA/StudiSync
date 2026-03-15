import sqlite3
from datetime import datetime, timezone
from flask import g
from config import DB_PATH


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA journal_mode=WAL")
        g.db.execute("PRAGMA foreign_keys=ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    import os
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS documents (
            id            TEXT    PRIMARY KEY,
            title         TEXT    NOT NULL,
            doc_type      TEXT    NOT NULL,
            university    TEXT    NOT NULL,
            program       TEXT    NOT NULL,
            professor     TEXT,
            semester      TEXT    NOT NULL,
            year          INTEGER,
            original_name TEXT    NOT NULL,
            file_size_kb  INTEGER NOT NULL,
            upvotes       INTEGER NOT NULL DEFAULT 0,
            uploaded_at   TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS vote_tokens (
            token_hash    TEXT NOT NULL,
            document_id   TEXT NOT NULL,
            voted_at      TEXT NOT NULL,
            PRIMARY KEY (token_hash, document_id),
            FOREIGN KEY (document_id) REFERENCES documents(id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_doc_university ON documents(university);
        CREATE INDEX IF NOT EXISTS idx_doc_program    ON documents(program);
        CREATE INDEX IF NOT EXISTS idx_doc_professor  ON documents(professor);
        CREATE INDEX IF NOT EXISTS idx_doc_semester   ON documents(semester);
        CREATE INDEX IF NOT EXISTS idx_doc_type       ON documents(doc_type);
        CREATE INDEX IF NOT EXISTS idx_doc_upvotes    ON documents(upvotes);
    """)
    conn.commit()
    conn.close()


def search_documents(q=None, university=None, program=None,
                     professor=None, semester=None, doc_type=None, sort=None):
    db = get_db()
    conditions = []
    params = []

    if q:
        conditions.append("(title LIKE ? OR university LIKE ? OR program LIKE ? OR professor LIKE ?)")
        like = f"%{q}%"
        params.extend([like, like, like, like])
    if university:
        conditions.append("university = ?")
        params.append(university)
    if program:
        conditions.append("program = ?")
        params.append(program)
    if professor:
        conditions.append("professor LIKE ?")
        params.append(f"%{professor}%")
    if semester:
        conditions.append("semester = ?")
        params.append(semester)
    if doc_type:
        conditions.append("doc_type = ?")
        params.append(doc_type)

    where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
    order = "ORDER BY upvotes DESC" if sort == "top" else "ORDER BY uploaded_at DESC"
    sql = f"SELECT * FROM documents {where} {order} LIMIT 50"
    return db.execute(sql, params).fetchall()


def get_filter_options():
    db = get_db()
    universities = [r[0] for r in db.execute("SELECT DISTINCT university FROM documents ORDER BY university").fetchall()]
    programs = [r[0] for r in db.execute("SELECT DISTINCT program FROM documents ORDER BY program").fetchall()]
    semesters = [r[0] for r in db.execute("SELECT DISTINCT semester FROM documents ORDER BY semester DESC").fetchall()]
    return universities, programs, semesters


def get_document(doc_id):
    db = get_db()
    return db.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()


def insert_document(meta: dict) -> str:
    db = get_db()
    db.execute(
        """INSERT INTO documents
           (id, title, doc_type, university, program, professor,
            semester, year, original_name, file_size_kb, uploaded_at)
           VALUES (:id, :title, :doc_type, :university, :program, :professor,
                   :semester, :year, :original_name, :file_size_kb, :uploaded_at)""",
        meta,
    )
    db.commit()
    return meta["id"]


def record_vote(token_hash: str, doc_id: str) -> dict:
    db = get_db()
    existing = db.execute(
        "SELECT 1 FROM vote_tokens WHERE token_hash=? AND document_id=?",
        (token_hash, doc_id),
    ).fetchone()

    if existing:
        row = db.execute("SELECT upvotes FROM documents WHERE id=?", (doc_id,)).fetchone()
        return {"upvotes": row["upvotes"], "already_voted": True}

    try:
        now = datetime.now(timezone.utc).isoformat()
        db.execute(
            "INSERT INTO vote_tokens (token_hash, document_id, voted_at) VALUES (?,?,?)",
            (token_hash, doc_id, now),
        )
        db.execute("UPDATE documents SET upvotes = upvotes + 1 WHERE id=?", (doc_id,))
        db.commit()
    except sqlite3.IntegrityError:
        row = db.execute("SELECT upvotes FROM documents WHERE id=?", (doc_id,)).fetchone()
        return {"upvotes": row["upvotes"], "already_voted": True}

    row = db.execute("SELECT upvotes FROM documents WHERE id=?", (doc_id,)).fetchone()
    return {"upvotes": row["upvotes"], "already_voted": False}
