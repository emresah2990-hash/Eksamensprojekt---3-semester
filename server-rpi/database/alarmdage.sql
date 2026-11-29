-- Dage hvor temperaturen har været uden for 2 til 8 grader.
SELECT date(tidspunkt) AS dag,
       count(*) AS antal,
       min(temperatur) AS laveste,
       max(temperatur) AS højeste,
       round(avg(temperatur), 1) AS gennemsnit
FROM målinger
GROUP BY dag
HAVING min(temperatur) < 2 OR max(temperatur) > 8
ORDER BY dag;
