# ===== Préparer le Registry au premier démarrage de Docker Compose =====
# Lancé par le service « entrainement ». S'il y a déjà un champion, il ne fait rien :
# on peut donc relancer « docker compose up » sans créer de nouvelles versions.
import os
import subprocess
import sys

import mlflow
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException

mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))

try:
    version = MlflowClient().get_model_version_by_alias("trafic-model", "champion").version
    print(f"Champion déjà présent (version {version}) : rien à faire")
except MlflowException as erreur:
    # On n'entraîne que si le modèle n'existe pas ; toute autre erreur doit être visible
    if erreur.error_code not in ("RESOURCE_DOES_NOT_EXIST", "INVALID_PARAMETER_VALUE"):
        raise
    print("Pas encore de champion : entraînement puis enregistrement")
    subprocess.run([sys.executable, "training/train_mlflow.py"], check=True)
    subprocess.run([sys.executable, "registry/register_model.py"], check=True)
