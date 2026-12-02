import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "incidentes.db"

def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def inicializar():
    with conectar() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS incidentes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL,
                severidad TEXT NOT NULL,
                descripcion TEXT NOT NULL,
                fecha TEXT NOT NULL,
                trafico_mbps REAL NOT NULL,
                estado TEXT NOT NULL
            )
        """)
