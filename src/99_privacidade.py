# Verificação de privacidade: procura CPF ou nome de pessoa física (e de empresário
# individual) em todos os arquivos que vão ao Git. Rodar da raiz antes de cada commit.
# Verifica também a planilha pública, que sai como Release, e a pasta que alimenta o Power BI.
# Só imprime as 3 primeiras letras do que encontrar.
import html, os, re, subprocess, sys, zipfile
sys.path.insert(0, 'src')
import openpyxl
import pandas as pd
from comum import pessoas_ligadas
from config import POWERBI_CSV, POWERBI_XLSX
pf, mei, nomes, docs, ei_raiz = pessoas_ligadas()
print(f'PF ligadas aos processos TR (qualquer relação): {len(pf)}; empresários individuais: {len(mei)}; nomes testados: {len(nomes)}; documentos: {len(docs)}')
arqs = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'], capture_output=True,
                      encoding='utf-8').stdout.strip('\0').split('\0')
cpf_re = re.compile(r'(?<!\d)\d{3}\.?\d{3}\.?\d{3}-?\d{2}(?!\d)')
achados = 0
u = pd.read_parquet('data/processed/processos_tr.parquet')
processos_pf = set(u[u.tipo_pessoa == 'F'].DSProcesso)
for a in arqs:
    try: t = open(a, encoding='utf-8').read()
    except Exception: continue
    T = t.upper(); so_dig = re.sub(r'\D', '', t)
    for n in nomes:
        if n in T: print('NOME', a, n[:3] + '***'); achados += 1
    for d in docs:
        if len(d) >= 11 and d in so_dig: print('DOC', a, d[:3] + '***'); achados += 1
    for m in cpf_re.findall(t): print('PADRAO_CPF', a, m[:3] + '***'); achados += 1
    # número de processo de pessoa física, em qualquer escrita (123.456/2024, 123456-2024), no texto ou no nome do arquivo
    for m in {f'{x}.{y}/{z}' for x, y, z in re.findall(r'(?<!\d)(\d{3})\.?(\d{3})[/_-]?((?:19|20)\d{2})(?!\d)', a + '\n' + t)} & processos_pf:
        print('PROCESSO_PF', a, m[:3] + '***'); achados += 1

# Planilha pública (src/06_excel.py): fica fora do Git, mas é publicada como Release.
# Verifica cada célula (valores e fórmulas) e as partes internas do arquivo (autor, caminho local).
XLSX = 'data/release/terras_raras_conferencia_publica.xlsx'
if os.path.exists(XLSX):
    antes, textos = achados, set()
    for so_valores in (True, False):
        wb = openpyxl.load_workbook(XLSX, data_only=so_valores)
        textos |= {str(v) for ws in wb for linha in ws.iter_rows(values_only=True) for v in linha if v is not None}
    with zipfile.ZipFile(XLSX) as z:
        partes = {n: html.unescape(z.read(n).decode('utf-8', 'ignore')) for n in z.namelist()}
    # inclui textos guardados no arquivo que nenhuma célula usa mais
    textos |= {re.sub(r'<[^>]+>', '', s) for s in re.findall(r'<si>.*?</si>', partes.get('xl/sharedStrings.xml', ''), re.S)}
    # processo de pessoa física ou de empresário individual não pode aparecer pelo número, nem a raiz do CNPJ deste
    # empresário individual e empresa cuja razão social traz o nome de uma pessoa
    rf = pd.read_parquet('data/processed/receita_empresas.parquet')
    com_nome = set(rf[rf.razao_social.fillna('').str.upper().map(lambda r: any(n in r for n in nomes))].cnpj_basico)
    do_ei = u.cnpj_raiz.isin(ei_raiz | com_nome)
    ocultos, raizes = set(u[(u.tipo_pessoa == 'F') | do_ei].DSProcesso), set(u[do_ei].cnpj_raiz)
    for c in textos:
        C, dig = c.upper(), re.sub(r'\D', '', c)
        for n in nomes:
            if n in C: print('NOME', XLSX, n[:3] + '***'); achados += 1
        if len(dig) >= 11 and any(len(d) >= 11 and d in dig for d in docs): print('DOC', XLSX); achados += 1
        if cpf_re.search(c): print('PADRAO_CPF', XLSX, c[:3] + '***'); achados += 1
        if ocultos & set(re.findall(r'\d{3}\.\d{3}/\d{4}', c)): print('PROCESSO_OCULTO', XLSX); achados += 1
        if c in raizes: print('RAIZ_CNPJ_OCULTA', XLSX); achados += 1
    autor = subprocess.run(['git', 'config', 'user.name'], capture_output=True, encoding='utf-8').stdout.strip().upper()
    for nome, x in partes.items():
        # qualquer caminho de disco ou de rede, e o nome do autor do projeto, em qualquer parte do arquivo
        if re.search(r'(?<![A-Z])[A-Z]:\\|[A-Z]:/+Users|file:///|absPath', x, re.I): print('CAMINHO', XLSX, nome); achados += 1
        if re.search(r'<(dc:creator|cp:lastModifiedBy|Company|Manager)>[^<]', x) or (autor and autor in x.upper()): print('AUTOR', XLSX, nome); achados += 1
        if 'printersettings' in (nome + x).lower(): print('IMPRESSORA', XLSX, nome); achados += 1
    # a aba Base só pode ter os processos de empresas não protegidas; os demais só aparecem somados
    b, ag = pd.read_excel(XLSX, sheet_name='Base', dtype=str), pd.read_excel(XLSX, sheet_name='Agregado')
    qtd = ag['Quantidade de processos']
    if set(b['Processo']) != set(u.DSProcesso) - ocultos or len(b) != len(u) - len(ocultos): print('BASE_INDEVIDA', XLSX); achados += 1
    if set(b['Tipo de titular']) != {'Pessoa jurídica'}: print('PF_NA_BASE', XLSX); achados += 1
    # por processo, só os agrupamentos de território: o tipo deixaria sair por subtração o que só aparece somado
    tipos = {'Terra indígena', 'UC de proteção integral', 'UC de uso sustentável', 'RPPN', 'APA', 'Quilombo'}
    if any(c in tipos or 'sem APA e RPPN' in c for c in b.columns): print('TIPO_DE_TERRITORIO_NA_BASE', XLSX); achados += 1
    if any(re.fullmatch(r'(EI|NP)-\d+', c) for c in textos): print('CODIGO_INDIVIDUAL', XLSX); achados += 1
    if list(ag.columns) != ['Fase', 'Faixa do ano de protocolo', 'Coincide com algum território', 'Quantidade de processos']:
        print('COLUNA_A_MAIS_NO_AGREGADO', XLSX); achados += 1
    if qtd.min() < 5: print('LINHA_PEQUENA', XLSX, qtd.min()); achados += 1
    if qtd.sum() != len(ocultos): print('SOMA_DO_AGREGADO', XLSX); achados += 1
    print(f'planilha pública: {len(textos)} textos distintos; {len(b)} processos detalhados; {qtd.sum()} protegidos em '
          f'{len(ag)} linhas agregadas, a menor com {qtd.min()}; achados: {achados - antes}')
