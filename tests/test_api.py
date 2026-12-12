"""Tests de l'API du TP3 (6 tests), via TestClient : aucun serveur à lancer.

Ignorés tant que models/sentiment.joblib n'existe pas sur le poste (la CI
l'entraîne avant pytest : voir .github/workflows/ci.yml).
"""
from pathlib import Path

import pytest

MODELE = Path(__file__).resolve().parents[1] / "models" / "sentiment.joblib"
pytestmark = pytest.mark.skipif(not MODELE.exists(), reason="modèle non produit : python src/train.py")


@pytest.fixture(scope="module")
def client():
    from fastapi.testclient import TestClient

    from api.main import app
    with TestClient(app) as c:  # le "with" déclenche lifespan (chargement du modèle)
        yield c


def test_root(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["docs"] == "/docs"


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "OK"
    assert "TP2" in body["model"]


def test_predict_positif(client):
    r = client.post("/predict", json={"text": "Livraison rapide, produit conforme, très satisfait"})
    assert r.status_code == 200
    body = r.json()
    assert body["label"] == "POSITIVE"
    assert 0.5 <= body["score"] <= 1.0


def test_predict_negatif(client):
    r = client.post("/predict", json={"text": "Produit cassé et service injoignable, à fuir"})
    assert r.status_code == 200
    assert r.json()["label"] == "NEGATIVE"


def test_predict_texte_vide_422(client):
    assert client.post("/predict", json={"text": ""}).status_code == 422
    assert client.post("/predict", json={"text": "   "}).status_code == 422


def test_predict_champ_manquant_422(client):
    assert client.post("/predict", json={}).status_code == 422
    assert client.post("/predict", json={"text": 42}).status_code == 422


def test_rag_question_retourne_des_citations_verifiees(client, monkeypatch):
    class FakeRagService:
        def ask(self, question, top_k):
            assert question == "Quel endpoint utiliser ?"
            assert top_k == 2
            return {
                "answer": "Utilisez POST /predict.",
                "citations": [{"source": "demo.md", "chunk_id": "abc123"}],
                "citations_verified": True,
            }

    monkeypatch.setattr(client.app.state, "rag_service", FakeRagService())
    response = client.post(
        "/rag/ask",
        json={"question": "Quel endpoint utiliser ?", "top_k": 2},
    )
    assert response.status_code == 200
    assert response.json()["citations_verified"] is True
    assert response.json()["citations"][0]["source"] == "demo.md"


def test_rag_refuse_une_question_vide(client):
    assert client.post("/rag/ask", json={"question": "   "}).status_code == 422
