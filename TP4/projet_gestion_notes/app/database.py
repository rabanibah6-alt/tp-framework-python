import os
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

URL = os.environ.get("DATABASE_URL", f"sqlite:///{Path(__file__).resolve().parent.parent / 'notes.db'}")


def creer_moteur(url, **options):
    moteur = create_engine(url, connect_args={"check_same_thread": False}, **options)

    @event.listens_for(moteur, "connect")
    def activer_cles_etrangeres(connexion, _):
        connexion.execute("PRAGMA foreign_keys=ON")  # désactivées par défaut dans SQLite

    return moteur


engine = creer_moteur(URL)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_session():
    """Dépendance : ouvre une session par requête et la ferme à la fin."""
    with SessionLocal() as session:
        yield session
