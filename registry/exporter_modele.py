# ===== Copier le champion dans le dossier api/model, pour le mettre dans l'image Docker =====
import os
import shutil

import mlflow
import mlflow.sklearn

mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
modele = mlflow.sklearn.load_model("models:/trafic-model@champion")

# save_model refuse un dossier déjà rempli : on supprime l'ancien d'abord
shutil.rmtree("api/model", ignore_errors=True)
mlflow.sklearn.save_model(modele, "api/model", serialization_format="cloudpickle")
print("Champion exporté dans api/model/")
