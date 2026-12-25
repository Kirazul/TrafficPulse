# Réflexion : ce que nous avons fait et pourquoi

## 1. Modèle

**Pourquoi une régression ?** On prédit un nombre de véhicules, pas une catégorie.

**Pourquoi nettoyer les données ?** Le fichier original contient :
- des heures en double (plusieurs lignes météo pour une même heure) ;
- 10 températures à 0 kelvin (capteur en panne) ;
- une pluie de 9 831 mm en une heure (impossible) ;
- des jours fériés marqués seulement à minuit : nous les avons étendus à toute la journée.

**Pourquoi tester sur les 20 % les plus récents ?** En vrai, on prédit le futur. Un mélange au hasard
placerait des heures voisines dans l'apprentissage et dans le test, et le résultat serait trop optimiste.

**Pourquoi la MAE pour choisir ?** Elle se lit directement : « le modèle se trompe de 239 véhicules en
moyenne ». Le RMSE punit plus les grosses erreurs, le R² permet de comparer à une prédiction constante.

**Que montrent les essais ?**
- Essai 1 : la régression linéaire échoue (R² 0,19), car le trafic ne suit pas une droite dans la journée.
- Essais 2 et 3 : la forêt aléatoire suit les heures de pointe ; plus profonde, elle est plus précise.
- Essai 4 : la météo n'améliore pas le résultat (240 contre 239). Nous gardons le modèle le plus simple.

**Limites.** L'erreur est plus grande les jours fériés, car il y a peu d'exemples. Le modèle ne connaît ni
les accidents ni les travaux. Les données s'arrêtent en 2018 : il faudrait réentraîner avec des données
récentes. Enfin, nous avons choisi l'essai sur les données de test : un troisième jeu, de validation,
donnerait une note finale plus neutre.

## 2. Git et GitHub

**Pourquoi une branche par partie ?** Si une partie casse quelque chose, `develop` reste utilisable.

**Pourquoi `.gitignore` ?** `venv/`, `mlflow.db` et `api/model/` sont lourds et recréés par les scripts.
Les secrets, eux, ne doivent jamais être publiés.

## 3. MLflow

**À quoi sert MLflow ?** Chaque essai garde ses paramètres, ses métriques et son modèle. On peut prouver
quel modèle est le meilleur et le recharger sans le réentraîner.

**Différence avec autolog ?** `train_autolog.py` note tout automatiquement. `train_mlflow.py` note
seulement ce que nous avons choisi, avec les mêmes noms pour tous les essais.

## 4. Registry et API

**Pourquoi un alias `champion` ?** L'API demande toujours « le champion ». Pour changer de modèle, on
déplace l'alias, sans modifier le code. Pour revenir en arrière, on le remet (`deplacer_alias.py`).
L'API lit le champion au démarrage : il faut donc la redémarrer après un changement.

**Pourquoi charger le modèle une seule fois ?** Le charger à chaque requête rendrait l'API lente.

**Pourquoi valider les entrées ?** Une heure égale à 25 n'a pas de sens : l'API répond 422 au lieu de
donner un résultat faux.

## 5. Docker

**Image ou conteneur ?** L'image est un modèle figé ; le conteneur est une exécution de cette image.

**Pourquoi installer les bibliothèques avant de copier le code ?** Docker garde cette étape en cache :
si seul le code change, la reconstruction prend quelques secondes.

**Pourquoi `http://mlflow:5000` et pas `localhost` ?** Dans un conteneur, `localhost` est le conteneur
lui-même. Compose donne à chaque service un nom qui sert d'adresse.

**Pourquoi un service `entrainement` ?** Au premier démarrage, le Registry est vide et l'API n'aurait pas
de modèle. Ce service le remplit puis s'arrête : tout démarre en une commande.

## 6. CI/CD

**CI** : à chaque push, le code est installé, entraîné et testé automatiquement.
**CD** : depuis `develop`, l'image est publiée sur GHCR.

**Pourquoi `needs: tests` ?** Si un test échoue, aucune image n'est construite ni publiée.

**Pourquoi une limite de MAE dans `entrainer_ci.py` ?** Un code peut marcher et donner un mauvais modèle.
Au-dessus de 300 véhicules d'erreur, le pipeline s'arrête.

**GitHub Actions ou Jenkins ?** GitHub Actions est hébergé par GitHub, sans serveur à gérer. Jenkins tourne
chez nous : plus de contrôle, mais c'est à nous de l'installer et de le maintenir.

## 7. Kubernetes

**Pourquoi Kubernetes après Compose ?** Il garde 2 copies de l'API, remplace celle qui tombe et met à jour
sans coupure.

**Readiness ou liveness ?** Readiness : le Pod peut-il recevoir des requêtes ? Liveness : faut-il le
redémarrer ?
