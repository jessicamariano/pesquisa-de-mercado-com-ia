#!/usr/bin/env python3
"""Contraprova mecânica das fichas da pesquisa de mercado.

Abre cada link de verdade e procura o trecho literal na página: afirmações,
prova de atividade e achados da busca negativa. Aplica os portões estruturais:
link e trecho em toda afirmação, 2 domínios nos dados críticos, possível cópia
entre fontes, status CONFIRMADO só com verificação independente, entidade
duplicada entre grupos e IDs citados no relatório. Só biblioteca padrão.

Uso:
  python3 verificar_fontes.py fichas.json [--relatorio relatorio.md] [--offline]
                              [--navegador] [--arquivo pasta]
  python3 verificar_fontes.py --autoteste

  --navegador  páginas montadas por JavaScript são abertas de novo num Chrome sem
               janela. Página que BLOQUEIA robô (401, 403, 429, desafio
               anti-robô) nunca é contornada: vai para conferência humana.
  --arquivo    salva uma cópia de cada página aberta (página muda com o tempo).

Código de saída: 0 aprovado, 1 reprovado, 3 pendente de revisão manual.
"""
import hashlib, html, json, os, re, shutil, signal, subprocess, sys, tempfile, unicodedata, urllib.error, urllib.request
from datetime import date
from urllib.parse import urlparse

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
CRITICOS = {"preço", "preco", "porte", "faturamento", "clientes", "cliente citado", "fundação", "fundacao", "sede", "equipe", "escala"}
BLOQUEANTES = {"SEM_LINK_OU_TRECHO", "CRITICO_SEM_2_DOMINIOS", "LINK_QUEBRADO", "TRECHO_AUSENTE", "ID_DUPLICADO",
               "RELATORIO_CITA_ID_INEXISTENTE", "INFERENCIA_CITA_ID_INEXISTENTE", "INFERENCIA_SEM_BASE",
               "CONFIRMADO_SEM_VERIFICADOR", "SEM_PROVA_DE_ATIVIDADE", "SEM_BUSCA_NEGATIVA"}
MANUAIS = {"TRECHO_PARCIAL", "BLOQUEADO", "SEM_RESPOSTA", "PAGINA_VAZIA_OU_JS", "POSSIVEL_COPIA", "ENTIDADE_DUPLICADA"}


def norm(t):
    """Compara texto sem depender de acento, caixa, aspas curvas ou espaços."""
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    return re.sub(r"\s+", " ", t).strip().casefold()


def texto_da_pagina(raw):
    raw = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", raw)
    return html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw))


def dominio(url):
    h = (urlparse(url or "").hostname or "").lower()
    return h[4:] if h.startswith("www.") else h


def decodificar(raw, charset):
    """Sites antigos (ex.: planalto.gov.br) vêm em windows-1252 sem charset no cabeçalho; sem isso os acentos viram lixo e o trecho some."""
    m = re.search(rb'<meta[^>]+charset=["\']?([\w-]+)', raw[:4000], re.I)
    declarado = charset or (m and m.group(1).decode("ascii", "ignore"))
    for cs in (declarado, "utf-8", None if declarado else "cp1252"):
        if cs:
            try:
                return raw.decode(cs)
            except (LookupError, UnicodeDecodeError):
                pass
    # declarado mas com alguns bytes inválidos (ex.: prefeitura.poa.br): troca só os bytes ruins
    try:
        return raw.decode(declarado or "cp1252", "replace")
    except LookupError:
        return raw.decode("utf-8", "replace")


