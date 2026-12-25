# À lancer depuis la racine du projet :
#   docker build -f docker/Dockerfile -t trafic-api:1.0 .

# 1. Image de base : un Linux minimal avec Python 3.11
FROM python:3.11-slim

# 2. Dossier de travail dans l'image
WORKDIR /app

# 3. D'abord la liste des bibliothèques, puis leur installation.
#    Cette couche reste en cache tant que requirements.txt ne change pas.
COPY requirements.txt .
RUN pip install -r requirements.txt

# 4. Ensuite le code, et le modèle s'il a été exporté dans api/model
COPY api/ .

# 5. Par défaut : charger le modèle depuis le dossier model
ENV MODEL_URI=model

# 6. Port utilisé par l'API (information)
EXPOSE 8000

# 7. Commande de démarrage. 0.0.0.0 : joignable depuis l'extérieur du conteneur
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
