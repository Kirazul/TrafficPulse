# ===== Envoyer 20 requêtes à l'API et afficher les réponses =====
# Usage : python k8s/client_k8s.py http://127.0.0.1:<port>
import sys

import requests

url = sys.argv[1]
for heure in range(20):
    # chaque requests.post ouvre une nouvelle connexion : le Service peut changer de Pod
    r = requests.post(url + "/predict", timeout=10,
                      json={"heure": heure, "jour": "lundi", "mois": 10})
    print(heure, "h ->", r.status_code, r.json())
