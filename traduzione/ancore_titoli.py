#!/usr/bin/env python3
"""Aggiunge {#id-inglese} ai titoli tradotti, cosi' i link interni puntano ancora alla sezione giusta.
Accoppia per posizione i titoli dell'originale (upstream/src) e della traduzione (it/src);
l'id e' quello che mdBook genera dal titolo inglese, verificato sul sito inglese (build-en). Idempotente."""
import re, sys
from pathlib import Path
B = Path.home() / "sviluppo/rust-book-it"
UP, IT, EN = B / "upstream/src", B / "it/src", B / "build-en"
TIT = re.compile(r"^((?:>\s*)*)(#{1,6}) (.*?)(\s*\{#[^}]*\})?\s*$")
prova = "--prova" in sys.argv

def senza_commenti(righe):
    """Svuota le righe dentro i commenti HTML (lasciando il numero di righe uguale)."""
    out, dentro = [], False
    for r in righe:
        if dentro:
            out.append(""); dentro = "-->" not in r; continue
        if r.lstrip().startswith("<!--") and "-->" not in r:
            out.append(""); dentro = True; continue
        out.append(r)
    return out

def titoli(righe):
    out, rec = [], None
    for i, r in enumerate(senza_commenti(righe)):
        m = re.match(r"^(?:>\s*)*(`{3,}|~{3,})", r)
        if m:
            f = m.group(1)
            if rec is None: rec = f
            elif f[0] == rec[0] and len(f) >= len(rec): rec = None
            continue
        if rec is None and TIT.match(r):
            out.append(i)
    return out

def slug(testo):
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)|\[([^\]]*)\]\[[^\]]*\]", lambda m: m.group(1) or m.group(2) or "", testo)
    parti = re.split(r"(`[^`]*`)", t)   # dentro il codice `Option<T>` i < > restano testo
    t = "".join(x[1:-1] if x.startswith("`") else re.sub(r"<[^>]+>", "", x) for x in parti)
    t = re.sub(r"(?<!\w)_([^_]+)_(?!\w)", r"\1", t).replace("*", "")
    return "".join(c for c in t.strip().lower().replace(" ", "-") if c.isalnum() or c in "-_")

tot = mod = 0
for md in sorted(IT.glob("*.md")):
    up, html = UP / md.name, EN / (md.stem + ".html")
    if not up.exists() or not html.exists(): continue
    ids = set(re.findall(r'<h[1-6] id="([^"]+)"', html.read_text()))
    ru, ri = up.read_text().split("\n"), md.read_text().split("\n")
    tu, ti = titoli(ru), titoli(ri)
    if len(tu) != len(ti):
        print(f"SALTO {md.name}: {len(tu)} titoli originali, {len(ti)} tradotti"); continue
    for a, b in zip(tu, ti):
        mu, mi = TIT.match(ru[a]), TIT.match(ri[b])
        if mu.group(2) != mi.group(2): print(f"SALTO {md.name}:{b+1} livello"); continue
        hid = mu.group(4).strip()[2:-1] if mu.group(4) else slug(mu.group(3))
        if hid not in ids: continue          # non e' un vero titolo (es. riga di codice)
        tot += 1
        nuovo = f"{mi.group(1)}{mi.group(2)} {mi.group(3)} {{#{hid}}}"
        if nuovo != ri[b]: ri[b] = nuovo; mod += 1
    if not prova: md.write_text("\n".join(ri))
print(f"titoli: {tot}, modificati: {mod}{' (prova)' if prova else ''}")
