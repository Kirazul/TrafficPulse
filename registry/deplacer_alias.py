# ===== Montrer qu'on change de modèle en production en déplaçant un alias =====
import os
import sys

import mlflow
from mlflow import MlflowClient

for flux in (sys.stdout, sys.stderr):
    flux.reconfigure(errors="replace")

mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
client = MlflowClient()


def version_champion():
    return client.get_model_version_by_alias("trafic-model", "champion").version


# ===== 1. Enregistrer l'essai 2 comme nouvelle version =====
runs = mlflow.search_runs(experiment_names=["trafic-prediction"],
                          filter_string="tags.mlflow.runName = 'essai-2'")
if runs.empty:
    raise SystemExit("Essai 2 introuvable : lancez d'abord training/train_mlflow.py")
nouvelle = mlflow.register_model(f"runs:/{runs.iloc[0]['run_id']}/model", "trafic-model").version

# ===== 2. Déplacer l'alias, puis revenir en arrière =====
ancienne = version_champion()
print("Champion au départ        : version", ancienne)
client.set_registered_model_alias("trafic-model", "champion", nouvelle)
print("Après déplacement         : version", version_champion())
client.set_registered_model_alias("trafic-model", "champion", ancienne)
print("Après retour en arrière   : version", version_champion())
