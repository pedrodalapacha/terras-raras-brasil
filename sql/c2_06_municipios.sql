-- Pergunta: quais municípios concentram mais processos? (processos distintos, entre os publicados um a um; top 20)
-- Um processo em vários municípios conta em cada um deles.
SELECT
    NMMunicipio                                    AS municipio,
    SGUF                                           AS uf,
    count(DISTINCT DSProcesso)                     AS processos,
    round(100.0 * count(DISTINCT DSProcesso) / (SELECT count(*) FROM p_det), 1) AS pct_dos_processos
FROM pm_det
GROUP BY 1, 2
ORDER BY processos DESC, municipio
LIMIT 20;