def achar_chrome():
    for c in (os.environ.get("CHROME"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chromium-browser")):
        if c and os.path.exists(c):
            return c
    return None


def renderizar(url, chrome):
    """Abre a página num Chrome sem janela só para executar o JavaScript dela. Mata o grupo de processos no fim."""
    perfil = tempfile.mkdtemp()
    cmd = [chrome, "--headless=new", "--disable-gpu", "--no-first-run", f"--user-data-dir={perfil}",
           "--virtual-time-budget=8000", f"--user-agent={UA}", "--dump-dom", url]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True)
    try:
        saida, _ = p.communicate(timeout=45)
        return saida.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        return ""
    finally:
        try:
            os.killpg(p.pid, signal.SIGKILL)  # Chrome deixa filhos; nunca sobra processo
        except ProcessLookupError:
            pass
        shutil.rmtree(perfil, ignore_errors=True)


class Leitor:
    def __init__(self, navegador=False, arquivo=None):
        self.cache, self.chrome, self.arquivo, self.espera = {}, (achar_chrome() if navegador else None), arquivo, 20
        if navegador and not self.chrome:
            print("aviso: --navegador pedido, mas o Chrome não foi encontrado (use a variável CHROME)", file=sys.stderr)
        if arquivo:
            os.makedirs(arquivo, exist_ok=True)

    def guardar(self, url, corpo, como):
        if not self.arquivo:
            return
        nome = hashlib.sha1(url.encode()).hexdigest()[:16] + ".html"
        open(os.path.join(self.arquivo, nome), "w", encoding="utf-8").write(corpo)
        idx = os.path.join(self.arquivo, "indice.json")
        dados = json.load(open(idx, encoding="utf-8")) if os.path.exists(idx) else []
        dados.append({"url": url, "arquivo": nome, "data": date.today().isoformat(), "lido_por": como})
        json.dump(dados, open(idx, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    def abrir(self, url):
        if url in self.cache:
            return self.cache[url]
        for tentativa in (1, 2):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"})
                with urllib.request.urlopen(req, timeout=self.espera) as r:
                    corpo = decodificar(r.read(5_000_000), r.headers.get_content_charset())
                    res = ("OK", r.status, texto_da_pagina(corpo))
                    self.guardar(url, corpo, "http")
                break
            except urllib.error.HTTPError as e:
                res = ("BLOQUEADO" if e.code in (401, 403, 429) else "LINK_QUEBRADO", e.code, ""); break
            except Exception as e:
                # lentidão momentânea não é link quebrado: tenta de novo e, se persistir, vai para revisão humana
                lento = isinstance(e, TimeoutError) or "timed out" in str(e)
                res = ("SEM_RESPOSTA" if lento else "LINK_QUEBRADO", str(e)[:80], "")
                if not lento:
                    break
        self.cache[url] = res
        return res

    def abrir_renderizado(self, url):
        chave = "js:" + url
        if chave not in self.cache:
            corpo = renderizar(url, self.chrome) if self.chrome else ""
            if corpo:
                self.guardar(url, corpo, "navegador")
            self.cache[chave] = texto_da_pagina(corpo)
        return self.cache[chave]


def conferir_trecho(trecho, pagina):
    t, p = norm(trecho), norm(pagina)
    if t and t in p:
        return "TRECHO_PRESENTE"
    palavras = [w for w in re.findall(r"\w+", t) if len(w) > 2]
    if palavras and sum(w in p for w in palavras) / len(palavras) >= 0.8:
        return "TRECHO_PARCIAL"  # sentido provável, texto não literal: revisar à mão
    return "TRECHO_AUSENTE"


def checar_evidencia(rotulo, e, leitor, achados):
    st, cod, pag = leitor.abrir(e["url"])
    if st != "OK":
        achados.append((rotulo, st, f'{e["url"]} ({cod})'))
        return
    r = conferir_trecho(e["trecho"], pag)
    if r == "TRECHO_AUSENTE" and len(norm(pag)) < 80:
        r = "PAGINA_VAZIA_OU_JS"  # conteúdo montado por JavaScript
        if leitor.chrome:
            r2 = conferir_trecho(e["trecho"], leitor.abrir_renderizado(e["url"]))
            r = r2 if r2 != "TRECHO_AUSENTE" else "TRECHO_AUSENTE"
    if r != "TRECHO_PRESENTE":
        achados.append((rotulo, r, e["url"]))


def valida(e):
    return isinstance(e, dict) and str(e.get("url", "")).startswith(("http://", "https://")) and str(e.get("trecho", "")).strip()


def verificar(fichas, relatorio=None, offline=False, leitor=None):
    leitor = leitor or Leitor()
    achados, ids, entidades = [], {}, {}
    total = com_evid = crit = crit_ok = 0
    for emp in fichas:
        nome = emp.get("entidade") or emp.get("empresa", "?")
        chave = norm(emp.get("entidade", "")) or dominio(emp.get("site")) or norm(nome)
        if chave in entidades:
            achados.append((nome, "ENTIDADE_DUPLICADA", f"também no grupo {entidades[chave]}"))
        entidades[chave] = emp.get("grupo", "?")
        # prova de atividade e busca negativa também precisam de link e trecho
        ativ = emp.get("atividade")
        if not valida(ativ):
            achados.append((nome, "SEM_PROVA_DE_ATIVIDADE", ""))
        elif not offline:
            checar_evidencia(f"ATIVIDADE {nome}", ativ, leitor, achados)
        neg = emp.get("busca_negativa")
        if not neg:
            achados.append((nome, "SEM_BUSCA_NEGATIVA", ""))
        elif isinstance(neg, dict) and not offline:
            for e in neg.get("achados", []):
                if valida(e):
                    checar_evidencia(f"BUSCA NEGATIVA {nome}", e, leitor, achados)
                else:
                    achados.append((f"BUSCA NEGATIVA {nome}", "SEM_LINK_OU_TRECHO", ""))
        for a in emp.get("afirmacoes", []):
            total += 1
            aid = a.get("id", "?")
            if aid in ids:
                achados.append((aid, "ID_DUPLICADO", ""))
            ids[aid] = a
            evs = [e for e in a.get("evidencias", []) if valida(e)]
            if a.get("valor") == "NÃO ENCONTRADO":
                continue
            if not evs:
                achados.append((aid, "SEM_LINK_OU_TRECHO", ""))
                continue
            com_evid += 1
            # só o verificador independente pode marcar CONFIRMADO
            if a.get("status") == "CONFIRMADO" and not a.get("verificacao"):
                achados.append((aid, "CONFIRMADO_SEM_VERIFICADOR", ""))
            if a.get("critico") or norm(a.get("criterio", "")) in {norm(c) for c in CRITICOS}:
                crit += 1
                if len({dominio(e["url"]) for e in evs}) >= 2 or a.get("status") == "FONTE ÚNICA":
                    crit_ok += 1
                else:
                    achados.append((aid, "CRITICO_SEM_2_DOMINIOS", ""))
                trechos = [norm(e["trecho"]) for e in evs]
                if len({dominio(e["url"]) for e in evs}) >= 2 and len(set(trechos)) < len(trechos):
                    # shortcut: só pega cópia com a mesma frase citada; cópia parafraseada fica com o verificador
                    achados.append((aid, "POSSIVEL_COPIA", "a mesma frase aparece nas duas fontes"))
            if a.get("tipo") == "inferencia" and not a.get("apoia"):
                achados.append((aid, "INFERENCIA_SEM_BASE", ""))
            if not offline:
                for e in evs:
                    checar_evidencia(aid, e, leitor, achados)
    for aid, a in ids.items():
        for base in a.get("apoia", []):
            if base not in ids:
                achados.append((aid, "INFERENCIA_CITA_ID_INEXISTENTE", base))
    if relatorio:
        for citado in sorted(set(re.findall(r"C-\d{3,}", relatorio))):
            if citado not in ids:
                achados.append((citado, "RELATORIO_CITA_ID_INEXISTENTE", ""))
    tipos = [t for _, t, _ in achados]
    portoes = {
        "G1 afirmações com link e trecho": (com_evid, total - sum(1 for a in ids.values() if a.get("valor") == "NÃO ENCONTRADO")),
        "G1 prova de atividade e busca negativa faltando": tipos.count("SEM_PROVA_DE_ATIVIDADE") + tipos.count("SEM_BUSCA_NEGATIVA"),
        "G2 links quebrados": tipos.count("LINK_QUEBRADO"),
        "G3 trechos ausentes": tipos.count("TRECHO_AUSENTE"),
        "G4 dados críticos com 2 domínios ou FONTE ÚNICA": (crit_ok, crit),
        "G4 CONFIRMADO sem verificador independente": tipos.count("CONFIRMADO_SEM_VERIFICADOR"),
        "G5 IDs inexistentes citados": sum(tipos.count(t) for t in ("RELATORIO_CITA_ID_INEXISTENTE", "INFERENCIA_CITA_ID_INEXISTENTE")),
        "Revisar à mão (parcial, bloqueado, sem resposta, página JS, possível cópia, entidade duplicada)": sum(tipos.count(t) for t in MANUAIS),
    }
    if any(t in BLOQUEANTES for t in tipos):
        veredito = "REPROVADO"
    elif any(t in MANUAIS for t in tipos):
        veredito = "PENDENTE DE REVISÃO MANUAL"
    else:
        veredito = "APROVADO"
    return {"data": date.today().isoformat(), "veredito": veredito, "portoes": portoes,
            "achados": [{"id": i, "problema": t, "detalhe": d} for i, t, d in achados]}


def autoteste():
    import threading
    from http.server import HTTPServer, BaseHTTPRequestHandler
    paginas = {"/a": "<html><body><p>Planos a partir de R$ 4.900 por mês para pequenas empresas.</p>" + "x " * 200 + "</body></html>",
               "/curta": "<html><body><h1>Example Domain</h1><p>This domain is for use in documentation examples without needing permission.</p></body></html>",
               "/b": "<html><body><p>Fundada em 2015, a empresa atende 120 clientes no Brasil.</p>" + "y " * 200 + "</body></html>",
               "/js": "<html><body><div id=r></div><script>document.getElementById('r').innerText='Cadastro aberto desde marco de 2026 para todos os entregadores'</script></body></html>"}

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/lenta":
                import time; time.sleep(2); self.send_response(200); self.end_headers(); return
            if self.path == "/proibido":
                self.send_response(403); self.end_headers(); return
            if self.path == "/sujo":  # declara utf-8 mas tem 1 byte inválido
                self.send_response(200); self.send_header("Content-Type", "text/html; charset=UTF-8"); self.end_headers()
                self.wfile.write("<p>vigência inicial de 12 meses</p>".encode() + b"\xe9" + ("w " * 200).encode()); return
            if self.path == "/latin":  # página em windows-1252 sem charset no cabeçalho
                self.send_response(200); self.send_header("Content-Type", "text/html"); self.end_headers()
                self.wfile.write(("<p>autorização emitida pelo órgão executivo de trânsito</p>" + "z " * 200).encode("cp1252")); return
            corpo = paginas.get(self.path)
            self.send_response(200 if corpo else 404); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()
            self.wfile.write((corpo or "nada").encode())
        def log_message(self, *a): pass

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    u = f"http://127.0.0.1:{srv.server_port}"
    l2 = f"http://localhost:{srv.server_port}"
    ev = lambda p, t, base=u: {"url": base + p, "trecho": t}
    ok = {"atividade": ev("/a", "Planos a partir de R$ 4.900"), "busca_negativa": {"buscas": ["x encerra"], "achados": []}}
    fichas = [
        {"entidade": "Teste", "grupo": "A", **ok, "afirmacoes": [
            {"id": "C-001", "criterio": "Portfólio", "valor": "x", "evidencias": [ev("/a", "planos a partir de R$ 4.900 por mês")]},
            {"id": "C-002", "criterio": "Público", "valor": "x", "evidencias": [ev("/b", "a empresa atende clientes de outro país")]},
            {"id": "C-003", "criterio": "Diferencial", "valor": "x", "evidencias": [ev("/sumiu", "qualquer")]},
            {"id": "C-004", "criterio": "Preço", "valor": "x", "evidencias": [ev("/a", "R$ 4.900")]},
            {"id": "C-005", "criterio": "Fundação", "valor": "2015", "evidencias": [ev("/b", "Fundada em 2015"), ev("/b", "a empresa atende 120 clientes", l2)]},
            {"id": "C-006", "criterio": "Público", "valor": "x", "evidencias": []},
            {"id": "C-007", "criterio": "Prova social", "valor": "x", "evidencias": [ev("/proibido", "y")]},
            {"id": "C-009", "criterio": "Público", "valor": "x", "evidencias": [ev("/curta", "Atendemos 500 clientes no Brasil")]},
            {"id": "C-010", "criterio": "Público", "valor": "x", "evidencias": [ev("/curta", "for use in documentation examples")]},
            {"id": "C-011", "criterio": "Público", "valor": "x", "evidencias": [ev("/latin", "autorização emitida pelo órgão executivo de trânsito")]},
            {"id": "C-012", "criterio": "Público", "valor": "x", "evidencias": [ev("/sujo", "vigência inicial de 12 meses")]},
            {"id": "C-013", "criterio": "Escala", "valor": "120", "evidencias": [ev("/b", "atende 120 clientes"), ev("/b", "atende 120 clientes", l2)]},
            {"id": "C-014", "criterio": "Público", "valor": "x", "status": "CONFIRMADO", "evidencias": [ev("/b", "120 clientes no Brasil")]},
            {"id": "C-015", "criterio": "Público", "valor": "x", "status": "CONFIRMADO", "verificacao": "VERIFICADO", "evidencias": [ev("/b", "120 clientes no Brasil")]},
            {"id": "C-016", "criterio": "Público", "valor": "x", "evidencias": [ev("/lenta", "qualquer")]},
            {"id": "C-008", "criterio": "Público", "valor": "x", "tipo": "inferencia", "apoia": ["C-999"], "evidencias": [ev("/b", "120 clientes no Brasil")]},
        ]},
        {"entidade": "Sem prova", "grupo": "B", "afirmacoes": []},
        {"entidade": "teste", "grupo": "C", "atividade": ev("/a", "pequenas empresas"),
         "busca_negativa": {"buscas": ["x"], "achados": [ev("/b", "a empresa foi vendida em 2024")]}, "afirmacoes": []},
    ]
    pasta = tempfile.mkdtemp()
    leitor = Leitor(arquivo=pasta); leitor.espera = 0.5
    r = verificar(fichas, relatorio="Recomendação 1 [C-001] [C-050]", leitor=leitor)
    got = {(a["id"], a["problema"]) for a in r["achados"]}
    esperado = {("C-002", "TRECHO_AUSENTE"), ("C-003", "LINK_QUEBRADO"), ("C-004", "CRITICO_SEM_2_DOMINIOS"),
                ("C-006", "SEM_LINK_OU_TRECHO"), ("C-007", "BLOQUEADO"), ("C-008", "INFERENCIA_CITA_ID_INEXISTENTE"),
                ("C-050", "RELATORIO_CITA_ID_INEXISTENTE"), ("C-009", "TRECHO_AUSENTE"), ("C-013", "POSSIVEL_COPIA"),
                ("C-014", "CONFIRMADO_SEM_VERIFICADOR"), ("Sem prova", "SEM_PROVA_DE_ATIVIDADE"),
                ("Sem prova", "SEM_BUSCA_NEGATIVA"), ("teste", "ENTIDADE_DUPLICADA"),
                ("BUSCA NEGATIVA teste", "TRECHO_AUSENTE"), ("C-016", "SEM_RESPOSTA")}
    assert esperado <= got, f"faltou: {esperado - got}"
    limpos = ("C-001", "C-005", "C-010", "C-011", "C-012", "C-015", "ATIVIDADE Teste", "ATIVIDADE teste")
    assert not any(i in limpos for i, _ in got), f"falso positivo: {got}"
    assert r["veredito"] == "REPROVADO"
    assert conferir_trecho("planos a partir de R$ 4.900 mensais para pequenas empresas", paginas["/a"]) == "TRECHO_PARCIAL"
    assert json.load(open(os.path.join(pasta, "indice.json"))), "cópia das páginas não foi salva"
    casos = len([a for f in fichas for a in f["afirmacoes"]]) + 4
    js = {"entidade": "JS", **ok, "afirmacoes": [{"id": "C-020", "criterio": "Público", "valor": "x",
                                                  "evidencias": [ev("/js", "Cadastro aberto desde marco de 2026")]}]}
    sem = {(a["id"], a["problema"]) for a in verificar([js])["achados"]}
    assert ("C-020", "PAGINA_VAZIA_OU_JS") in sem, sem
    msg_js = "navegador não testado (Chrome não encontrado)"
    if achar_chrome():
        com = {(a["id"], a["problema"]) for a in verificar([js], leitor=Leitor(navegador=True))["achados"]}
        assert not any(i == "C-020" for i, _ in com), f"navegador não leu a página JS: {com}"
        msg_js = "página JS lida pelo navegador"
    srv.shutdown()
    shutil.rmtree(pasta, ignore_errors=True)
    print(f"AUTOTESTE OK: {len(esperado)} defeitos plantados, {len(esperado)} encontrados, 0 falso positivo em {casos + 1} casos; cópia das páginas salva; {msg_js}")


if __name__ == "__main__":
    if "--autoteste" in sys.argv:
        autoteste(); sys.exit(0)
    opcoes_com_valor = {"--relatorio", "--arquivo"}
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] not in opcoes_com_valor]
    if not args:
        print(__doc__); sys.exit(2)
    valor = lambda op: sys.argv[sys.argv.index(op) + 1] if op in sys.argv else None
    fichas = json.load(open(args[0], encoding="utf-8"))
    fichas = [fichas] if isinstance(fichas, dict) else fichas  # aceita uma ficha solta
    rel = open(valor("--relatorio"), encoding="utf-8").read() if valor("--relatorio") else None
    leitor = Leitor(navegador="--navegador" in sys.argv, arquivo=valor("--arquivo"))
    r = verificar(fichas, rel, offline="--offline" in sys.argv, leitor=leitor)
    saida = args[0].rsplit(".", 1)[0] + "-verificacao.json"
    json.dump(r, open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(r["veredito"])
    for k, v in r["portoes"].items():
        print(f"  {k}: {v[0]}/{v[1]}" if isinstance(v, tuple) else f"  {k}: {v}")
    print(f"  Achados: {len(r['achados'])} (detalhes em {saida})")
    sys.exit({"APROVADO": 0, "REPROVADO": 1}.get(r["veredito"], 3))
