-- Pergunta: nas concessões e requerimentos de lavra de empresas, qual é a substância principal da área?
-- Substâncias com menos de 5 processos na fase ficam somadas em "outras".
-- Só empresas. Pessoa física e empresário individual ficam fora, sem quantidade (docs/regras.md §3).
WITH c AS (
    SELECT p.DSFaseProcesso AS fase, sig.SUBS AS subs, count(DISTINCT p.DSProcesso) AS n
    FROM p_tit p JOIN sig USING (DSProcesso)
    WHERE p.DSFaseProcesso IN ('Concessão de Lavra', 'Requerimento de Lavra')
      AND p.tipo_pessoa = 'J' AND NOT coalesce(p.empresario_individual, false)
    GROUP BY 1, 2
), g AS (
    SELECT fase, CASE WHEN n < 5 THEN 'outras (menos de 5 cada)' ELSE subs END AS grupo, n FROM c
)
SELECT fase, grupo AS substancia_principal_sigmine, sum(n)::INTEGER AS processos
FROM g
GROUP BY 1, 2
ORDER BY fase, grupo LIKE 'outras%', processos DESC, grupo;
