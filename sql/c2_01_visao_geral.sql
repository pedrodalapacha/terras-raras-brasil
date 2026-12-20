-- Pergunta: quantos processos ativos de terras raras existem, quanta área requerem e quantos se espalham por mais de uma UF ou município?
-- Área = soma de QTAreaHA do SCM; áreas de processos diferentes podem se sobrepor, então é "área requerida", não território ocupado.
SELECT
    (SELECT count(DISTINCT DSProcesso) FROM p)                                   AS processos,
    round((SELECT sum(QTAreaHA) FROM p) / 1e6, 2)                               AS area_requerida_milhoes_ha,
    (SELECT count(*) FROM (SELECT DSProcesso FROM pm GROUP BY 1 HAVING count(DISTINCT SGUF) > 1))        AS processos_em_mais_de_uma_uf,
    (SELECT count(*) FROM (SELECT DSProcesso FROM pm GROUP BY 1 HAVING count(DISTINCT IDMunicipio) > 1)) AS processos_em_mais_de_um_municipio,
    (SELECT count(DISTINCT SGUF) FROM pm)                                        AS ufs_com_processo,
    (SELECT count(DISTINCT IDMunicipio) FROM pm)                                 AS municipios_com_processo;
