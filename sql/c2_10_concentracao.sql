-- Pergunta: quão concentrada é a titularidade? (empresas por faixa de quantidade de processos)
-- A menor faixa vai de 1 a 5: separada em duas, deixaria aparecer grupos de menos de 5 processos (docs/regras.md §3).
WITH t AS (SELECT cnpj, count(*) AS n FROM p WHERE tipo_pessoa = 'J' GROUP BY 1)
SELECT
    CASE WHEN n <= 5 THEN '1 a 5' WHEN n <= 20 THEN '6 a 20'
         WHEN n <= 50 THEN '21 a 50' ELSE 'mais de 50' END AS faixa_processos,
    count(*)                                               AS empresas,
    sum(n)::INTEGER                                        AS processos,
    round(100.0 * sum(n) / (SELECT count(*) FROM p), 1)    AS pct_do_total
FROM t
GROUP BY 1
ORDER BY min(n);
