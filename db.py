import sqlite3
import os
import logging

logger = logging.getLogger("agenda")

DB_PATH = os.environ.get("DATABASE_PATH", "agenda.db")


def get_connection():
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn
    except sqlite3.Error as exc:
        logger.error("falha ao conectar no banco: %s", exc)
        raise


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
        """
    )
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS login_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            sucesso INTEGER NOT NULL,
            criado_em TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()


def buscar_usuario(username):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM usuarios WHERE username = ?", (username,))
        row = cur.fetchone()
        return row
    finally:
        conn.close()


def registrar_login(username, sucesso):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO login_log (username, sucesso) VALUES (?, ?)",
            (username, 1 if sucesso else 0),
        )
        conn.commit()
    except sqlite3.Error as exc:
        logger.error("erro ao registrar log de login: %s", exc)
    finally:
        conn.close()
