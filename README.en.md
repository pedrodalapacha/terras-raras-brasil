# Lots of claims, few mines: who controls Brazil's rare earths, and at what stage?

🇧🇷 [Versão em português](README.pt.md)

Rare earths are 17 chemical elements. Some of them are used in the magnets of electric car motors and wind turbines. This portfolio project uses public data to show what exists in Brazil today.

## The question

Who controls rare earth areas in Brazil, what stage are they at, and how many coincide with protected territories?

## The answer

Almost everything is at an early stage: of the 4,382 active processes at Brazil's National Mining Agency (ANM), 80.3% hold an exploration permit and only 28 are mining concessions. For most company-held processes (70.4%), the controlling company could not be identified; at least 27.7% have a confirmed foreign parent. And 382 processes (8.7%) coincide with a protected territory, which is not evidence of illegality or damage.

![Dashboard home page](powerbi/painel/prints/01_inicio.png)

## Five findings

1. **There are 4,382 active rare earth processes, and 82% of them were filed between 2023 and 2026.** A process is an application or a title registered with ANM, not a mine. [Chapter 2](docs/resultados_cap2.md)
2. **Only 28 processes (0.6%) are mining concessions,** the stage that allows extraction. A concession is not proof of production either. [Chapter 2](docs/resultados_cap2.md)
3. **Control is unknown for 70.4% of the 3,832 processes held by companies.** This group is neither Brazilian nor foreign: it is simply not known. That is why the 27.7% with a confirmed foreign parent is a floor. [Chapter 4](docs/resultados_cap4.md)
4. **382 processes (8.7%) coincide with a protected territory.** Of these, 210 coincide only with an Environmental Protection Area (APA), a category that often includes towns and private land. None of the 26 concessions with a mapped boundary coincides; the other 2 have no mapped boundary, so nothing can be said about them. [Chapter 5](docs/resultados_cap5.md)
5. **Exports of rare earth compounds fell from 679 t to 455 t, and the main destination changed.** From January to November 2025, 99.8% of the weight went to China; in the same period of 2026, 92.6% went to the United States. The change rests almost entirely on a single month, November 2026. [Chapter 7](docs/resultados_cap7.md)

Data cut-offs: processes on 15 December 2026, boundaries on 14 December 2026, foreign trade up to November 2026. The chapters are in Portuguese.

## The dashboard

Ten Power BI pages, one question per page (in Portuguese).

| | |
|---|---|
| ![Brazil in the world](powerbi/painel/prints/02_mundo.png) | ![Stages](powerbi/painel/prints/03_fases.png) |
| ![Time](powerbi/painel/prints/04_tempo.png) | ![Control](powerbi/painel/prints/05_controle.png) |
| ![Where](powerbi/painel/prints/06_onde.png) | ![Territories](powerbi/painel/prints/07_territorios.png) |
| ![Market](powerbi/painel/prints/08_mercado.png) | ![Conclusion](powerbi/painel/prints/09_conclusao.png) |
| ![Method](powerbi/painel/prints/10_metodo.png) | |

## How it was done

- **Public sources:** ANM (processes and boundaries), the federal tax authority (company registry), Funai, the Ministry of the Environment, Incra and IBGE (territories and biomes), Comex Stat (foreign trade) and USGS (world reserves and production). Parent companies come from the companies' own documents, with source and date for each row.
- **Python:** data processing, analysis of the time spent at each stage, and map overlays.
- **SQL (DuckDB):** counts by stage, year, state and holder.
- **Excel:** 26 key figures recalculated with formulas; all 26 matched.
- **Power BI:** a model with 25 tables and 77 measures, and the ten-page dashboard.
- **Use of AI:** the scripts, queries and texts were produced with Claude, an AI assistant. The author set the questions, approved the rules and each step, and carried out the checks credited to the author in the docs. Errors found and fixed are recorded in the [project log](docs/diario.md).

## Results by chapter (in Portuguese)

1. [From mine to magnet](docs/resultados_cap1.md)
2. [Lots of claims, few mines](docs/resultados_cap2.md)
3. [Time standing still](docs/resultados_cap3.md)
4. [Who is in control](docs/resultados_cap4.md)
5. [Territories and biomes](docs/resultados_cap5.md)
6. [Limitations and next steps](docs/resultados_cap6.md)
7. [Brazil in the world, market and location (extension)](docs/resultados_cap7.md)

## Folder structure

```text
src/              Python scripts, numbered by project phase
sql/              SQL queries
sql/resultados/   result tables, as CSV
docs/             chapters, rules, data dictionary and project log
powerbi/          Power BI project (.pbip), dashboard backgrounds and maps
data/             raw and processed data (not in the repository)
```

The checking spreadsheet and the `.pbix` file are kept out of the repository and will be published as a Release.

## How to reproduce

You need Python (the project used version 3.14) and, for the spreadsheet, Windows with Excel.

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

1. Download the files listed in [docs/dicionario_dados.md](docs/dicionario_dados.md) and put them in `data/raw/`.
2. Run from the project root, in this order:

```bash
python src/04_baixar_receita.py        # first time only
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
python src/06_excel.py                 # needs Excel
python src/07_brasil_mundo_mercado.py
python src/07_regioes.py
python src/07_totais_painel.py
python src/07_onde.py
python src/07_powerbi.py
python src/99_privacidade.py
python src/00_conferencia.py           # checks the reference counts
```

3. For the dashboard, follow [docs/powerbi_modelo.md](docs/powerbi_modelo.md).

ANM updates its databases. With newer files the counts will change, and the last script reports the difference. The counting rules are in [docs/regras.md](docs/regras.md).

## Limitations

- **A process is not a mine, and a concession is not production.** Rare earths may also be a secondary substance in the process.
- **Coinciding with a territory is a position on the map.** It is not evidence of illegality or damage.
- **A company registration number (CNPJ) is not an economic group.** One parent may have several, and only 56 of the 432 companies were researched. Priority went to those with a mining concession or concession request and those with the most processes.
- **The coincidences are a minimum.** The quilombo (Afro-Brazilian traditional community) data stops at 21 March 2024, the Indigenous land data is incomplete, and 6 processes have no mapped boundary.
- **The export code is generic** ("other compounds"). It does not identify the company, and the weight is that of the product, not of the rare earths it contains.

The full list is in [chapter 6](docs/resultados_cap6.md).

## Privacy

No name, personal tax number or process number of any individual is published: only totals. Small groups are merged so that nobody can be identified. The script `src/99_privacidade.py` looks for this data in the published files.

## Reference

The news outlet Repórter Brasil published a [similar survey](https://reporterbrasil.org.br/2026/08/mineradoras-estrangeiras-detem-4-a-cada-10-projetos-terras-raras-no-brasil/) in 2026, with a different method and scope. This project does not claim to be the first: its contribution is an open method that anyone can repeat.

## License

The code and files in this repository are under the MIT license (file `LICENSE`). The original data come from public sources and follow each source's terms (see `docs/dicionario_dados.md`).

## Author

Pedro Christo · [LinkedIn](https://www.linkedin.com/in/pedro-christo-reis-9001b62b4/) · [GitHub](https://github.com/pedrodalapacha)
