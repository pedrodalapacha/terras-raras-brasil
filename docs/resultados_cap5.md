# Capítulo 5 — Territórios e biomas

Gerado por `src/05_territorios.py` e `src/05_mapas.py` (Fase 5). As regras estão em `docs/regras.md` §8.

Bases usadas: SCM/ANM com corte em 15/12/2026, SIGMINE/ANM, terras indígenas (Funai), unidades de conservação (CNUC/MMA), quilombos (Incra, publicações até 21/03/2024) e biomas (IBGE). Fontes e datas em `docs/dicionario_dados.md`.

> **Como ler:** um processo "coincide com" um território quando o seu polígono entra mais de 50 m no polígono do território. É uma medida de posição no mapa, e nada além disso. Processo não é mina: a maioria está em pesquisa ou em requerimento.

## Em resumo

- **382 dos 4.382 processos (8,7%) coincidem com algum território protegido.**
- **210 desses 382 (55%) coincidem só com Área de Proteção Ambiental (APA),** categoria de uso sustentável que costuma abranger terras privadas, cidades e áreas rurais. Sem contar APA, são 172 processos (3,9%).
- **Nenhuma concessão de lavra com polígono coincide com território protegido.** São 26 concessões medidas; as outras 2 não têm polígono, e sobre elas não se sabe.
- **72 processos (1,6%) coincidem com terra indígena, unidade de proteção integral ou território quilombola:** 4 com terra indígena, 16 com proteção integral e 53 com quilombo. São 73 coincidências em 72 processos distintos, porque um deles coincide com dois desses grupos. Terra indígena e proteção integral, juntas, são 19 processos distintos.
- **O território Kalunga (GO) reúne 29 dos 53 processos que coincidem com quilombo.**
- **Estar perto é mais comum que coincidir:** 1.049 processos (23,9%) coincidem ou ficam a até 5 km de algum território, e 1.697 (38,7%) a até 10 km.

## 1. Faixas por tipo de território

Cada processo conta uma vez por linha, na faixa mais próxima. As linhas não se somam: o mesmo processo pode estar perto de uma APA e de um quilombo. Todas as linhas fecham em 4.382, com 6 processos sem geometria.

| Território | Coincide | Até 5 km | De 5 a 10 km | Mais de 10 km | Área coincidente (ha) |
|---|---:|---:|---:|---:|---:|
| **Terra indígena (total)** | **4** | **53** | **86** | **4.233** | – |
| **UC de proteção integral** | **16** | **306** | **284** | **3.770** | **13.450** |
| **UC de uso sustentável, sem APA e RPPN** | **85** | **84** | **80** | **4.127** | **399.189** |
| **RPPN (reserva particular)** | **16** | **158** | **249** | **3.953** | **3.490** |
| **APA** | **234** | **263** | **260** | **3.619** | **230.018** |
| **Quilombo (total)** | **53** | **71** | **68** | **4.184** | **64.636** |
| · titulado, mesmo em parte | 32 | 14 | 16 | 4.314 | 50.375 |
| · em regularização | 22 | 67 | 63 | 4.224 | 14.195 |
| · outros ou sem fase | 1 | 4 | 4 | 4.367 | – |
| TI, proteção integral ou quilombo | 72 | 393 | 401 | 3.510 | – |
| Qualquer território, sem APA | 172 | 565 | 603 | 3.036 | 482.536 |
| **Qualquer território** | **382** | **667** | **648** | **2.679** | **706.365** |

A área é a união das partes coincidentes: onde dois processos ou dois territórios ocupam o mesmo chão, o hectare conta uma vez. O traço marca área omitida: grupos com menos de 5 processos e a linha que soma terra indígena, proteção integral e quilombo, porque dela a área da terra indígena sairia por subtração. Tabela completa, com acumulados: `sql/resultados/c5_faixas.csv`.

