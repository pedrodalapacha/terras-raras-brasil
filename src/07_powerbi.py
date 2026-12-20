# Fase 7 (Power BI): monta data/powerbi/ só com a planilha pública e os CSVs de totais autorizados em src/config.py.
# Não lê data/processed nem a planilha completa. Rodar da raiz, depois de src/02_consultas.py e src/06_excel.py,
# e em seguida rodar src/99_privacidade.py.
import os, shutil, sys
sys.path.insert(0, 'src')
from config import POWERBI_CSV, POWERBI_XLSX

DESTINO = 'data/powerbi'
origens = [f'data/release/{POWERBI_XLSX}'] + [f'sql/resultados/{c}' for c in POWERBI_CSV]
faltam = [o for o in origens if not os.path.exists(o)]
if faltam: sys.exit(f'Faltam arquivos de origem: {faltam}')
os.makedirs(DESTINO, exist_ok=True)
# arquivo que não está na lista é avisado, não apagado: o 99_privacidade.py acusa e a decisão é de quem o pôs ali
for f in sorted(set(os.listdir(DESTINO)) - {os.path.basename(o) for o in origens}): print('FORA DA LISTA:', f)
for o in origens:
    shutil.copyfile(o, f'{DESTINO}/{os.path.basename(o)}')
    print(f'{os.path.basename(o)}: {POWERBI_CSV.get(os.path.basename(o), "base pública, conferida na Fase 6")}')
print(f'{len(origens)} arquivos em {DESTINO}/')
