# ===== Lire et comparer les essais, du meilleur au moins bon =====
import os

import mlflow

mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))

# ASC : ordre croissant, car la MAE est une erreur (la plus petite est la meilleure)
runs = mlflow.search_runs(experiment_names=["trafic-prediction"],
                          order_by=["metrics.mae ASC"])

colonnes = ["tags.mlflow.runName", "params.modele", "params.n_estimators",
            "params.max_depth", "metrics.mae", "metrics.rmse", "metrics.r2"]
print(runs[colonnes].round(3).to_string(index=False))

meilleur = runs.iloc[0]
print()
print("Meilleur essai :", meilleur["tags.mlflow.runName"],
      "| id :", meilleur["run_id"][:8], "...")
