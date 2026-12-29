CREATE TABLE IF NOT EXISTS air_quality (
    timestamp TEXT NOT NULL,
    city TEXT NOT NULL,
    pm2_5 REAL CHECK (pm2_5 >= 0),
    pm10 REAL CHECK (pm10 >= 0),
    fetched_at TEXT NOT NULL,
    PRIMARY KEY (timestamp, city)
);

CREATE TABLE IF NOT EXISTS weather (
    timestamp TEXT NOT NULL,
    city TEXT NOT NULL,
    temperature_2m REAL CHECK (temperature_2m BETWEEN -60 AND 60),
    relative_humidity_2m REAL CHECK (relative_humidity_2m BETWEEN 0 AND 100),
    wind_speed_10m REAL CHECK (wind_speed_10m >= 0),
    surface_pressure REAL CHECK (surface_pressure BETWEEN 800 AND 1100),
    precipitation REAL CHECK (precipitation >= 0),
    wind_direction_10m REAL CHECK (wind_direction_10m BETWEEN 0 AND 360),
    fetched_at TEXT NOT NULL,
    PRIMARY KEY (timestamp, city)
);
/*
pm2_5 i pm10 to pyły zawieszone w powietrzu
*/