else:
    print('planilha pública: NÃO VERIFICADA, arquivo não existe (rodar src/06_excel.py)')

# Pasta do Power BI (src/07_powerbi.py): só pode ter a planilha pública e os CSVs de totais autorizados em src/config.py,
# iguais byte a byte aos originais. O conteúdo também é lido, para não depender só da comparação.
PBI = 'data/powerbi'
if os.path.isdir(PBI) and os.path.exists(XLSX):
    antes = achados
    origem = {POWERBI_XLSX: XLSX} | {c: f'sql/resultados/{c}' for c in POWERBI_CSV}
    presentes = {os.path.relpath(os.path.join(d, f), PBI).replace(os.sep, '/') for d, _, fs in os.walk(PBI) for f in fs}
    for f in sorted(presentes - set(origem)): print('ARQUIVO_NAO_AUTORIZADO', f'{PBI}/{f}'); achados += 1
    for f in sorted(set(origem) - presentes): print('ARQUIVO_FALTANDO', f'{PBI}/{f}'); achados += 1
    for f in sorted(presentes & set(origem)):
        if open(f'{PBI}/{f}', 'rb').read() != open(origem[f], 'rb').read(): print('DIFERENTE_DO_ORIGINAL', f'{PBI}/{f}'); achados += 1
    for f in sorted(p for p in presentes if not p.endswith('.xlsx')):
        t = open(f'{PBI}/{f}', encoding='utf-8', errors='ignore').read()
        T, dig = t.upper(), re.sub(r'\D', '', t)
        for n in nomes:
            if n in T: print('NOME', f'{PBI}/{f}', n[:3] + '***'); achados += 1
        if any(len(d) >= 11 and d in dig for d in docs) or cpf_re.search(t): print('DOC', f'{PBI}/{f}'); achados += 1
        if {f'{x}.{y}/{z}' for x, y, z in re.findall(r'(?<!\d)(\d{3})\.?(\d{3})[/_-]?((?:19|20)\d{2})(?!\d)', t)} & ocultos:
            print('PROCESSO_OCULTO', f'{PBI}/{f}'); achados += 1
        if raizes & set(re.findall(r'(?<!\d)\d{8}(?!\d)', t)): print('RAIZ_CNPJ_OCULTA', f'{PBI}/{f}'); achados += 1
        if re.search(r'(?<![A-Z])[A-Z]:\\|[A-Z]:/+USERS', T) or (autor and autor in T): print('CAMINHO_OU_AUTOR', f'{PBI}/{f}'); achados += 1
    print(f'pasta do Power BI: {len(presentes)} arquivos, {len(origem)} autorizados; achados: {achados - antes}')
else:
    print('pasta do Power BI: NÃO VERIFICADA, pasta ou planilha pública não existe (rodar src/07_powerbi.py)')

print(f'arquivos verificados: {len(arqs)}; achados: {achados}')
sys.exit(1 if achados else 0)
