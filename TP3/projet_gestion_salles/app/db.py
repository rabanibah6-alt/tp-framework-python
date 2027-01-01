"""Accès SQLite : une connexion par requête, fermée automatiquement."""
import sqlite3
from contextlib import closing

from flask import current_app, g

SCHEMA = """
CREATE TABLE IF NOT EXISTS salle (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    code        TEXT    NOT NULL UNIQUE,
    batiment    TEXT    NOT NULL,
    capacite    INTEGER NOT NULL CHECK (capacite > 0),
    type        TEXT    NOT NULL,
    projecteur  INTEGER NOT NULL DEFAULT 0
);
"""
DEMO = [
    ("A101", "A", 120, "amphi", 1),
    ("B204", "B", 40, "cours", 1),
    ("B205", "B", 35, "cours", 0),
    ("C001", "C", 24, "labo", 1),
]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


def fermer_db(_erreur=None):
    connexion = g.pop("db", None)
    if connexion is not None:
        connexion.close()


def init_app(app):
    app.teardown_appcontext(fermer_db)
    with closing(sqlite3.connect(app.config["DATABASE"])) as connexion, connexion:
        connexion.executescript(SCHEMA)
        vide = connexion.execute("SELECT COUNT(*) FROM salle").fetchone()[0] == 0
        if vide and app.config["DONNEES_DEMO"]:
            connexion.executemany(
                "INSERT INTO salle (code, batiment, capacite, type, projecteur) VALUES (?,?,?,?,?)", DEMO
            )
