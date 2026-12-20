# Conferência dos números do painel

Cada número das páginas foi comparado com a medida do modelo (consulta no Power BI Desktop) ou com o CSV do capítulo, em 20/12/2026. **Um número diverge e três textos precisam de ajuste.**

## O que precisa mudar

| Página | No desenho | Certo | Por quê |
|---|---|---|---|
| Onde | 7.911.862 ha (publicada) + 1.249.386 ha (protegida) | **6.662.476 ha** (detalhados) + 1.249.386 ha (protegidos) = 7.911.862 ha | O 7.911.862 já é o total dos 4.382. O erro veio do texto do `resultados_cap7.md`, já corrigido; o dado estava certo |
| Tempo | "pode chegar a 91; 2,0%" | 69 = 2,0%; 91 = **2,6%** dos 3.517 | O percentual é do 69, não do 91 |
| Territórios | "1.049 (23,9%) até 5 km" | "coincidem **ou** ficam a até 5 km" | O 1.049 inclui os 382 que coincidem; só perto são 667 |
| Mercado (nota) | suspensão até 10/11/2026 | até **10/01/2027** | Prorrogada em 09/11/2026 (`docs/fontes_contexto_mercado.md`) |

## Número a número

"Modelo" diz se há medida ou campo para o número. Os números que faltavam entraram em 20/12/2026, na tabela Totais de território e cobertura.

| Página | Número | Resultado | Fonte | Modelo |
|---|---|---|---|---|
| Início | 4.382 processos | ok | `Processos (total)` | sim |
| Início | 28 concessões (0,6%) | ok | `Concessões de lavra (publicado)`; 28 ÷ 4.382 = 0,64% | sim |
| Início | 382 (8,7%) | ok | `Coincidem com algum território (total)` e `(% do total)` | sim |
| Início | 7,91 milhões de ha | ok | `Área requerida (milhões de ha) (total)` | sim |
| Início | 25 estados e 1.018 municípios | ok | `UFs com processo (total)` e `Municípios com processo (total)` | sim |
| Fases | 3.517 em autorização de pesquisa | ok | `Processos (total)`, com a fase | sim |
| Fases | seis barras: 3.517, 720, 73, 37, 28 e 7 (somam 4.382) | ok | `Processos por fase (publicado)` | sim |
| Tempo | 69 alvarás (2,0%) | ok | `Alvarás vencidos sem andamento` | sim |
| Tempo | pode chegar a 91 | ok (2,6%) | `Alvarás vencidos, no cenário mais amplo (publicado)` | sim |
| Tempo | 664 = 301 + 208 + 86 + 69 | ok | `Alvarás vencidos, por situação (publicado)` | sim |
| Controle | 70,4% com controladora desconhecida | ok | `Controladora desconhecida (publicado) (%)` | sim |
| Controle | oito barras por país: 2.697, 659, 284, 71, 66, 44, 6 e 5 (somam 3.832) | ok | `Processos por país da controladora (publicado)` | sim |
| Controle | pelo menos 27,7% estrangeira (1.063) | ok | `Controle estrangeiro, pelo registro`; base de 3.832 processos de empresas | sim |
| Controle | 432 empresas | ok | Números publicados, "CNPJs distintos (pela raiz)" | sim |
| Controle | 56 empresas pesquisadas | ok | `Empresas com controladora pesquisada (publicado)`, 56 raízes de CNPJ | sim |
| Territórios | 210 só com APA e 172 sem contar APA | ok | medidas "(publicado)" | sim |
| Territórios | seis barras: 382, 234, 85, 53, 19 e 16 | ok | `Coincidem, por tipo de território (publicado)`, e uma medida por barra | sim |
| Territórios | 24 com APA e outro tipo | ok | `Tocam APA e outro tipo de território (publicado)` | sim |
| Territórios | 0 de 26 concessões com polígono; 2 sem polígono | ok | `Concessões com polígono (publicado)` e `Concessões sem polígono (publicado)`; o 0 entra como texto | 26 e 2 |
| Territórios | 1.049 (23,9%) | ok, com ajuste no texto | `Coincidem ou ficam a até 5 km (publicado)` e `(%)` | sim |
| Onde | BA + MG + GO = 2.571 (58,7%) | ok | `Processos atribuídos à UF (% do total)` | sim |
| Onde | Jequié 92, Minaçu 63, Presidente Olegário 56, Caldas 48 | ok | `Processos atribuídos ao município` | sim |
| Onde | os outros 4 dos 8 maiores: Jaguaquara 47, Rio Verde 46, Poços de Caldas 44, Itarantim 38 | o pedido só trazia 4 | `c7_05_processos_municipio.csv` | sim |
| Onde | área | **divergente** (acima) | `Área requerida na UF (ha)` | sim |
| Método | 3.767 + 615 = 4.382 | ok | `Processos detalhados` e `Processos protegidos` | sim |

As seis barras de território não se somam. A primeira (382) é o total. Os outros cinco tipos somam 407, porque 25 processos tocam dois deles. O 19 conta uma vez cada processo que coincide com terra indígena ou UC de proteção integral.

## Números que faltavam no modelo

A tabela Totais de território e cobertura traz um número por linha: as seis barras, 24, 1.049, 26 e 2 concessões, 91, 56, as quatro situações do alvará vencido, os oito países da controladora e as seis fases. São totais já publicados nos capítulos, com medidas próprias e sem relação com as outras tabelas. Gerada por `src/07_totais_painel.py`, que para se algum número mudar.
