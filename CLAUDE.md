# Terras raras do Brasil — instruções para o Claude

## Objetivo
Projeto de portfólio de Pedro Christo (transição para Análise de Dados): **"Muita área, pouca mina: quem controla as terras raras do Brasil e em que fase estão?"**

- **Pergunta central:** quem controla as áreas de terras raras no Brasil, em que fase estão e quantas coincidem com territórios protegidos?
- **Leitor:** quem não é da mineração (gestor, jornalista, recrutador).
- **Diferencial:** método aberto e reprodutível, com dados oficiais. A Repórter Brasil (2026) já publicou cruzamento semelhante: é referência, e o projeto não se apresenta como inédito.
- **Capítulos:** 1 Da mina ao ímã · 2 Muita área, pouca mina · 3 Tempo parado · 4 Quem controla · 5 Territórios e biomas · 6 Limites e próximos passos.
- **Entregas:** README pt/en, dashboard Power BI (.pbix como Release, fora do Git), texto para currículo e post, registro do uso de IA e da validação.

## Modo de trabalho
- Execute **uma fase por vez**. Ao fim, entregue só um **resumo curto**: o que foi feito, o resultado e como conferir. **Espere o ok** antes da próxima fase.
- Não inclua perguntas de entrevista nem exercícios. Explique em detalhes só quando for pedido.
- Pergunte só quando a resposta mudar o resultado. Fonte fora do ar ou com formato diferente: pare e avise.
- Se uma contagem não bater com a referência, pare e explique a diferença.
- Ao fim de cada sessão, registre onde paramos em `docs/diario.md`.
- Commit só quando pedido; nunca enviar ao GitHub sem pedido.
- No Power BI e no Excel, o que não puder ser executado vira passo a passo com DAX e fórmulas prontas.

## Regra de contagem
- Substância cujo nome contém: terras raras, monazita, xenotima, cério, neodímio, lantânio, disprósio, praseodímio ou ítrio (13 códigos; regex em `src/config.py`).
- SCM: vínculo com a substância sem data de fim **e** `BTAtivo = S`. Universo = SCM (4.382); SIGMINE dá só a geometria.
- Titular: `ProcessoPessoa` com `IDTipoRelacao = 1` e `DTFimVigencia` vazia + `Pessoa`.
- Conferência: `python src/00_conferencia.py` precisa continuar batendo (4.382 SCM; 3.094 SIGMINE; 3.090 nos dois; fases; 82% em 2023–2026; 3.832 PJ / 432 CNPJs / 550 PF; top 10 = 26%).
- Detalhes e mudanças de regra: `docs/regras.md`. Dicionário e fontes: `docs/dicionario_dados.md`.

## Regras de análise
**Tempo parado**
- Duas medidas separadas: tempo até chegar a uma fase e tempo desde o último andamento.
- Quem ainda não avançou entra na conta (sobrevivência simples); não usar média só dos que avançaram.
- Códigos de evento que contam como avanço ou andamento: definidos por escrito antes de calcular.
- Só 28 concessões: mostrar a quantidade junto de todo percentual.
- Ponto de decisão no fim da Fase 3: se os eventos não medirem o tempo com segurança, o capítulo vira "há quanto tempo cada área foi aberta", e isso é declarado.

**Controle**
- CNPJ não é grupo econômico. Controladora e país em `docs/controladoras.csv`, com fonte e data por linha; sem fonte = "não identificado".
- Priorizar empresas com mais processos e declarar que parte do total a tabela cobre.
- Serra Verde: venda à USA Rare Earth (anunciada abr/2026, concluída set/2026) — confirmar na fonte.
- Comex Stat: verificar se o código isola terras raras; se não isolar, dizer isso em vez de estimar.

**Território**
- Geometria dos 4.382 buscada no SIGMINE completo; informar quantos não têm polígono (6 no corte atual).
- Validar geometrias; áreas e distâncias em EPSG:5880.
- Três faixas: sobrepõe, até 5 km, até 10 km.
- UC sempre separada em proteção integral e uso sustentável, com APA à parte. TI separada por fase.
- Quilombos: base com publicação até 21/03/2024 e datas erradas; procurar versão mais nova ou declarar.
- UCs sem polígono (só ponto) vão para as limitações.

**Contexto**
- Cada número com fonte, ano e link conferido. Estimativas de terceiros não são somadas; o projeto não calcula prazo próprio de autossuficiência.

## Linguagem e dados pessoais
- Sobreposição não prova ilegalidade nem dano.
- Processo não é mina; concessão não é produção; a substância pode ser secundária.
- Soberania se mede (quem controla, o que se processa, o que se exporta), sem opinião política.
- **Pessoa física:** nunca publicar nome nem CPF, só totais. Nos Parquet derivados, PF fica sem nome e sem documento.

## Técnico
- Dados brutos e derivados em `data/` (fora do Git); originais em Downloads nunca são alterados.
- SCM: `;`, latin1, ler como texto. Ligação SCM–SIGMINE pelo campo `DSProcesso` (não `PROCESSO`). Datas dd/mm: sempre ler com formato explícito.
- Código comentado em português; cada consulta SQL com uma frase dizendo que pergunta responde.
- **Certificado:** nunca desligar a verificação de certificado TLS (`curl -k`/`--insecure`, `verify=False`, `ssl._create_unverified_context`, `CERT_NONE`, `-SkipCertificateCheck`, variáveis como `PYTHONHTTPSVERIFY=0` ou qualquer outra forma). Se o certificado falhar, parar e avisar o Pedro; não tentar outro caminho.
- Ambiente: `.venv` (Python 3.14). Hooks do `claude-config` bloqueiam `.pbix`, `data/raw|interim|processed`, arquivos > 5 MB, caminho pessoal e e-mail que não seja noreply.
