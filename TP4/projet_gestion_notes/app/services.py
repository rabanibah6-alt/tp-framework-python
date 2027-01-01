"""Règles métier, indépendantes du protocole HTTP."""
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session


class Introuvable(Exception):
    pass


class Conflit(Exception):
    pass


def obtenir(session: Session, modele, identifiant: int):
    objet = session.get(modele, identifiant)
    if objet is None:
        raise Introuvable(f"{modele.__name__} {identifiant} introuvable")
    return objet


def enregistrer(session: Session, objet, conflit: str):
    session.add(objet)
    try:
        session.commit()
    except IntegrityError as erreur:
        session.rollback()
        raise Conflit(conflit) from erreur
    session.refresh(objet)
    return objet


def moyenne_ponderee(lignes: list[tuple[float, int]]) -> float | None:
    """Moyenne de couples (note, coefficient), arrondie à deux décimales."""
    total = sum(coefficient for _, coefficient in lignes)
    if total == 0:
        return None
    return round(sum(note * coefficient for note, coefficient in lignes) / total, 2)
