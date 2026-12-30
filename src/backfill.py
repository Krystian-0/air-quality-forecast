import sqlite3
from datetime import datetime, timezone

from src.ingest import (
    AIR_QUALITY_URL,
    DB_PATH,
    LATITUDE,
    LONGITUDE,
    build_air_quality_rows,
    build_weather_rows,
    fetch_json,
    init_db,
    save_rows,
)

START_DATE = "2026-01-01"
END_DATE = "2026-12-29"
WEATHER_ARCHIVE_URL = "https://archive-api.open-meteo.com/v1/archive"

BASE_ARCHIVE_PARAMS = {
    "latitude": LATITUDE,
    "longitude": LONGITUDE,
    "start_date": START_DATE,
    "end_date": END_DATE,
    "timezone": "Europe/Warsaw",
}

AIR_PARAMS = {
    **BASE_ARCHIVE_PARAMS,
    "hourly": "pm2_5,pm10",
}


WEATHER_PARAMS = {
    **BASE_ARCHIVE_PARAMS,
    "hourly": "temperature_2m,relative_humidity_2m,wind_speed_10m,surface_pressure,precipitation,wind_direction_10m",
}


def main() -> None:
    fetched_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

    print(f"Pobieram dane za okres {START_DATE} -> {END_DATE}...")
    air_payload = fetch_json(AIR_QUALITY_URL, AIR_PARAMS)
    air_rows = build_air_quality_rows(air_payload, fetched_at)

    weather_payload = fetch_json(WEATHER_ARCHIVE_URL, WEATHER_PARAMS)
    weather_rows = build_weather_rows(weather_payload, fetched_at)

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        init_db(conn)
        save_rows(conn, air_rows, weather_rows)

    print(
        f"Gotowe! Zapisano do {DB_PATH} "
        f"(air_quality: {len(air_rows)}, weather: {len(weather_rows)})"
    )


if __name__ == "__main__":
    main()
