# ===== Même travail que enregistrer_modele.py, mais dans la base locale mlflow.db =====
import os
import runpy

os.environ["MLFLOW_TRACKING_URI"] = "sqlite:///mlflow.db"
runpy.run_path("registry/enregistrer_modele.py")
