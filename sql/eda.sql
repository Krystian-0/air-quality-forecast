SELECT strftime('%m', a.timestamp), count(a.timestamp), ROUND(AVG(a.pm2_5), 2) AS avg_pm2_5 , MAX(a.pm2_5)

FROM air_quality a

WHERE strftime('%Y', a.timestamp) = '2026'

GROUP BY strftime('%m', a.timestamp)

ORDER BY avg_pm2_5 DESC;