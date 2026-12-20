-- Pergunta: quando os processos foram abertos? (ano de protocolo; anos antes de 2020 agrupados)
-- 2015 a 2019 ficam juntos: em um desses anos havia menos de 5 processos de pessoa física.
WITH a AS (
    SELECT ano_protocolo,
        CASE WHEN ano_protocolo < 2015 THEN 'até 2014'
             WHEN ano_protocolo < 2020 THEN '2015 a 2019'
             ELSE ano_protocolo::VARCHAR END AS ano
    FROM p
)
SELECT
    ano,
    count(*)                                                                      AS processos,
    round(100.0 * count(*) / sum(count(*)) OVER (), 1)                            AS pct,
    round(100.0 * sum(count(*)) OVER (ORDER BY min(ano_protocolo)) / sum(count(*)) OVER (), 1) AS pct_acumulado
FROM a
GROUP BY 1
ORDER BY min(ano_protocolo);
