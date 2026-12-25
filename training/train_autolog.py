# ===== Suivi automatique : MLflow note tout seul les paramètres et les métriques =====
import os
import sys

import mlflow
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split

for flux in (sys.stdout, sys.stderr):
    flux.reconfigure(errors="replace")

df = pd.read_csv("data/trafic.csv")
X = pd.get_dummies(df[["heure", "jour", "mois", "ferie"]])
X_train, X_test, y_train, y_test = train_test_split(
    X, df["trafic"], test_size=0.2, shuffle=False)

mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
# Expérience séparée : les métriques automatiques n'ont pas les mêmes noms que les nôtres
mlflow.set_experiment("trafic-autolog")
mlflow.sklearn.autolog(serialization_format="cloudpickle")

with mlflow.start_run(run_name="essai-auto"):
    modele = RandomForestRegressor(n_estimators=50, max_depth=10, random_state=42)
    modele.fit(X_train, y_train)
    print("R2 sur le test :", round(modele.score(X_test, y_test), 3))
