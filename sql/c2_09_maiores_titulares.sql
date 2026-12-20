-- Pergunta: quais empresas (CNPJ) detêm mais processos e que parte do total somam? (top 20)
-- CNPJ não é grupo econômico: empresas do mesmo grupo aparecem separadas (Fase 4 trata isso).
WITH t AS (
    SELECT titular_exibicao AS titular, cnpj_exibicao AS cnpj, count(*) AS processos,
           string_agg(DISTINCT u.SGUF, ' | ' ORDER BY u.SGUF) AS ufs
    FROM p_tit JOIN pm u USING (DSProcesso)
    WHERE tipo_pessoa = 'J'
    GROUP BY cnpj, 1, 2
),
t2 AS (  -- recontagem sem a duplicação causada pelo join com municípios
    SELECT cnpj AS c, count(*) AS processos FROM p WHERE tipo_pessoa = 'J' GROUP BY 1
)
SELECT
    row_number() OVER (ORDER BY t2.processos DESC, titular) AS posicao,
    titular, t.cnpj, t2.processos,
    round(100.0 * t2.processos / (SELECT count(*) FROM p), 1)                                      AS pct_do_total,
    round(100.0 * sum(t2.processos) OVER (ORDER BY t2.processos DESC, titular) / (SELECT count(*) FROM p), 1) AS pct_acumulado,
    ufs
FROM t JOIN t2 ON t.cnpj = t2.c
ORDER BY posicao
LIMIT 20;
