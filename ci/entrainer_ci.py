# ===== 1. Importer les bibliothèques =====
import shutil

import mlflow.sklearn
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split

MAE_MAXIMUM = 300      # au-delà, le modèle est jugé trop mauvais et le pipeline s'arrête

# ===== 2. Lire et préparer les données (comme l'essai 3) =====
df = pd.read_csv("data/trafic.csv")
X = pd.get_dummies(df[["heure", "jour", "mois", "ferie"]])
X_train, X_test, y_train, y_test = train_test_split(
    X, df["trafic"], test_size=0.2, shuffle=False)

# ===== 3. Entraîner le modèle =====
# random_state=42 : même résultat à chaque exécution (indispensable en CI)
modele = RandomForestRegressor(n_estimators=100, max_depth=12, min_samples_leaf=5,
                               random_state=42, n_jobs=-1)
modele.fit(X_train, y_train)

# ===== 4. Contrôler la qualité =====
mae = mean_absolute_error(y_test, modele.predict(X_test))
print(f"MAE : {mae:.1f} véhicules par heure (maximum accepté : {MAE_MAXIMUM})")
if mae > MAE_MAXIMUM:
    raise SystemExit("Modèle trop mauvais : arrêt du pipeline")

# ===== 5. Écrire le modèle dans api/model =====
# Pas de serveur MLflow ici : on écrit dans un dossier ordinaire, copié ensuite dans l'image
shutil.rmtree("api/model", ignore_errors=True)
mlflow.sklearn.save_model(modele, "api/model", serialization_format="cloudpickle")
print("Modèle écrit dans api/model/")
