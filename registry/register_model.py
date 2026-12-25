# ===== 1. Se connecter à MLflow =====
import os
import sys

import mlflow
from mlflow import MlflowClient

for flux in (sys.stdout, sys.stderr):
    flux.reconfigure(errors="replace")

# En local : sqlite:///mlflow.db ; avec Compose : http://localhost:5000
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
client = MlflowClient()

# ===== 2. Trouver le meilleur essai (la plus petite MAE) =====
runs = mlflow.search_runs(
    experiment_names=["trafic-prediction"],
    filter_string="attributes.status = 'FINISHED'",
    order_by=["metrics.mae ASC"])
if runs.empty:
    raise SystemExit("Aucun essai trouvé : lancez d'abord training/train_mlflow.py")

meilleur = runs.iloc[0]
print("Meilleur essai :", meilleur["tags.mlflow.runName"],
      "| MAE :", round(meilleur["metrics.mae"], 1))

# ===== 3. L'enregistrer dans le Registry =====
version = mlflow.register_model(f"runs:/{meilleur['run_id']}/model", "trafic-model").version

# ===== 4. Poser l'alias « champion » : c'est ce modèle que l'API chargera =====
client.set_registered_model_alias("trafic-model", "champion", version)
print(f"trafic-model version {version} -> alias champion")
