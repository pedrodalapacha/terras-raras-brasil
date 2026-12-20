-- Pergunta: os processos estão com empresas ou com pessoas físicas? (processos e número de titulares distintos)
SELECT
    CASE tipo_pessoa WHEN 'J' THEN 'Pessoa jurídica' ELSE 'Pessoa física' END AS tipo,
    count(*)                                            AS processos,
    round(100.0 * count(*) / sum(count(*)) OVER (), 1)  AS pct_processos,
    count(DISTINCT IDPessoa)                            AS titulares_distintos
FROM p
GROUP BY 1
ORDER BY processos DESC;
