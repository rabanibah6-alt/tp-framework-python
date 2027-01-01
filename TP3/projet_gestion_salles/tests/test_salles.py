import pytest

from app import create_app

NOUVELLE = {"code": "D110", "batiment": "D", "capacite": 50, "type": "cours", "projecteur": True}


@pytest.fixture
def client(tmp_path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")}).test_client()


def test_pages_web(client):
    assert client.get("/").status_code == 302
    assert "B204" in client.get("/salles/").text
    assert "B204" not in client.get("/salles/?capacite_min=100").text
    assert "120 places" in client.get("/salles/1").text
    assert client.get("/salles/99").status_code == 404


def test_liste_et_filtres(client):
    assert len(client.get("/api/salles").json) == 4
    assert [s["code"] for s in client.get("/api/salles?type=cours&capacite_min=40").json] == ["B204"]
    assert client.get("/api/salles?capacite_min=abc").status_code == 400


def test_creation_puis_consultation(client):
    reponse = client.post("/api/salles", json=NOUVELLE)
    assert reponse.status_code == 201
    assert client.get(reponse.headers["Location"]).json == {"id": 5, **NOUVELLE}


def test_code_en_double(client):
    assert client.post("/api/salles", json={**NOUVELLE, "code": "B204"}).status_code == 409


@pytest.mark.parametrize("champ, valeur", [
    ("code", "b204"), ("code", None), ("batiment", " "), ("capacite", 0),
    ("capacite", True), ("capacite", "50"), ("type", "gymnase"), ("projecteur", "oui"),
])
def test_validation(client, champ, valeur):
    reponse = client.post("/api/salles", json={**NOUVELLE, champ: valeur})
    assert reponse.status_code == 400
    assert list(reponse.json["erreurs"]) == [champ]


def test_corps_non_objet(client):
    assert client.post("/api/salles", json=[1]).status_code == 400


def test_modification_et_suppression(client):
    assert client.put("/api/salles/1", json=NOUVELLE).json["code"] == "D110"
    assert client.put("/api/salles/1", json={**NOUVELLE, "code": "B204"}).status_code == 409
    assert client.delete("/api/salles/1").status_code == 204
    assert client.get("/api/salles/1").status_code == 404
    assert client.delete("/api/salles/1").status_code == 404


def test_message_404_en_francais(client):
    reponse = client.get("/api/salles/99")
    assert reponse.status_code == 404
    assert reponse.json == {"message": "Salle introuvable."}


def test_documentation(client):
    assert client.get("/api/docs").status_code == 200
    assert "/salles" in client.get("/api/swagger.json").json["paths"]
