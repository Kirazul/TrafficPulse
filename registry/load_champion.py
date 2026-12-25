# ===== Charger le champion depuis le Registry et faire une prédiction =====
import os

import mlflow
import mlflow.sklearn
import pandas as pd

mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
modele = mlflow.sklearn.load_model("models:/trafic-model@champion")
print("Modèle chargé :", type(modele).__name__)
print("Colonnes attendues :", list(modele.feature_names_in_))

# Un lundi d'octobre à 8 h, jour non férié
ligne = pd.get_dummies(pd.DataFrame([{"heure": 8, "jour": "lundi", "mois": 10, "ferie": 0}]))
ligne = ligne.reindex(columns=modele.feature_names_in_, fill_value=0)
print("Trafic prévu :", round(modele.predict(ligne)[0]), "véhicules par heure")
