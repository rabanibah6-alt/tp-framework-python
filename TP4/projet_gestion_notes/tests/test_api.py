import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, creer_moteur, get_session
from app.main import app
from app.services import moyenne_ponderee


@pytest.fixture
def client():
    """Remplace la dépendance get_session par une base en mémoire."""
    moteur = creer_moteur("sqlite://", poolclass=StaticPool)
    Base.metadata.create_all(moteur)
    fabrique = sessionmaker(bind=moteur)

    def session_de_test():
        with fabrique() as session:
            yield session

    app.dependency_overrides[get_session] = session_de_test
    client = TestClient(app)
    client.post("/etudiants", json={"matricule": "E0001", "nom": "Étudiant Test"})
    client.post("/modules", json={"code": "WEB01", "intitule": "Frameworks", "coefficient": 3})
    client.post("/modules", json={"code": "BD01", "intitule": "Bases", "coefficient": 2})
    yield client
    app.dependency_overrides.clear()
    moteur.dispose()


def noter(client, valeur, module_id=1, etudiant_id=1):
    return client.post("/notes", json={"etudiant_id": etudiant_id, "module_id": module_id, "valeur": valeur})


@pytest.mark.parametrize("valeur, statut", [(0, 201), (20, 201), (-0.5, 422), (20.5, 422), ("abc", 422), (None, 422)])
def test_bornes_de_la_note(client, valeur, statut):
    assert noter(client, valeur).status_code == statut


def test_identifiants_inexistants(client):
    assert noter(client, 10, etudiant_id=99).status_code == 404
    assert noter(client, 10, module_id=99).status_code == 404
    assert client.get("/etudiants/99").status_code == 404
    assert client.get("/etudiants/abc").status_code == 422


def test_doublons(client):
    assert noter(client, 10).status_code == 201
    assert noter(client, 12).status_code == 409
    assert client.post("/etudiants", json={"matricule": "E0001", "nom": "Autre"}).status_code == 409


def test_champs_obligatoires_et_inconnus(client):
    assert client.post("/etudiants", json={"nom": "Sans matricule"}).status_code == 422
    assert client.post("/etudiants", json={"matricule": "E0002", "nom": "Ok", "age": 3}).status_code == 422


def test_releve_et_moyenne(client):
    assert client.get("/etudiants/1/notes").json()["moyenne"] is None
    noter(client, 15, 1)
    noter(client, 12.5, 2)
    releve = client.get("/etudiants/1/notes").json()
    assert releve["moyenne"] == 14.0
    assert [n["module"] for n in releve["notes"]] == ["BD01", "WEB01"]


def test_correction_et_suppression(client):
    noter(client, 10)
    assert client.patch("/notes/1", json={"valeur": 11}).json()["valeur"] == 11
    assert client.patch("/notes/1", json={"valeur": 21}).status_code == 422
    assert client.delete("/notes/1").status_code == 204
    assert client.delete("/notes/1").status_code == 404


def test_filtre_et_pagination(client):
    noter(client, 10, 1)
    noter(client, 11, 2)
    assert len(client.get("/notes?module_id=2").json()) == 1
    assert len(client.get("/notes?limite=1").json()) == 1
    assert client.get("/notes?limite=0").status_code == 422


def test_moyenne_ponderee():
    assert moyenne_ponderee([]) is None
    assert moyenne_ponderee([(10, 1), (20, 3)]) == 17.5


def test_documentation(client):
    assert client.get("/docs").status_code == 200
    assert "/notes/{note_id}" in client.get("/openapi.json").json()["paths"]
