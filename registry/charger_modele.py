# ===== Recharger le modèle d'un essai précis, sans passer par le Registry =====
import os

import mlflow
import mlflow.sklearn

mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
runs = mlflow.search_runs(experiment_names=["trafic-prediction"],
                          order_by=["metrics.mae ASC"])
run_id = runs.iloc[0]["run_id"]

modele = mlflow.sklearn.load_model(f"runs:/{run_id}/model")
print("Essai rechargé :", runs.iloc[0]["tags.mlflow.runName"])
print("Modèle :", type(modele).__name__, "|", modele.n_features_in_, "colonnes attendues")