**Quem toca mais de um tipo.** As seis linhas de tipo (4, 16, 85, 16, 234 e 53) somam 408, e não 382, porque 26 processos coincidem com dois tipos; nenhum coincide com três. Dos 234 que tocam APA:

| Processos que tocam APA | Processos |
|---|---:|
| Só APA | 210 |
| APA e UC de proteção integral | 10 |
| APA e quilombo | 8 |
| APA e UC de uso sustentável ou RPPN | 6 |
| APA e terra indígena | 0 |
| **Total** | **234** |

Por isso 382 = 210 (só APA) + 172 (algum outro tipo, com ou sem APA). Tabela: `sql/resultados/c5_combinacoes.csv`.

**Onde mais processos coincidem:** APA Caminhos Ecológicos da Boa Esperança, BA (71 processos); Floresta Estadual do Amapá (57); APA Pouso Alto, GO (40); quilombo Kalunga (29). Lista completa em `sql/resultados/c5_territorios.csv`.

### Terras indígenas e UCs de proteção integral, por nome

Os 4 processos que coincidem com terra indígena estão em **3 terras indígenas**:

| Terra indígena | Fase | Processos |
|---|---|---:|
| Terra indígena ainda não homologada (nome omitido) | Delimitada | 2 |
| Terra indígena (nome omitido) | Regularizada | 1 |
| Comexatibá | Declarada | 1 |
| **Total** | | **4** |

Os 16 processos que coincidem com proteção integral estão em **9 unidades de conservação**:

| Unidade de conservação | Processos |
|---|---:|
| Estação Ecológica Wenceslau Guimarães | 6 |
| Monumento Natural Cavernas de São Desidério | 3 |
| Estação Ecológica da Terra do Meio | 1 |
| Estação Ecológica Samuel | 1 |
| Parque Estadual Serra do Aracá | 1 |
| Parque Nacional dos Campos Ferruginosos | 1 |
| Parque Natural Municipal da Biquinha | 1 |
| Parque Natural Municipal da Restinga de Carapebus | 1 |
| Unidade de proteção integral (nome omitido) | 1 |
| **Total** | **16** |

Nome omitido: menos de 5 processos coincidem com o território e ao menos um é de pessoa física. As contagens não mudam.

Um mesmo processo coincide com uma terra indígena ainda não homologada e com o Parque Estadual Serra do Aracá.

## 2. Por fase e por substância

| Fase | Processos | Com polígono | Coincidem, sem APA | Coincidem, com APA |
|---|---:|---:|---:|---:|
| Autorização de pesquisa | 3.517 | 3.517 | 66 | 229 |
| Requerimento de pesquisa e disponibilidade | 720 | 717 | 100 | 136 |
| Apto para disponibilidade, concessão de lavra e requerimento de lavra | 101 | 99 | 4 | 6 |
| Direito de requerer a lavra | 37 | 37 | 2 | 11 |
| Requerimento de licenciamento | 3 | 2 | 0 | 0 |
| Lavra garimpeira | 2 | 2 | 0 | 0 |
| Requerimento de lavra garimpeira | 2 | 2 | 0 | 0 |

Fases com poucos processos aparecem somadas, e o tipo de território não é aberto por fase, para não expor pessoa física. Nenhuma das 26 concessões de lavra com polígono coincide com território protegido.

Sem APA, a proporção é maior no grupo de requerimento de pesquisa e disponibilidade que na autorização de pesquisa (14% contra 2%): 100 de 717 contra 66 de 3.517 processos com polígono.

Nos 3.090 processos em que a terra rara é a substância principal do SIGMINE, 231 coincidem com algum território (64 sem APA). Nos outros 1.286, são 151 (108 sem APA). Com terra indígena, proteção integral ou quilombo, são 43 no primeiro grupo e 29 no segundo.

## 3. Biomas

