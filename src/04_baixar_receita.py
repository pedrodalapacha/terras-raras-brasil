"""Fase 4 — baixa os arquivos do CNPJ (Receita Federal) usados no capítulo 4.

Pergunta: quais arquivos oficiais do CNPJ, de qual edição, sustentam a tabela de controle?

- Fonte: pasta pública da Receita (SERPRO+/Nextcloud), acesso WebDAV com o token do link público.
- Só Empresas, Socios e tabelas de códigos. Estabelecimentos NÃO são baixados (decisão de 16/12/2026).
- Um arquivo por vez, com verificação de certificado (padrão do urllib; nunca desligar).
  Se o certificado falhar, o script para com erro: não há caminho alternativo.
- Arquivo já baixado com o tamanho certo é pulado.
- Grava data/raw/receita/<edicao>/manifesto.csv com nome, tamanho, data no servidor e SHA-256.

Uso: python src/04_baixar_receita.py [edicao]   (padrão: 2026-12)
"""
import base64
import csv
import hashlib
import re
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TOKEN = "YggdBLfdninEJX9"  # token do link público https://arquivos.receitafederal.gov.br/index.php/s/YggdBLfdninEJX9
BASE = "https://arquivos.receitafederal.gov.br/public.php/webdav/"
EDICAO = sys.argv[1] if len(sys.argv) > 1 else "2026-12"
DESTINO = RAIZ / "data" / "raw" / "receita" / EDICAO

# Arquivos aprovados: Empresas0–9, Socios0–9 e as tabelas de códigos.
TABELAS = ["Cnaes", "Motivos", "Municipios", "Naturezas", "Paises", "Qualificacoes"]
ARQUIVOS = TABELAS + [f"Empresas{i}" for i in range(10)] + [f"Socios{i}" for i in range(10)]

AUTH = "Basic " + base64.b64encode(f"{TOKEN}:".encode()).decode()


def listar_pasta():
    """Lê a listagem WebDAV da edição: nome -> (tamanho em bytes, data no servidor)."""
    req = urllib.request.Request(BASE + EDICAO + "/", method="PROPFIND",
                                 headers={"Depth": "1", "Authorization": AUTH})
    with urllib.request.urlopen(req, timeout=120) as r:  # certificado verificado
        xml = r.read().decode("utf-8")
    itens = {}
    for bloco in re.findall(r"<d:response>(.*?)</d:response>", xml, flags=re.S):
        href = re.search(r"<d:href>([^<]*)</d:href>", bloco).group(1)
        tam = re.search(r"<d:getcontentlength>(\d+)", bloco)
        mod = re.search(r"<d:getlastmodified>([^<]*)<", bloco)
        if tam:
            itens[href.rstrip("/").split("/")[-1]] = (int(tam.group(1)), mod.group(1) if mod else "")
    return itens


def baixar(nome, tamanho):
    """Baixa um arquivo em blocos para .part, confere o tamanho e só então renomeia."""
    final = DESTINO / nome
    if final.exists() and final.stat().st_size == tamanho:
        print(f"  já existe: {nome}")
        return
    parcial = final.with_suffix(final.suffix + ".part")
    req = urllib.request.Request(BASE + f"{EDICAO}/{nome}", headers={"Authorization": AUTH})
    with urllib.request.urlopen(req, timeout=300) as r, open(parcial, "wb") as f:
        while bloco := r.read(1 << 20):
            f.write(bloco)
    if parcial.stat().st_size != tamanho:
        raise RuntimeError(f"{nome}: tamanho {parcial.stat().st_size} ≠ {tamanho} no servidor")
    parcial.replace(final)
    print(f"  baixado: {nome} ({tamanho / 1e6:.1f} MB)")


def sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        while bloco := f.read(1 << 20):
            h.update(bloco)
    return h.hexdigest()


if __name__ == "__main__":
    DESTINO.mkdir(parents=True, exist_ok=True)
    servidor = listar_pasta()
    faltando = [a for a in ARQUIVOS if f"{a}.zip" not in servidor]
    if faltando:
        sys.exit(f"Arquivos ausentes na edição {EDICAO}: {faltando}. Parar e avisar.")
    total = sum(servidor[f"{a}.zip"][0] for a in ARQUIVOS)
    print(f"Edição {EDICAO}: {len(ARQUIVOS)} arquivos, {total / 1e9:.2f} GB")
    for a in ARQUIVOS:  # um por vez; qualquer erro (inclusive de certificado) interrompe
        baixar(f"{a}.zip", servidor[f"{a}.zip"][0])
    with open(DESTINO / "manifesto.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["arquivo", "bytes", "modificado_servidor", "sha256"])
        for a in ARQUIVOS:
            n = f"{a}.zip"
            w.writerow([n, servidor[n][0], servidor[n][1], sha256(DESTINO / n)])
    print(f"Manifesto: {DESTINO / 'manifesto.csv'}")
