-- Pergunta: quais combinações de UFs aparecem nos processos que cruzam divisa, entre os publicados um a um?
-- Combinações com menos de 5 processos ficam somadas em uma linha.
WITH c AS (
    SELECT ufs AS combinacao, count(*) AS n FROM p_det WHERE ufs LIKE '%|%' GROUP BY 1
), g AS (
    SELECT CASE WHEN n < 5 THEN 'outras combinações (menos de 5 cada)' ELSE combinacao END AS grupo, n FROM c
)
SELECT grupo AS ufs, sum(n)::INTEGER AS processos
FROM g
GROUP BY 1
ORDER BY grupo LIKE 'outras%', processos DESC, grupo;
