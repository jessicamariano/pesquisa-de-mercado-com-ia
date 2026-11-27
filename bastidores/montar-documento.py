#!/usr/bin/env python3
# Atualiza os 3 blocos de prompt do .dc.html a partir do kit e gera o HTML de arquivo único
# em docs/index.html (a página publicada). Uso: python3 bastidores/montar-documento.py
import html, pathlib, re

PASTA = pathlib.Path(__file__).resolve().parent
RAIZ = PASTA.parent
KIT = RAIZ / "kit"


def bloco_kit(arquivo):
    txt = (KIT / arquivo).read_text(encoding="utf-8").split("\n---\n", 1)[1].strip("\n")
    linhas = []
    for l in txt.split("\n"):
        if not l.strip():
            linhas.append('<div class="gap"></div>')
        else:
            cls = ' class="h"' if re.match(r"^(ETAPA \d|[A-ZÇÃÕÉÊÍÓÚÂÔÀ0-9 ()]{5,}$)", l) else ""
            linhas.append(f"<div{cls}>{html.escape(l)}</div>")
    return '<div class="code" style="break-inside:auto">' + "\n".join(linhas) + "</div>"


dc = PASTA / "documentacao.dc.html"
doc = dc.read_text(encoding="utf-8")
partes = re.split(r'(<div class="code" style="break-inside:auto">.*?</div>)(?=\n</section>)', doc, flags=re.S)
ordem = ["02-prompt-unico.md", "05-prompt-de-contraprova.md", "03-instrucoes-do-agente.md"]
assert len(partes) == 7, f"esperava 3 blocos de prompt, achei {(len(partes) - 1) // 2}"
for i, arq in enumerate(ordem):
    partes[2 * i + 1] = bloco_kit(arq)
doc = "".join(partes)
assert "—" not in doc and "–" not in doc, "travessão no documento"
dc.write_text(doc, encoding="utf-8")


def inl(js):
    return js.replace("</script", "<\\/script").replace("<x-dc", "\\x3cx-dc")


st = doc.replace('<script src="./support.js"></script>', f"<script>{inl((PASTA / 'support.js').read_text(encoding='utf-8'))}</script>", 1)
st = st.replace('<script src="./doc-page.js"></script>', f"<script>{inl((PASTA / 'doc-page.js').read_text(encoding='utf-8'))}</script>", 1)
assert "./support.js" not in st and "./doc-page.js" not in st
(RAIZ / "docs" / "index.html").write_text(st, encoding="utf-8")
print("ok", len(doc))
