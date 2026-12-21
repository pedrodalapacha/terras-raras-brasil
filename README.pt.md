# Muita área, pouca mina: quem controla as terras raras do Brasil e em que fase estão?

🇬🇧 [English version](README.en.md)

Terras raras são 17 elementos químicos. Alguns deles são usados nos ímãs de motores de carros elétricos e de turbinas eólicas. Este projeto de portfólio usa dados públicos para mostrar o que existe no Brasil hoje.

## A pergunta

Quem controla as áreas de terras raras no Brasil, em que fase estão e quantas coincidem com territórios protegidos?

## A resposta

Quase tudo está no começo: dos 4.382 processos ativos na Agência Nacional de Mineração (ANM), 80,3% têm autorização de pesquisa e só 28 são concessões de lavra. Na maior parte dos processos de empresas (70,4%), não foi possível saber quem é a controladora; pelo menos 27,7% têm controladora estrangeira confirmada. E 382 processos (8,7%) coincidem com algum território protegido, o que não prova ilegalidade nem dano.

![Página inicial do painel](powerbi/painel/prints/01_inicio.png)

## Cinco achados

1. **Há 4.382 processos ativos de terras raras, e 82% deles foram abertos entre 2023 e 2026.** Processo é um pedido ou um título na ANM, não uma mina. [Capítulo 2](docs/resultados_cap2.md)
2. **Só 28 processos (0,6%) são concessões de lavra,** a fase que permite extrair. Concessão também não é prova de produção. [Capítulo 2](docs/resultados_cap2.md)
3. **O controle é desconhecido em 70,4% dos 3.832 processos de pessoa jurídica.** Esse grupo não é brasileiro nem estrangeiro: não se sabe. Por isso, os 27,7% com controladora estrangeira confirmada são um piso. [Capítulo 4](docs/resultados_cap4.md)
4. **382 processos (8,7%) coincidem com algum território protegido.** Desses, 210 coincidem só com Área de Proteção Ambiental (APA), que costuma incluir cidades e terras privadas. Nenhuma das 26 concessões com polígono coincide; as outras 2 não têm polígono, e sobre elas não se sabe. [Capítulo 5](docs/resultados_cap5.md)
5. **A exportação de compostos de terras raras caiu de 679 t para 455 t, e o destino principal mudou.** De janeiro a novembro de 2025, 99,8% do peso foi para a China; no mesmo período de 2026, 92,6% foi para os Estados Unidos. A mudança se apoia quase toda em um único mês, novembro de 2026. [Capítulo 7](docs/resultados_cap7.md)

Cortes dos dados: processos em 15/12/2026, polígonos em 14/12/2026 e comércio exterior até novembro de 2026.

## O painel

São dez páginas em Power BI, uma pergunta por página.

| | |
|---|---|
| ![Brasil no mundo](powerbi/painel/prints/02_mundo.png) | ![Fases](powerbi/painel/prints/03_fases.png) |
| ![Tempo](powerbi/painel/prints/04_tempo.png) | ![Controle](powerbi/painel/prints/05_controle.png) |
| ![Onde](powerbi/painel/prints/06_onde.png) | ![Territórios](powerbi/painel/prints/07_territorios.png) |
| ![Mercado](powerbi/painel/prints/08_mercado.png) | ![Conclusão](powerbi/painel/prints/09_conclusao.png) |
| ![Método](powerbi/painel/prints/10_metodo.png) | |

## Como foi feito

- **Fontes públicas:** ANM (processos e polígonos), Receita Federal (CNPJ), Funai, Ministério do Meio Ambiente, Incra e IBGE (territórios e biomas), Comex Stat (comércio exterior) e USGS (reservas e produção no mundo). As controladoras vêm de documentos das próprias empresas, com fonte e data por linha.
- **Python:** tratamento dos arquivos, análise do tempo em cada fase e cruzamento de mapas.
- **SQL (DuckDB):** contagens por fase, ano, estado e titular.
- **Excel:** 26 números principais refeitos com fórmulas; os 26 bateram.
- **Power BI:** modelo com 25 tabelas e 77 medidas, e o painel de dez páginas.
- **Uso de IA:** os scripts, as consultas e os textos foram feitos com o Claude, um assistente de IA. O autor definiu as perguntas, aprovou as regras e cada etapa e fez as conferências indicadas como dele. Os erros encontrados e corrigidos estão no [diário](docs/diario.md).