| Bioma | Processos | % dos 4.376 com polígono | Cruzam mais de um bioma | Soma das áreas no bioma (ha) |
|---|---:|---:|---:|---:|
| Mata Atlântica | 1.853 | 42,3% | 67 | 2.373.743 |
| Cerrado | 1.351 | 30,9% | 13 | 2.373.614 |
| Caatinga | 778 | 17,8% | 50 | 1.237.347 |
| Amazônia | 280 | 6,4% | 0 | 1.688.432 |
| Pampa | 92 | 2,1% | 0 | 166.141 |
| Pantanal | 2 | 0,0% | 2 | 21.267 |
| Fora dos biomas terrestres | 20 | 0,5% | – | 44.161 |

O processo vai para o bioma onde tem mais área; a coluna de hectares divide a área de cada processo entre os biomas que ele cruza. A Amazônia tem 6% dos processos e 21% da área, porque lá os polígonos são maiores. Aqui a área é a soma dos processos. Como dois processos podem ocupar o mesmo chão, essa soma pode superar a área real no terreno.

## 4. Sensibilidade à tolerância

"Coincide com" exige entrar mais de 50 m no território. Sem essa folga, entraria na conta quem só divide a borda com ele.

| Processos que coincidem com | 0 m | **50 m (adotado)** | 100 m |
|---|---:|---:|---:|
| Terra indígena | 17 | **4** | 4 |
| UC de proteção integral | 60 | **16** | 14 |
| UC de uso sustentável, sem APA e RPPN | 91 | **85** | 83 |
| RPPN | 29 | **16** | 14 |
| APA | 235 | **234** | 231 |
| Quilombo | 54 | **53** | 51 |
| TI, proteção integral ou quilombo | 124 | **72** | 69 |
| Qualquer território | 439 | **382** | 373 |

De 50 para 100 m quase nada muda, então o resultado não depende do valor exato escolhido. Quem deixa de contar como coincidente fica em "até 5 km".

### Por que terra indígena cai de 17 para 4

Porque 13 dos 17 processos são **vizinhos de borda**: o limite do processo acompanha o limite da terra indígena. Os dois contornos vêm de bases diferentes, e as linhas se cruzam por centímetros.

- **Em 12 dos 13, o processo entra menos de meio metro.** A área comum somada não chega a 0,1 ha.
- **No outro, entra 44 m:** é o processo 886.401/2011, com a TI Sete de Setembro (0,34 ha em comum).
- **Os 4 que ficam entram bem mais:** todos passam de 200 m.

**Exemplo:** o processo 884.064/2026 acompanha a borda da TI Trombetas/Mapuera. As linhas se cruzam em 64 pedacinhos que, juntos, somam 0,01 ha (cerca de 100 m²). Com 0 m, ele conta como coincidente; com 50 m, vai para "até 5 km". Já outro processo está inteiro dentro de uma terra indígena ainda não homologada e conta nas três tolerâncias.

Em proteção integral (de 60 para 16) a causa é a mesma: 32 dos 44 processos que saem entram menos de meio metro.

## 5. Teste de distância: Serra Verde e TI Avá-Canoeiro

Este teste só valida a geometria: confere se o cálculo de distância funciona com um par conhecido. Não tem relação com a operação da empresa.

Nenhuma das 7 concessões da Serra Verde (Minaçu, GO) coincide com a terra indígena Avá-Canoeiro (Funai 4602, regularizada), nem fica a até 10 km dela.

- **Concessão mais próxima:** 860.262/2011, a **25,05 km** (EPSG:5880) ou 25,01 km no elipsoide.
- **Ponto na concessão:** −13,57184, −48,45961.
- **Ponto na terra indígena:** −13,71667, −48,28219.
- **Processo mais próximo da empresa:** 861.412/2015, autorização de pesquisa, a 24,28 km.
- **Reserva Indígena Avá Canoeiro** (Funai 73789, em aquisição, registro separado): 26,48 km da mesma concessão.

Outros 7 processos de terras raras, de outros titulares, ficam a até 10 km da terra indígena. O mais próximo é o 861.667/2024, a 192 m. Nenhum coincide com ela.

