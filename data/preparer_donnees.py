# ===== 1. Importer la bibliothèque et décrire les traductions =====
import pandas as pd

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
METEO = {
    "Clear": "clair", "Clouds": "nuageux", "Rain": "pluie", "Drizzle": "bruine",
    "Snow": "neige", "Thunderstorm": "orage", "Squall": "orage",
    "Mist": "brume", "Haze": "brume", "Smoke": "brume", "Fog": "brouillard",
}

# ===== 2. Lire le fichier original de l'UCI =====
# keep_default_na=False : sinon pandas lit le texte « None » comme une valeur manquante
brut = pd.read_csv("data/Metro_Interstate_Traffic_Volume.csv.gz", keep_default_na=False)
date = pd.to_datetime(brut["date_time"])
print("Lignes au départ :", len(brut))

# ===== 3. Corriger les jours fériés =====
# Dans le fichier, un jour férié n'est indiqué qu'à minuit : on l'étend à ses 24 heures
jours_feries = set(date[brut["holiday"] != "None"].dt.date)
ferie = date.dt.date.isin(jours_feries).astype(int)

# ===== 4. Construire un tableau lisible, en français =====
df = pd.DataFrame({
    "date_heure": date,
    "heure": date.dt.hour,
    "jour": date.dt.dayofweek.map(lambda n: JOURS[n]),
    "mois": date.dt.month,
    "ferie": ferie,
    "temperature": (brut["temp"] - 273.15).round(1),   # kelvins -> degrés Celsius
    "pluie_mm": brut["rain_1h"],
    "nuages": brut["clouds_all"],
    "meteo": brut["weather_main"].map(METEO),
    "trafic": brut["traffic_volume"],                  # la valeur à prédire
})

# ===== 5. Nettoyer =====
df = df.drop_duplicates("date_heure")     # une même heure apparaît parfois plusieurs fois
df = df[df["temperature"] > -100]         # capteur en panne : 0 kelvin = -273 °C
df = df[df["pluie_mm"] < 100]             # une valeur impossible : 9831 mm en une heure
df = df.sort_values("date_heure")         # ordre du temps, utile pour le découpage

# ===== 6. Vérifier puis enregistrer =====
assert df.notna().all().all(), "Il reste des valeurs manquantes"
df.to_csv("data/trafic.csv", index=False)
print("Lignes après nettoyage :", len(df))
print("Période :", df["date_heure"].min(), "->", df["date_heure"].max())
