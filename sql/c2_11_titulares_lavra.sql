-- Pergunta: quem detém os processos em fase de lavra (requerimento de lavra e concessão)? Nos requerimentos, só empresas. Nas concessões, o empresário individual aparece sem nome e sem a UF.
SELECT
    DSFaseProcesso                    AS fase,
    titular_exibicao                  AS titular,
    count(DISTINCT DSProcesso)        AS processos,
    CASE WHEN titular_exibicao IN ('Pessoa física (não identificada)', 'Empresário individual (não identificado)') THEN 'omitida'
         ELSE string_agg(DISTINCT u.SGUF, ' | ' ORDER BY u.SGUF) END AS ufs
FROM p_tit JOIN pm u USING (DSProcesso)
WHERE DSFaseProcesso = 'Concessão de Lavra'
   OR (DSFaseProcesso = 'Requerimento de Lavra' AND tipo_pessoa = 'J' AND NOT coalesce(empresario_individual, false))
GROUP BY 1, 2
ORDER BY fase, processos DESC, titular;
