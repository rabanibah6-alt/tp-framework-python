"""Charge des données fictives : python donnees_demo.py"""
from app.database import Base, SessionLocal, engine
from app.models import Etudiant, Module, Note

Base.metadata.create_all(engine)
with SessionLocal() as session:
    if session.query(Etudiant).count() == 0:
        session.add_all([
            Etudiant(id=1, matricule="E0001", nom="Étudiant Test 1"),
            Etudiant(id=2, matricule="E0002", nom="Étudiant Test 2"),
            Module(id=1, code="WEB01", intitule="Frameworks Python", coefficient=3),
            Module(id=2, code="BD01", intitule="Bases de données", coefficient=2),
        ])
        session.flush()
        session.add_all([
            Note(etudiant_id=1, module_id=1, valeur=15),
            Note(etudiant_id=1, module_id=2, valeur=12.5),
            Note(etudiant_id=2, module_id=1, valeur=9),
        ])
        session.commit()
print("Données de démonstration prêtes.")