## Resultados por capítulo

1. [Da mina ao ímã](docs/resultados_cap1.md)
2. [Muita área, pouca mina](docs/resultados_cap2.md)
3. [Tempo parado](docs/resultados_cap3.md)
4. [Quem controla](docs/resultados_cap4.md)
5. [Territórios e biomas](docs/resultados_cap5.md)
6. [Limites e próximos passos](docs/resultados_cap6.md)
7. [Brasil no mundo, mercado e onde (extensão)](docs/resultados_cap7.md)

## Estrutura de pastas

```text
src/              scripts Python, numerados pela fase do projeto
sql/              consultas SQL
sql/resultados/   tabelas de resultado, em CSV
docs/             capítulos, regras, dicionário de dados e diário
powerbi/          projeto do Power BI (.pbip), fundos e mapas do painel
data/             dados brutos e tratados (fora do repositório)
```

A planilha de conferência e o arquivo `.pbix` ficam fora do repositório e serão publicados como Release.

## Como reproduzir

É preciso ter Python (o projeto usou a versão 3.14) e, para a planilha, Windows com Excel.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

1. Baixe os arquivos listados em [docs/dicionario_dados.md](docs/dicionario_dados.md) e coloque em `data/raw/`.
2. Rode da raiz do projeto, nesta ordem:

```bash
python src/04_baixar_receita.py        # só na primeira vez
python src/01_tratamento.py
python src/04_receita_filtrar.py
python src/02_consultas.py
python src/03_eventos_classificacao.py
python src/03_tempo_parado.py
python src/03_alvara_vencido.py
python src/04_comex.py
python src/04_controladoras.py
python src/05_territorios.py
python src/05_mapas.py
python src/06_excel.py                 # precisa do Excel
python src/07_brasil_mundo_mercado.py
python src/07_regioes.py
python src/07_totais_painel.py
python src/07_onde.py
python src/07_powerbi.py
python src/99_privacidade.py
python src/00_conferencia.py           # confere as contagens de referência
```

3. Para o painel, siga [docs/powerbi_modelo.md](docs/powerbi_modelo.md).

A ANM atualiza as bases. Com arquivos mais novos, as contagens mudam e o último script avisa a diferença. As regras de contagem estão em [docs/regras.md](docs/regras.md).

## Limitações

- **Processo não é mina, e concessão não é produção.** A terra rara também pode ser uma substância secundária do processo.
- **Coincidir com um território é posição no mapa.** Não prova ilegalidade nem dano.
- **CNPJ não é grupo econômico.** A mesma controladora pode ter vários CNPJs, e só 56 das 432 empresas foram pesquisadas. A pesquisa priorizou as que têm concessão ou pedido de lavra e as que têm mais processos.
- **As coincidências são um mínimo.** A base de quilombos vai só até 21/03/2024, a de terras indígenas está incompleta e 6 processos não têm polígono.
- **O código de exportação é genérico** ("outros compostos"). Ele não identifica a empresa, e o peso é o do produto, não o das terras raras contidas nele.

A lista completa está no [capítulo 6](docs/resultados_cap6.md).

## Privacidade

Nenhum nome, CPF ou número de processo de pessoa física é publicado: só totais. Grupos pequenos são somados para ninguém ser identificado. O script `src/99_privacidade.py` procura esses dados nos arquivos publicados.

## Referência

A Repórter Brasil publicou em 2026 um [levantamento semelhante](https://reporterbrasil.org.br/2026/08/mineradoras-estrangeiras-detem-4-a-cada-10-projetos-terras-raras-no-brasil/), com outro método e outro recorte. Este projeto não se apresenta como inédito: a contribuição é o método aberto, que qualquer pessoa pode refazer.

## Licença

O código e os arquivos deste repositório estão sob a licença MIT (arquivo `LICENSE`). Os dados originais vêm de fontes públicas e seguem as condições de cada fonte (veja `docs/dicionario_dados.md`).

## Autor

Pedro Christo · [LinkedIn](https://www.linkedin.com/in/pedro-christo-reis-9001b62b4/) · [GitHub](https://github.com/pedrodalapacha)
