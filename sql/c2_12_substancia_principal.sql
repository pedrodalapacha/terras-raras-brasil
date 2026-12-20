-- Pergunta: terras raras são a substância principal da área ou aparecem como secundárias? (por fase)
-- Substância principal = campo SUBS do SIGMINE (uma por área). Processo sem polígono fica como "sem polígono".
-- Só duas linhas: por fase, o resto da conta com a planilha pública teria menos de 5 processos (docs/regras.md §3).
WITH s AS (
    SELECT DSProcesso, bool_or(subs_tr_no_sigmine) AS tr_principal
    FROM sig WHERE no_universo GROUP BY 1
), f AS (
    SELECT DSProcesso,
        CASE WHEN DSFaseProcesso = 'Autorização de Pesquisa' THEN DSFaseProcesso ELSE 'Demais fases' END AS fase
    FROM p
)
SELECT
    coalesce(f.fase, 'Total')                                  AS fase,
    count(*)                                                   AS processos,
    count(*) FILTER (WHERE s.tr_principal)                     AS tr_principal,
    count(*) FILTER (WHERE NOT s.tr_principal)                 AS tr_secundaria,
    count(*) FILTER (WHERE s.DSProcesso IS NULL)               AS sem_poligono,
    round(100.0 * count(*) FILTER (WHERE s.tr_principal) / count(*), 1) AS pct_tr_principal
FROM f LEFT JOIN s USING (DSProcesso)
GROUP BY ROLLUP (f.fase)
ORDER BY f.fase IS NULL, processos DESC, fase;  -- empate: ordem alfabética
