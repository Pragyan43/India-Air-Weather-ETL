import logging
import time

import requests

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

CITIES = {
    "Bhubaneswar": (20.2961, 85.8245),
    "Delhi": (28.6139, 77.2090),
    "Mumbai": (19.0760, 72.8777),
    "Kolkata": (22.5726, 88.3639),
    "Bengaluru": (12.9716, 77.5946),
}

WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
AIR_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def _get(url, params, retries=3):
    for attempt in range(retries):
        try:
            r = requests.get(url, params=params, timeout=30)
            r.raise_for_status()
            return r.json()
        except requests.RequestException as e:
            logging.warning("Attempt %s failed: %s", attempt + 1, e)
            time.sleep(2 ** attempt)
    raise RuntimeError(f"API failed after {retries} tries: {url}")


def fetch_city(city, lat, lon, past_days=7):
    base = {"latitude": lat, "longitude": lon,
            "past_days": past_days, "timezone": "Asia/Kolkata"}
    weather = _get(WEATHER_URL, {**base,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m"})
    air = _get(AIR_URL, {**base, "hourly": "pm10,pm2_5,us_aqi"})
    logging.info("Fetched %s", city)
    return city, weather["hourly"], air["hourly"]


def extract_all(past_days=7):
    return [fetch_city(c, lat, lon, past_days) for c, (lat, lon) in CITIES.items()]


if __name__ == "__main__":
    data = extract_all()
    city, weather, air = data[0]
    print(city, len(weather["time"]), "hourly rows")
    print(list(weather.keys()), list(air.keys()))