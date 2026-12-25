# TrafficPulse : prédire le trafic routier par heure

Projet MLOps, École Polytechnique de Sousse, 5ème DS, groupe 3.
**Mohamed Aziz Mansour et Rimel Zouari.** Enseignant : Bilel Amdouni.

**Le problème :** combien de véhicules vont passer sur une autoroute à une heure donnée ?
La réponse aide à choisir l'heure des travaux, à informer les conducteurs et à éviter les bouchons.

## La chaîne complète

```mermaid
flowchart LR
    A[Données<br/>data/] --> B[Entraînement<br/>training/]
    B --> C[MLflow<br/>suivi des essais]
    C --> D[Registry<br/>alias champion]
    D --> E[API FastAPI<br/>api/]
    E --> F[Image Docker<br/>docker/]
    F --> G[CI/CD<br/>GitHub Actions + Jenkins]
    G --> H[GHCR<br/>image publiée]
    H --> I[Kubernetes<br/>k8s/]
```

## Tout démarrer en une commande

Docker Desktop doit être lancé.

```powershell
docker compose -f docker/docker-compose.yml up --build -d
```

Cette commande démarre MLflow, entraîne les modèles, enregistre le meilleur, puis lance l'API.

| Adresse | Contenu |
|---|---|
| http://localhost:8000/docs | tester l'API |
| http://localhost:5000 | voir les essais dans MLflow |

Arrêter : `docker compose -f docker/docker-compose.yml down`

## Utiliser l'API

```powershell
curl.exe http://localhost:8000/health
python tests/test_api.py
```

`POST /predict` reçoit `{"heure": 8, "jour": "lundi", "mois": 10, "ferie": false}`
et répond `{"trafic": 5736, "unite": "véhicules par heure", "niveau": "dense"}`.

## Les données

[Metro Interstate Traffic Volume](https://archive.ics.uci.edu/dataset/492/metro+interstate+traffic+volume)
(UCI, licence CC BY 4.0) : 48 204 lignes, autoroute I-94 aux États-Unis, de 2012 à 2018.
Après nettoyage : **40 564 heures**.

## Les résultats

Test sur les 20 % les plus récents. MAE = erreur moyenne en véhicules par heure.

| Essai | Modèle | MAE | R² |
|---|---|---|---|
| 1 | Régression linéaire | 1570 | 0,188 |
| 2 | Forêt, 50 arbres, profondeur 8 | 290 | 0,945 |
| **3** | **Forêt, 100 arbres, profondeur 12** | **239** | **0,959** |
| 4 | Comme l'essai 3, avec la météo | 240 | 0,957 |

L'essai 3 est retenu : la plus petite erreur, et moins d'informations à demander.

## Travailler sans Docker

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt -r requirements-dev.txt

python data/preparer_donnees.py         # nettoyer les données
python training/train_mlflow.py         # lancer les 4 essais
python training/lire_runs.py            # les comparer
python registry/register_model.py       # enregistrer le champion
python registry/exporter_modele.py      # le copier dans api/model
pytest                                  # tester
uvicorn app:app --app-dir api           # lancer l'API
```

Toutes les commandes se lancent depuis la racine du projet.

## CI/CD

- **GitHub Actions** (`.github/workflows/ci.yml`) : à chaque push, entraînement, tests, construction
  et essai de l'image. Depuis `develop`, l'image est publiée sur GHCR.
- **Jenkins** (`Jenkinsfile`, `jenkins/`) : le même pipeline sur notre serveur, déclenché par un webhook.

## Kubernetes

```powershell
minikube start --driver=docker --cpus=2 --memory=2200
kubectl create namespace trafic
minikube image load trafic-api:1.0
kubectl apply -f k8s/
minikube service trafic-api -n trafic --url
```

## Organisation

`develop` contient la dernière version. Chaque partie a sa branche, fusionnée dans `develop`.

| Branche | Partie | Responsable |
|---|---|---|
| `projet-modele` | données et modèle | Mohamed Aziz |
| `projet-mlflow` | suivi et registry | Mohamed Aziz |
| `projet-api` | API et tests | Rimel |
| `projet-docker` | Docker et Compose | Mohamed Aziz |
| `projet-cicd` | GitHub Actions et Jenkins | Rimel |
| `projet-kubernetes` | Kubernetes | Rimel |
| `projet-documentation` | README et réflexion | Mohamed Aziz |
