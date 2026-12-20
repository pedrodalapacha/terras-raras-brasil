-- Pergunta: quais tipos de evento aparecem nos 5.977 processos de terras raras do capítulo 3 (ativos e inativos), quantas vezes, em quantos processos de cada situação e em que período?
-- (Só código, descrição, contagens e datas; o campo de observação do evento não é lido porque pode conter nomes de pessoas.)
-- u3 = universo do capítulo 3, criado por registrar_universo_cap3() em src/comum.py
SELECT e.IDEvento::INTEGER                                        AS codigo,
       ev.DSEvento                                                AS descricao,
       count(*)                                                   AS ocorrencias,
       count(DISTINCT e.DSProcesso)                               AS processos,
       count(DISTINCT e.DSProcesso) FILTER (WHERE u3.BTAtivo = 'S') AS processos_ativos,
       count(DISTINCT e.DSProcesso) FILTER (WHERE u3.BTAtivo = 'N') AS processos_inativos,
       min(e.DTEvento)::DATE                                      AS primeira,
       max(e.DTEvento)::DATE                                      AS ultima
FROM 'data/processed/scm/ProcessoEvento.parquet' e
JOIN u3 USING (DSProcesso)
LEFT JOIN 'data/processed/scm/Evento.parquet' ev USING (IDEvento)
GROUP BY ALL
ORDER BY ocorrencias DESC, codigo;
