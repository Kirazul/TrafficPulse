# ===== 1. Importer les bibliothèques =====
import os
import sys

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import train_test_split

# Windows : éviter le crash d'affichage des emojis de MLflow
for flux in (sys.stdout, sys.stderr):
    flux.reconfigure(errors="replace")

# ===== 2. Charger les données =====
df = pd.read_csv("data/trafic.csv")
y = df["trafic"]                      # nombre de véhicules par heure

CALENDRIER = ["heure", "jour", "mois", "ferie"]
METEO = ["temperature", "pluie_mm", "nuages", "meteo"]


# ===== 3. Fonction : lancer un essai et l'enregistrer dans MLflow =====
def lancer_essai(nom, modele, colonnes):
    # get_dummies : transformer les textes (jour, meteo) en colonnes 0/1
    X = pd.get_dummies(df[colonnes])

    # 80 % apprentissage, 20 % test. shuffle=False : on garde l'ordre du temps,
    # le modèle apprend sur le passé et il est noté sur une période plus récente
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, shuffle=False)

    with mlflow.start_run(run_name=nom):
        modele.fit(X_train, y_train)
        pred = modele.predict(X_test)

        # --- Paramètres ---
        mlflow.log_param("modele", type(modele).__name__)
        mlflow.log_param("features", ",".join(colonnes))
        for p in ("n_estimators", "max_depth", "min_samples_leaf"):
            if p in modele.get_params():
                mlflow.log_param(p, modele.get_params()[p])

        # --- Métriques ---
        mae = mean_absolute_error(y_test, pred)        # erreur moyenne, en véhicules
        rmse = root_mean_squared_error(y_test, pred)   # punit plus les grosses erreurs
        r2 = r2_score(y_test, pred)                    # 1 = parfait, 0 = inutile
        mlflow.log_metric("mae", mae)
        mlflow.log_metric("rmse", rmse)
        mlflow.log_metric("r2", r2)

        # --- Modèle ---
        mlflow.sklearn.log_model(modele, name="model", serialization_format="cloudpickle")

        print(f"{nom} -> MAE : {mae:.1f} | RMSE : {rmse:.1f} | R2 : {r2:.3f}")


# ===== 4. Programme principal =====
# En local : sqlite:///mlflow.db ; avec Compose : http://localhost:5000
mlflow.set_tracking_uri(os.getenv("MLFLOW_TRACKING_URI", "sqlite:///mlflow.db"))
mlflow.set_experiment("trafic-prediction")

# Essai 1 : modèle simple, qui sert de point de comparaison
lancer_essai("essai-1", LinearRegression(), CALENDRIER)

# Essai 2 : petite forêt aléatoire
lancer_essai("essai-2", RandomForestRegressor(
    n_estimators=50, max_depth=8, random_state=42, n_jobs=-1), CALENDRIER)

# Essai 3 : forêt plus grande et plus profonde
lancer_essai("essai-3", RandomForestRegressor(
    n_estimators=100, max_depth=12, min_samples_leaf=5, random_state=42, n_jobs=-1), CALENDRIER)

# Essai 4 : la même forêt, avec la météo en plus
lancer_essai("essai-4", RandomForestRegressor(
    n_estimators=100, max_depth=12, min_samples_leaf=5, random_state=42, n_jobs=-1),
    CALENDRIER + METEO)
