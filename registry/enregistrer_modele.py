# ===== Réentraîner sur TOUTES les données et enregistrer dans le Registry du serveur =====
# Ce modèle reçoit l'alias « candidat » et non « champion » : il n'a pas été noté
# sur des données de test, il ne doit donc pas remplacer le champion tout seul.
import os
import sys

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient
from sklearn.ensemble import RandomForestRegressor

for flux in (sys.stdout, sys.stderr):
    flux.reconfigure(errors="replace")

# Serveur MLflow lancé par Docker Compose
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "http://localhost:5000"))
mlflow.set_experiment("trafic-candidat")

df = pd.read_csv("data/trafic.csv")
X = pd.get_dummies(df[["heure", "jour", "mois", "ferie"]])
modele = RandomForestRegressor(n_estimators=100, max_depth=12, min_samples_leaf=5,
                               random_state=42, n_jobs=-1)
modele.fit(X, df["trafic"])

with mlflow.start_run(run_name="toutes-les-donnees"):
    infos = mlflow.sklearn.log_model(modele, name="model",
                                     registered_model_name="trafic-model",
                                     serialization_format="cloudpickle")

version = infos.registered_model_version
MlflowClient().set_registered_model_alias("trafic-model", "candidat", version)
print(f"trafic-model version {version} -> alias candidat")