## 6. Como foi conferido

- **Formas conhecidas:** 8 casos desenhados (dentro, encostado, 30 m, 70 m, 4,9 km, 5,1 km, 10,1 km, contém) caíram na faixa esperada.
- **Segundo caminho de cálculo:** sem recortar os territórios, os totais foram os mesmos: 3.076 pares a até 10 km, 1.573 a até 5 km e 499 com algum cruzamento (0 m).
- **Área em Albers x `AREA_HA` do SIGMINE** (4.501 polígonos):
  - total de 7.906.742 ha contra 7.906.757 ha;
  - maior diferença em hectares: 1,57 ha, menos de 0,1% da área do processo;
  - maior diferença em %, entre polígonos de 1 ha ou mais: 0,48%. Abaixo de 1 ha (46 polígonos) o arredondamento do `AREA_HA` domina e chega a 56% num polígono de 0,01 ha.
- **Distância na EPSG:5880 x elipsoide:** a projeção aumenta a distância em até 5,4%, no extremo leste do país. Com a medida no elipsoide, só 3 processos mudariam de faixa no total geral.
- **12 geometrias inválidas** do SIGMINE corrigidas, sem mudança de área.
- **Refeito do zero** em 18/12/2026, a partir dos arquivos brutos: todas as tabelas deste capítulo (`sql/resultados/c5_*.csv`) e os dados por processo saíram idênticos aos anteriores. Em 19/12/2026, as tabelas publicadas passaram a agrupar ou omitir grupos pequenos (`docs/regras.md` §3); os dados por processo não mudaram.
- **10 mapas** em `docs/conferencia_cap5/`, com coordenadas para comparar com o mapa da ANM.

## 7. Gráfico do capítulo

- **Título:** "Cerca de 9% dos processos de terras raras coincidem com território protegido; mais da metade desses, só com APA"
- **Tipo:** barras horizontais empilhadas, uma por território (TI, proteção integral, uso sustentável, RPPN, APA, quilombo), com as faixas coincide, até 5 km e de 5 a 10 km. "Mais de 10 km" fica fora das barras e vai no rodapé.
- **Destaque:** só a faixa "coincide" em cor; o resto em cinza.
- **Rodapé:** "Cada processo na faixa mais próxima. 6 dos 4.382 processos não têm polígono. Nenhuma das 26 concessões de lavra com polígono coincide com território protegido."

## 8. Limitações

- **Sem geometria:** 6 processos não têm polígono no SIGMINE, 2 deles concessões (831.883/2025 e 082.001/1937). Não foram contados como "não coincide".
- **Terras indígenas em estudo:** a base traz só 8 com polígono. Terra sem polígono não aparece no arquivo, então o resultado de terras indígenas é um **mínimo**. As delimitadas têm 46 polígonos na base; não foi possível confirmar numa fonte primária da Funai se falta alguma.
- **Quilombos:** a base para em 21/03/2024, e não foi achada versão oficial mais nova com polígonos. Territórios publicados depois, e comunidades sem território delimitado, ficam de fora. O resultado também é um mínimo.
- **UCs sem polígono:** 180 só têm ponto (44 de proteção integral e 136 de uso sustentável) e não entram na conta. 91 processos ficam a até 10 km de um desses pontos. A RPPN Veredas do Pratudinho (2.238 ha) não tem geometria.
- **RPPNs em forma de círculo:** 260 das 1.239 têm contorno circular, sinal de área aproximada e não de limite levantado. Elas respondem por 10 dos 16 processos que coincidem com RPPN; sem elas, o total geral cairia de 382 para 374.
- **Zonas de amortecimento** das UCs não foram consideradas.
- **Biomas:** a base não inclui o sistema costeiro-marinho; os 20 processos fora dos biomas estão nessa situação.
- **Data das bases:** cada base tem sua data. Território criado ou alterado depois não aparece.
