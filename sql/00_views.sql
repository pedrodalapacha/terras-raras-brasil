-- Visões sobre os Parquet gerados por src/01_tratamento.py (rodar a partir da raiz do repositório).
-- p  = 1 linha por processo ativo de terras raras (4.382)
-- pm = processo x município (um processo pode estar em vários municípios e UFs)
-- sig = polígonos do SIGMINE (só atributos; a geometria fica para a Fase 5)
CREATE OR REPLACE VIEW p   AS SELECT * FROM 'data/processed/processos_tr.parquet';
CREATE OR REPLACE VIEW pm  AS SELECT * FROM 'data/processed/processos_tr_municipio.parquet';
CREATE OR REPLACE VIEW sig AS SELECT * EXCLUDE (geometry) FROM 'data/processed/sigmine_tr.parquet';

-- UFs distintas de cada processo, sem repetição
CREATE OR REPLACE VIEW p_uf AS
SELECT DSProcesso, string_agg(DISTINCT SGUF, ' | ' ORDER BY SGUF) AS ufs FROM pm GROUP BY 1;

-- Cadastro da Receita Federal (CNPJ raiz dos titulares e das empresas sócias), gerado por src/04_receita_filtrar.py
CREATE OR REPLACE VIEW rf AS SELECT * FROM 'data/processed/receita_empresas.parquet';

-- Nome exibido do titular. Nunca identifica pessoa natural:
--  * pessoa física (CPF);
--  * empresário individual = natureza jurídica 2135 na Receita Federal (o nome da empresa é o nome da pessoa).
-- Se o nome no SCM não tem marcador de empresa (pode parecer nome de pessoa) e a Receita diz que é
-- sociedade, mostra a razão social da Receita (ex.: "... LTDA"), e não o nome do SCM.
CREATE OR REPLACE VIEW p_tit AS
WITH b AS (
    SELECT p.*,
        p.tipo_pessoa = 'J' AND rf.natureza_juridica = '2135' AS empresario_individual,
        p.tipo_pessoa = 'J' AND NOT regexp_matches(upper(p.titular),
            '(LTDA|S\.?/?A\.?$|S\.A|S/A|EIRELI|\bME\b|\bEPP\b|MINERA|COMPANHIA|CIA|EMPRESA|PARTICIPA|INDUSTRI|COMERCIO|COOPERATIVA|GEOLOG|RESOURCES|MINERAL|METAL|BRASIL|BRAZIL|ASSOCIA|INSTITUTO|UNIVERSIDADE|PREFEITURA|MUNICIPIO|FUNDA|SERVI|HOLDING|GROUP|INC|CORP|LIMITED)'
        ) AS nome_scm_sem_marcador,
        rf.razao_social AS razao_social_rf
    FROM p LEFT JOIN rf ON rf.cnpj_basico = p.cnpj_raiz
)
SELECT * EXCLUDE (razao_social_rf),
    CASE WHEN tipo_pessoa = 'F'       THEN 'Pessoa física (não identificada)'
         WHEN empresario_individual   THEN 'Empresário individual (não identificado)'
         WHEN nome_scm_sem_marcador   THEN razao_social_rf
         ELSE titular END                                   AS titular_exibicao,
    CASE WHEN tipo_pessoa = 'F' OR empresario_individual THEN NULL ELSE cnpj END AS cnpj_exibicao
FROM b;
