import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import requests

CITY = "Białystok"
LATITUDE = 53.1325
LONGITUDE = 23.1688

DB_PATH = Path("data/air_quality.db")
SCHEMA_PATH = Path("sql/schema.sql")

AIR_QUALITY_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

BASE_PARAMS = {
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "past_days": 1,
    "forecast_days": 1,
    "timezone": "Europe/Warsaw",
}

AIR_QUALITY_PARAMS = {
    **BASE_PARAMS,
    "hourly": "pm2_5,pm10",
}

WEATHER_PARAMS = {
    **BASE_PARAMS,
    "hourly": (
        "temperature_2m,relative_humidity_2m,wind_speed_10m,"
        "surface_pressure,precipitation,wind_direction_10m"
    ),
}


def fetch_json(url: str, params: dict) -> dict:
    """Wysyła zapytanie HTTP i zwraca odpowiedź jako słownik (JSON)."""
    response = requests.get(url, params=params, timeout=15)
    response.raise_for_status()
    return response.json()


def init_db(conn: sqlite3.Connection) -> None:
    """Czyta sql/schema.sql i tworzy puste tabele, jeśli jeszcze nie istnieją."""
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    conn.executescript(schema_sql)



def build_air_quality_rows(payload: dict, fetched_at: str) -> list[tuple]:
    hourly = payload["hourly"]
    rows = []

    for timestamp, pm2_5, pm10 in zip(
        hourly["time"],
        hourly["pm2_5"],
        hourly["pm10"],
        strict=True
    ):
        rows.append((timestamp, CITY, pm2_5, pm10, fetched_at))

    return rows



def build_weather_rows(payload: dict, fetched_at: str) -> list[tuple]:
    hourly = payload["hourly"]
    rows = []

    for timestamp, temperature_2m, relative_humidity_2m, wind_speed_10m, surface_pressure, precipitation, wind_direction_10m in zip(
        hourly["time"],
        hourly["temperature_2m"],
        hourly["relative_humidity_2m"],
        hourly["wind_speed_10m"],
        hourly["surface_pressure"],
        hourly["precipitation"],
        hourly["wind_direction_10m"],
        strict=True
    ):
        rows.append((timestamp, CITY, temperature_2m, relative_humidity_2m, wind_speed_10m, surface_pressure, precipitation, wind_direction_10m, fetched_at))

    return rows


def save_rows(
    conn: sqlite3.Connection,
    air_rows: list[tuple],
    weather_rows: list[tuple],
) -> None:
    air_sql = """
        INSERT OR REPLACE INTO air_quality (
            timestamp, city, pm2_5, pm10, fetched_at
        )
        VALUES (?, ?, ?, ?, ?)
    """
    conn.executemany(air_sql, air_rows)
    weather_sql = """
        INSERT OR REPLACE INTO weather (
            timestamp, city, temperature_2m, relative_humidity_2m,
            wind_speed_10m, surface_pressure, precipitation,
            wind_direction_10m, fetched_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    conn.executemany(weather_sql, weather_rows)

    conn.commit()


def main() -> None:
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    air_payload = fetch_json(AIR_QUALITY_URL, AIR_QUALITY_PARAMS)
    air_rows = build_air_quality_rows(air_payload, fetched_at)
    print("Liczba wierszy:", len(air_rows))
    print("Pierwsze 2 wiersze:", air_rows[:2])

    weather_payload = fetch_json(WEATHER_URL, WEATHER_PARAMS)
    weather_rows = build_weather_rows(weather_payload, fetched_at)
    print("Pogoda - liczba wierszy:", len(weather_rows))
    print("Pogoda - pierwsze 2 wiersze:", weather_rows[:2])

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        init_db(conn)
        save_rows(conn, air_rows, weather_rows)

    print(f"Zapisano do {DB_PATH} (air_quality: {len(air_rows)}, weather: {len(weather_rows)})")

if __name__ == "__main__":
    main()
