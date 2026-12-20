-- Pergunta: em quais UFs estão os processos publicados um a um? Conta processos DISTINTOS que tocam cada UF.
-- p_det e pm_det = só os 3.767 processos publicados um a um (criadas em src/02_consultas.py).
-- Um processo em duas UFs conta nas duas: a soma da coluna passa de 3.767 e NÃO é o total.
-- MA, PA e SE ficam juntos: sozinhos, deixariam aparecer grupos de menos de 5 processos.
WITH t AS (
    SELECT DSProcesso,
        CASE WHEN SGUF IN ('MA', 'PA', 'SE') THEN 'outros estados (MA, PA, SE)' ELSE SGUF END AS uf
    FROM pm_det JOIN p_det USING (DSProcesso)
)
SELECT
    uf,
    count(DISTINCT DSProcesso)                                              AS processos_na_uf,
    round(100.0 * count(DISTINCT DSProcesso) / (SELECT count(*) FROM p_det), 1) AS pct_dos_processos
FROM t
GROUP BY 1
ORDER BY uf LIKE 'outros%', processos_na_uf DESC, uf;  -- "outros" por último; empate: ordem alfabética
