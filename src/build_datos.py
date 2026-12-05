#!/usr/bin/env python3
"""Genera los datos del Simulador PY y los mete en index.html (línea `const DATA = ...;`).

Uso:  python3 src/build_datos.py [CARPETA_BANCO]
CARPETA_BANCO = carpeta `Patron de Yate/Claude/banco` (por defecto la del proyecto).
Re-ejecutable: cuando el banco se corrija o crezca, basta con volver a lanzarlo y subir la versión de sw.js.

Reglas de inclusión (ver LEEME.md):
- Marina Mercante (k=D): todas las del banco salvo `revisar_ocr` (escaneo con símbolos dudosos, pendiente de corregir)
  y `av` (el tribunal dio por buenas varias respuestas).
- CCAA: solo `oficial` con respuesta (`a`) y no anuladas. Se fusionan duplicados dentro de cada comunidad.
- Banderas que pasan a la app: `ocr` (texto de escaneo), `img` (la original llevaba figura), `anexo` (usa anuario u otro anexo:
  no entra en el examen mezclado), `n` (nota de la extracción).
"""
import json, os, re, sys, unicodedata, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BANCO = sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/Patron de Yate/Claude/banco"
CCAA = [("GAL", "galicia"), ("AND", "andalucia"), ("BAL", "baleares"), ("EUS", "euskadi"), ("MUR", "murcia"), ("CAN", "canarias")]
# Arreglos de texto puntuales (ruido de OCR al principio del enunciado)
FIX = {"2017-06-01-6": ("^.*?(?=Las balsas salvavidas)", "")}

def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9]+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()

def key(q): return norm(q["q"]) + "|" + "|".join(sorted(norm(o) for o in q["o"]))

def slim(q, k):
    r = {"id": q["id"], "t": q["t"], "q": q["q"].strip(), "o": [o.strip() for o in q["o"]], "a": q["a"], "k": k, "s": q.get("s", [])}
    for f in ("ocr", "img", "anexo"):
        if q.get(f): r[f] = 1
    nota = (q.get("nota") or "").strip()
    if q.get("dudoso") and k != "D": nota = (nota + " " + q["dudoso"]).strip()
    if nota: r["n"] = nota
    return r

log = []
Q, T = [], []
# ---- Marina Mercante ----
d = json.load(open(os.path.join(BANCO, "preguntas_py.json")))
keep = set(); drop = collections.Counter(); seen_ids = collections.Counter()
for q in d["Q"]:
    seen_ids[q["id"]] += 1
    if seen_ids[q["id"]] > 1:  # id repetido en el banco: la segunda se queda solo en práctica, con otro id
        q = dict(q, id=q["id"] + "-dup" + str(seen_ids[q["id"]])); log.append("AVISO id repetido en el banco: " + q["id"])
    if q.get("revisar_ocr"): drop["revisar_ocr (pendiente de corregir)"] += 1; continue
    if q.get("av"): drop["varias respuestas válidas"] += 1; continue
    if len(q["o"]) != 4 or q.get("a") is None: drop["formato"] += 1; continue
    r = slim(q, "D")
    if q["id"] in FIX:
        pat, rep = FIX[q["id"]]; r["q"] = re.sub(pat, rep, r["q"]); r.pop("n", None)
    Q.append(r); keep.add(q["id"])
for t in d["T"]:
    ids = [i for i in t["ids"] if i in keep]
    if ids: T.append({"name": "Marina Mercante · " + t["name"], "k": "D", "ids": ids, "n": len(ids), "full": t.get("n", len(t["ids"]))})
log.append(f"D: {len(keep)} de {len(d['Q'])} · fuera: {dict(drop)}")

# ---- Comunidades autónomas ----
for k, f in CCAA:
    p = os.path.join(BANCO, "ccaa", f"preguntas_py_{f}.json")
    if not os.path.exists(p): continue
    c = json.load(open(p)); drop = collections.Counter(); groups = collections.OrderedDict()
    for q in c["Q"]:
        if not q.get("oficial"): drop["sin respuesta oficial"] += 1; continue
        if q.get("a") is None: drop["sin respuesta"] += 1; continue
        if q.get("anulada"): drop["anulada"] += 1; continue
        if len(q["o"]) != 4: drop["formato"] += 1; continue
        groups.setdefault(key(q), []).append(q)
    idof = {}; n0 = len(Q); conflict = 0
    for g in groups.values():
        answers = {norm(x["o"][x["a"]]) for x in g}
        if len(answers) > 1:
            conflict += 1
            for x in g: drop["respuestas distintas entre convocatorias"] += 1
            continue
        r = slim(g[0], k); s = []
        for x in g:
            for v in x.get("s", []):
                if v not in s: s.append(v)
            idof[x["id"]] = r["id"]
        r["s"] = s; Q.append(r)
    for t in c["T"]:
        ids = []
        for i in t["ids"]:
            if i in idof and idof[i] not in ids: ids.append(idof[i])
        if ids: T.append({"name": t["name"], "k": k, "ids": ids, "n": len(ids), "full": t.get("n", len(t["ids"]))})
    log.append(f"{k}: {len(Q)-n0} únicas de {len(c['Q'])} · fuera: {dict(drop)}")

ids = [q["id"] for q in Q]; dup=[i for i,c in collections.Counter(ids).items() if c>1]; assert not dup, dup[:5]
data = {"Q": Q, "T": T, "built": __import__("datetime").date.today().isoformat()}
line = "const DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";"
html_p = os.path.join(ROOT, "index.html"); html = open(html_p, encoding="utf-8").read().split("\n")
idx = [i for i, l in enumerate(html) if l.startswith("const DATA = ")]
assert len(idx) == 1, "no encuentro la línea const DATA en index.html"
html[idx[0]] = line
open(html_p, "w", encoding="utf-8").write("\n".join(html))
print("\n".join(log)); print("Total", len(Q), "preguntas ·", len(T), "exámenes reales ·", round(len(line)/1e6, 2), "MB")
