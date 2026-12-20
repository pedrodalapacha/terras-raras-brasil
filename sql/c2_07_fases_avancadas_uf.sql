-- Pergunta: onde estão os processos de empresas que passaram da pesquisa (requerimento de lavra, direito de requerer a lavra e concessão)?
-- Só empresas. Pessoa física e empresário individual ficam fora, sem quantidade (docs/regras.md §3).
SELECT
    pm.SGUF AS uf,
    count(DISTINCT DSProcesso) FILTER (WHERE t.DSFaseProcesso = 'Direito de Requerer a Lavra') AS direito_requerer_lavra,
    count(DISTINCT DSProcesso) FILTER (WHERE t.DSFaseProcesso = 'Requerimento de Lavra')       AS requerimento_lavra,
    count(DISTINCT DSProcesso) FILTER (WHERE t.DSFaseProcesso = 'Concessão de Lavra')          AS concessao_lavra,
    count(DISTINCT DSProcesso)                                                                AS total
FROM pm JOIN p_tit t USING (DSProcesso)
WHERE t.DSFaseProcesso IN ('Direito de Requerer a Lavra', 'Requerimento de Lavra', 'Concessão de Lavra')
  AND t.tipo_pessoa = 'J' AND NOT coalesce(t.empresario_individual, false)
GROUP BY 1
ORDER BY total DESC, uf;  -- empate: ordem alfabética, para o resultado não variar entre execuções
