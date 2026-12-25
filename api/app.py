# ===== 1. Importer les bibliothèques =====
import os                                  # lire les variables d'environnement
from typing import Literal                 # limiter les valeurs possibles d'un champ

import mlflow
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field      # décrire et valider les données reçues

# ===== 2. Créer l'application =====
app = FastAPI(title="API Trafic routier",
              description="Prédit le nombre de véhicules par heure sur l'autoroute I-94")

# ===== 3. Lire la configuration dans les variables d'environnement =====
# Le même code marche sur le poste, dans un conteneur ou dans Kubernetes
TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db")
MODEL_URI = os.getenv("MODEL_URI", "models:/trafic-model@champion")

# ===== 4. Charger le modèle UNE SEULE FOIS, au démarrage =====
mlflow.set_tracking_uri(TRACKING_URI)
model = mlflow.sklearn.load_model(MODEL_URI)
print(f"Modèle chargé depuis : {MODEL_URI}")

# Sécurité : refuser un modèle qui attend des colonnes que l'API ne reçoit pas (la météo)
inconnues = [c for c in model.feature_names_in_
             if c not in ("heure", "mois", "ferie") and not c.startswith("jour_")]
if inconnues:
    raise RuntimeError(f"Modèle incompatible avec l'API, colonnes inconnues : {inconnues}")


# ===== 5. Décrire les données attendues (validées automatiquement) =====
class Moment(BaseModel):
    heure: int = Field(ge=0, le=23, examples=[8])
    jour: Literal["lundi", "mardi", "mercredi", "jeudi",
                  "vendredi", "samedi", "dimanche"]
    mois: int = Field(ge=1, le=12, examples=[10])
    ferie: bool = False


# ===== 6. Route /health : vérifier que l'API est en vie =====
@app.get("/health")
def health():
    return {"status": "ok"}


# ===== 7. Route /predict : recevoir un moment, renvoyer le trafic prévu =====
@app.post("/predict")
def predict(moment: Moment):
    # a) transformer la demande en tableau d'une ligne
    ligne = pd.DataFrame([moment.model_dump()])
    # b) transformer le texte « jour » en colonnes 0/1, comme à l'entraînement
    ligne = pd.get_dummies(ligne, columns=["jour"])
    # c) garder les colonnes du modèle, dans le bon ordre ; les absentes valent 0
    ligne = ligne.reindex(columns=model.feature_names_in_, fill_value=0)
    # d) prédire
    trafic = round(float(model.predict(ligne)[0]))
    # e) traduire en niveau : seuils proches des quartiles des données (1250 et 4952)
    if trafic < 1250:
        niveau = "fluide"
    elif trafic < 4950:
        niveau = "modéré"
    else:
        niveau = "dense"
    return {"trafic": trafic, "unite": "véhicules par heure", "niveau": niveau}
