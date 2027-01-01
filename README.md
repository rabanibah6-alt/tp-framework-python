# TP Frameworks Python

Comptes rendus et code des travaux pratiques du cours **Introduction aux frameworks Python**
(Dr. Cheikh Ahmed Telmoud, Master Systèmes d'Information, FST, Université de Nouakchott, 2026-2027).

**Étudiant :** Rabani Elbessry, matricule C34778

| TP | Sujet | Compte rendu | Code |
|----|-------|--------------|------|
| 1 | Analyse architecturale d'une boutique en ligne | [PDF](TP1/TP%201%20Framework%20Python.pdf) | sans code |
| 2 | Bibliothèque universitaire avec Django | [PDF](TP2/TP%202%20Framework%20Python.pdf) | [projet_bibliotheque](TP2/projet_bibliotheque) |
| 3 | Gestion des salles de cours avec Flask | [PDF](TP3/TP%203%20Framework%20Python.pdf) | [projet_gestion_salles](TP3/projet_gestion_salles) |
| 4 | API des notes avec FastAPI | [PDF](TP4/TP%204%20Framework%20Python.pdf) | [projet_gestion_notes](TP4/projet_gestion_notes) |

## Lancer un projet

Python 3.11 ou plus. Dans le dossier du projet, sous Windows :

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**TP2, Django**

```bash
python manage.py migrate
python manage.py donnees_demo
python manage.py createsuperuser
python manage.py runserver
python manage.py test
```

Catalogue : http://127.0.0.1:8000/ | Admin : `/admin/` | API : `/api/livres/`

**TP3, Flask**

```bash
python run.py
python -m pytest
```

Salles : http://127.0.0.1:5000/salles/ | API : `/api/salles` | Documentation : `/api/docs`

**TP4, FastAPI**

```bash
python donnees_demo.py
uvicorn app.main:app --reload
python -m pytest
```

Documentation interactive : http://127.0.0.1:8000/docs

Toutes les données de démonstration sont fictives.
