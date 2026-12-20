-- Pergunta: em que fase estão os processos? (quantidade sempre junto do percentual)
-- Fases pequenas somadas, para não expor pessoa física por subtração. A concessão de lavra é exceção declarada (docs/regras.md §3).
SELECT
    CASE WHEN DSFaseProcesso IN ('Requerimento de Pesquisa', 'Disponibilidade')
              THEN 'Requerimento de Pesquisa e Disponibilidade'
         WHEN DSFaseProcesso IN ('Requerimento de Lavra', 'Apto para Disponibilidade')
              THEN 'Requerimento de Lavra e Apto para Disponibilidade'
         WHEN DSFaseProcesso IN ('Autorização de Pesquisa', 'Direito de Requerer a Lavra', 'Concessão de Lavra')
              THEN DSFaseProcesso
         ELSE 'Outras fases' END                          AS fase,
    count(*)                                              AS processos,
    round(100.0 * count(*) / sum(count(*)) OVER (), 1)    AS pct_processos,
    round(sum(QTAreaHA) / 1e3, 0)                         AS area_requerida_mil_ha
FROM p
GROUP BY 1
ORDER BY processos DESC, fase;  -- empate: ordem alfabética
