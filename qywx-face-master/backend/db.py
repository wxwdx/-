import sqlite3
from pathlib import Path
from typing import List, Optional, Tuple

DB_PATH = Path(__file__).resolve().parent / "face_db.sqlite3"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they do not exist."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS persons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT,
            username TEXT,
            name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS faces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            person_id INTEGER NOT NULL,
            embedding TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (person_id) REFERENCES persons(id)
        )
        """
    )

    conn.commit()
    conn.close()


def get_or_create_person(
    *, student_id: Optional[str] = None, username: Optional[str] = None, name: Optional[str] = None
) -> int:
    """
    Find existing person by student_id or username, otherwise create one.
    Returns person_id.
    """
    conn = get_connection()
    cur = conn.cursor()

    # Prefer student_id as stable key; fall back to username
    if student_id:
        cur.execute("SELECT id FROM persons WHERE student_id = ?", (student_id,))
        row = cur.fetchone()
        if row:
            conn.close()
            return row["id"]

    if username and not student_id:
        cur.execute("SELECT id FROM persons WHERE username = ?", (username,))
        row = cur.fetchone()
        if row:
            conn.close()
            return row["id"]

    cur.execute(
        """
        INSERT INTO persons (student_id, username, name)
        VALUES (?, ?, ?)
        """,
        (student_id, username, name or username or student_id),
    )
    person_id = cur.lastrowid
    conn.commit()
    conn.close()
    return person_id


def add_face(person_id: int, embedding: List[float]) -> int:
    """
    Store a face embedding for a person.
    Embedding is stored as comma-separated string for simplicity.
    """
    emb_text = ",".join(f"{x:.6f}" for x in embedding)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO faces (person_id, embedding)
        VALUES (?, ?)
        """,
        (person_id, emb_text),
    )
    face_id = cur.lastrowid
    conn.commit()
    conn.close()
    return face_id


def get_all_embeddings() -> List[Tuple[int, Optional[str], Optional[str], str]]:
    """
    Return list of (person_id, student_id, name, embedding_text)
    joining persons and faces.
    """
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT p.id as person_id, p.student_id, p.name, f.embedding
        FROM faces f
        JOIN persons p ON f.person_id = p.id
        """
    )
    rows = cur.fetchall()
    conn.close()
    return [(r["person_id"], r["student_id"], r["name"], r["embedding"]) for r in rows]


