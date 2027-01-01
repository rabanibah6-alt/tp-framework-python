"""Règles métier des salles, partagées par l'interface web et par l'API."""
import re
import sqlite3

from ..db import get_db

TYPES = ("cours", "labo", "amphi")
CHAMPS = ("code", "batiment", "capacite", "type", "projecteur")


class DonneesInvalides(Exception):
    def __init__(self, erreurs):
        super().__init__("Données invalides")
        self.erreurs = erreurs


class CodeExistant(Exception):
    pass


class SalleIntrouvable(Exception):
    pass


def _vers_dict(ligne):
    return {**dict(ligne), "projecteur": bool(ligne["projecteur"])}


def valider(donnees):
    if not isinstance(donnees, dict):
        raise DonneesInvalides({"corps": "Un objet JSON est attendu."})
    erreurs = {}
    code = donnees.get("code")
    if not isinstance(code, str) or not re.fullmatch(r"[A-Z][0-9]{3}", code):
        erreurs["code"] = "Une lettre majuscule suivie de trois chiffres, par exemple B204."
    batiment = donnees.get("batiment")
    if not isinstance(batiment, str) or not batiment.strip():
        erreurs["batiment"] = "Champ obligatoire."
    capacite = donnees.get("capacite")
    # type() et non isinstance() : en Python, True est aussi un int.
    if type(capacite) is not int or not 1 <= capacite <= 1000:
        erreurs["capacite"] = "Entier compris entre 1 et 1000."
    if donnees.get("type") not in TYPES:
        erreurs["type"] = "Valeurs possibles : " + ", ".join(TYPES) + "."
    if not isinstance(donnees.get("projecteur", False), bool):
        erreurs["projecteur"] = "true ou false."
    if erreurs:
        raise DonneesInvalides(erreurs)
    return {
        "code": code,
        "batiment": batiment.strip(),
        "capacite": capacite,
        "type": donnees["type"],
        "projecteur": donnees.get("projecteur", False),
    }


def lister(capacite_min=None, type_salle=None):
    sql, parametres = "SELECT * FROM salle WHERE 1=1", []
    if capacite_min is not None:
        sql += " AND capacite >= ?"
        parametres.append(capacite_min)
    if type_salle:
        sql += " AND type = ?"
        parametres.append(type_salle)
    return [_vers_dict(l) for l in get_db().execute(sql + " ORDER BY code", parametres)]


def obtenir(salle_id):
    ligne = get_db().execute("SELECT * FROM salle WHERE id = ?", (salle_id,)).fetchone()
    if ligne is None:
        raise SalleIntrouvable(salle_id)
    return _vers_dict(ligne)


def _executer(sql, parametres):
    try:
        with get_db() as connexion:
            return connexion.execute(sql, parametres)
    except sqlite3.IntegrityError as erreur:
        raise CodeExistant() from erreur


def creer(donnees):
    salle = valider(donnees)
    curseur = _executer(
        "INSERT INTO salle (code, batiment, capacite, type, projecteur) VALUES (?,?,?,?,?)",
        [salle[c] for c in CHAMPS],
    )
    return obtenir(curseur.lastrowid)


def remplacer(salle_id, donnees):
    obtenir(salle_id)
    salle = valider(donnees)
    _executer(
        "UPDATE salle SET code=?, batiment=?, capacite=?, type=?, projecteur=? WHERE id=?",
        [salle[c] for c in CHAMPS] + [salle_id],
    )
    return obtenir(salle_id)


def supprimer(salle_id):
    obtenir(salle_id)
    _executer("DELETE FROM salle WHERE id = ?", (salle_id,))
