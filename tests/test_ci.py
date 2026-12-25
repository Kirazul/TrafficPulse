# ===== 1. Préparer l'environnement AVANT d'importer l'application =====
import os

# app.py lit MODEL_URI au moment de l'import : on lui indique le dossier du modèle
os.environ["MODEL_URI"] = "api/model"

import pytest
from fastapi.testclient import TestClient  # faux client HTTP, sans serveur ni port

from app import app

client = TestClient(app)

# Un moment type, réutilisé par plusieurs tests
LUNDI_8H = {"heure": 8, "jour": "lundi", "mois": 10, "ferie": False}


def predire(**changements):
    reponse = client.post("/predict", json=dict(LUNDI_8H, **changements))
    assert reponse.status_code == 200
    return reponse.json()


# ===== 2. L'API répond =====
def test_health():
    reponse = client.get("/health")
    assert reponse.status_code == 200
    assert reponse.json() == {"status": "ok"}


# ===== 3. Les prédictions sont logiques =====
def test_heure_de_pointe_dense():
    assert predire()["niveau"] == "dense"


def test_nuit_fluide():
    assert predire(heure=3)["niveau"] == "fluide"


def test_ferie_moins_de_trafic():
    assert predire(ferie=True)["trafic"] < predire(ferie=False)["trafic"]


def test_dimanche_matin_moins_que_lundi_matin():
    assert predire(jour="dimanche")["trafic"] < predire(jour="lundi")["trafic"]


# ===== 4. Les données invalides sont refusées (code 422) =====
@pytest.mark.parametrize("champ, valeur", [
    ("heure", 24), ("heure", "abc"), ("mois", 13), ("jour", "monday")])
def test_donnee_invalide_refusee(champ, valeur):
    reponse = client.post("/predict", json=dict(LUNDI_8H, **{champ: valeur}))
    assert reponse.status_code == 422


def test_champ_manquant_refuse():
    assert client.post("/predict", json={"heure": 8}).status_code == 422
