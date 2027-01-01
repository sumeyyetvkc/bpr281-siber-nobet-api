import sqlite3
from pathlib import Path

from flask import current_app, g


DEFAULT_DB_YOLU = Path(__file__).resolve().parent / "data" / "api.db"
SCHEMA_YOLU = Path(__file__).resolve().parent / "schema.sql"


def sade(metin):
    if metin is None:
        return ""
    return str(metin).replace("İ", "i").replace("I", "i").replace("ı", "i").casefold()


def get_db():
    if "db" not in g:
        db_yolu = Path(current_app.config["DATABASE"])
        db_yolu.parent.mkdir(parents=True, exist_ok=True)
        g.db = sqlite3.connect(db_yolu)
        g.db.row_factory = sqlite3.Row
        g.db.create_function("sade", 1, sade)
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript(SCHEMA_YOLU.read_text(encoding="utf-8"))
    db.commit()