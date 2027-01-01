WITH features AS (
    SELECT
        a.timestamp,
        a.city,
        a.pm2_5,
        a.pm10,
        w.temperature_2m,
        w.relative_humidity_2m,
        w.wind_speed_10m,
        w.surface_pressure,
        w.precipitation,
        w.wind_direction_10m,
        CAST(strftime('%H', a.timestamp) AS INTEGER) AS hour_of_day,
        CAST(strftime('%m', a.timestamp) AS INTEGER) AS month_of_year,
        LAG(a.pm2_5, 1) OVER (
            PARTITION BY a.city
            ORDER BY a.timestamp
        ) AS pm2_5_lag_1h,
        LAG(a.pm2_5, 24) OVER (
            PARTITION BY a.city
            ORDER BY a.timestamp
        ) AS pm2_5_lag_24h,
        AVG(a.pm2_5) OVER (
            PARTITION BY a.city
            ORDER BY a.timestamp
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS pm2_5_roll_mean_3h,
        AVG(a.pm2_5) OVER (
            PARTITION BY a.city
            ORDER BY a.timestamp
            ROWS BETWEEN 23 PRECEDING AND CURRENT ROW
        ) AS pm2_5_roll_mean_24h,        
        LEAD(a.pm2_5, 1) OVER (
            PARTITION BY a.city
            ORDER BY a.timestamp
        ) AS target_pm2_5_1h,
        LEAD(a.pm2_5, 24) OVER (
            PARTITION BY a.city
            ORDER BY a.timestamp
        ) AS target_pm2_5_24h        
    FROM air_quality AS a
    JOIN weather AS w
        ON a.timestamp = w.timestamp
       AND a.city = w.city
)
SELECT *
FROM features
WHERE pm2_5_lag_24h IS NOT NULL
  AND target_pm2_5_24h IS NOT NULL
ORDER BY timestamp;
