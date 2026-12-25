# ===== Tester l'API DÉMARRÉE (uvicorn, Docker ou Kubernetes) =====
# Usage : python tests/test_api.py [adresse]
import sys

import requests

URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"

r = requests.get(URL + "/health", timeout=5)
print("GET  /health                  ->", r.status_code, r.json())

exemples = {
    "lundi 8 h           ": {"heure": 8, "jour": "lundi", "mois": 10},
    "lundi 8 h, férié    ": {"heure": 8, "jour": "lundi", "mois": 10, "ferie": True},
    "dimanche 3 h        ": {"heure": 3, "jour": "dimanche", "mois": 10},
    "heure = 25 (erreur) ": {"heure": 25, "jour": "lundi", "mois": 10},
}
for nom, moment in exemples.items():
    r = requests.post(URL + "/predict", json=moment, timeout=10)
    corps = r.json()
    print("POST /predict", nom, "->", r.status_code,
          corps if r.status_code == 200 else corps["detail"][0]["msg"])
