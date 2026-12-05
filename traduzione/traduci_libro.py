#!/usr/bin/env python3
"""Traduce in italiano il Rust Book (versione Brown) con il modello locale di pc-fisso.

Legge da  upstream/src/*.md  e  upstream/quizzes/*.toml
Scrive in it/src/*.md        e  it/quizzes/*.toml   (it/ = copia di upstream senza .git)

- una richiesta alla volta (lascia libero l'altro slot)
- ogni file tradotto viene verificato; fino a 3 tentativi, poi resta in inglese
- riprendibile: i file gia' fatti e verificati vengono saltati (stato in it/.stato-traduzione.json)
- avanzamento in traduzione.log

Uso: traduci_libro.py [--solo-quiz | --solo-md] [--prova N]
"""
import json, os, re, sys, time, tomllib, urllib.request
from pathlib import Path

RADICE = Path.home() / "sviluppo/rust-book-it"
SRC = RADICE / "upstream"
DST = RADICE / "it"
STATO = DST / ".stato-traduzione.json"
LOG = RADICE / "traduzione.log"
URL = "http://127.0.0.1:43651/v1/chat/completions"
TENTATIVI = 3

GLOSSARIO = """Glossario (rispettalo sempre):
- ownership resta "ownership"; owner -> "proprietario"
- borrowing -> "prestito (borrowing)" la prima volta in un capitolo, poi "prestito"; borrow checker resta "borrow checker"
- reference -> "riferimento"; lifetime resta "lifetime"
- trait, crate, shadowing, closure, struct, enum, slice, iterator->"iteratore", stack, heap, macro restano come sono (closure al plurale "closure")
- scope -> "ambito (scope)" la prima volta in un capitolo, poi "ambito"
- mutable -> "mutabile"; immutable -> "immutabile"; undefined behavior -> "comportamento indefinito"
- Rustacean -> "Rustacean"; Ferris resta "Ferris"
- Dai del tu al lettore. Italiano chiaro e naturale, non letterale."""

SISTEMA_MD = f"""Sei un traduttore tecnico esperto. Traduci in italiano il documento Markdown che ricevi, \
una parte del libro "The Rust Programming Language".

Regole obbligatorie:
- Traduci SOLO il testo in prosa, i titoli, le voci di elenco, le note e le didascalie.
- NON modificare in alcun modo: i blocchi di codice delimitati da ``` (comprese le righe ```rust e simili), \
le direttive {{{{#...}}}}, i tag HTML e i loro attributi, i commenti <!-- ... -->, gli URL e le ancore dei link, \
il testo tra `apici inversi`.
- Nei link [testo](destinazione) traduci il testo ma lascia identica la destinazione; nei link di riferimento \
[testo][etichetta] lascia identica l'etichetta; le righe di definizione [etichetta]: url restano identiche.
- Mantieni la stessa struttura di titoli, elenchi, citazioni (>) e righe vuote.
{GLOSSARIO}
- Rispondi SOLO con il documento tradotto, senza commenti e senza racchiuderlo in ``` ."""

SISTEMA_QUIZ = f"""Sei un traduttore tecnico esperto. Ricevi un file TOML con le domande di un quiz \
del libro "The Rust Programming Language". Traducilo in italiano.

Regole obbligatorie:
- Traduci SOLO il testo per il lettore nei campi prompt.prompt, prompt.distractors, prompt.choices, context, \
e answer.answer SOLO se la domanda e' di tipo MultipleChoice.
- NON tradurre e lascia IDENTICO: id, type, prompt.program, prompt.response, answer.doesCompile, answer.lineNumber, \
answer.stdout, answer.position, answer.answer delle domande che NON sono MultipleChoice, ogni blocco di codice, \
il testo tra `apici inversi`.
- Il risultato deve essere TOML valido: stesse chiavi, stesso ordine, stesse virgolette.
{GLOSSARIO}
- Rispondi SOLO con il file TOML tradotto, senza commenti e senza racchiuderlo in ``` ."""


def log(msg):
    riga = time.strftime("%H:%M:%S ") + msg
    print(riga, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(riga + "\n")


def chiedi(sistema, testo):
    corpo = {
        "model": "local-default",
        "messages": [{"role": "system", "content": sistema},
                     {"role": "user", "content": testo}],
        "temperature": 0.2,
        "max_tokens": 32000,
        "chat_template_kwargs": {"enable_thinking": False},
    }
    req = urllib.request.Request(URL, json.dumps(corpo).encode(),
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=3600) as r:
        d = json.load(r)
    out = d["choices"][0]["message"]["content"]
    if d["choices"][0].get("finish_reason") == "length":
        raise ValueError("risposta troncata (max_tokens)")
    return out


def pulisci(t, lingua):
    t = t.strip()
    t = re.sub(rf"^```({lingua})?\n(.*)\n```$", r"\2", t, flags=re.S)
    return t + "\n"


# ---------- controlli Markdown ----------
BLOCCO = re.compile(r"^```.*?^```", re.S | re.M)
TAG = re.compile(r"</?[a-zA-Z][^>]*>")
ATTR_TESTO = ("caption", "alt", "title")   # attributi che il lettore vede: possono essere tradotti

def _fuori_blocchi(t):
    return BLOCCO.sub("", t)

def _scheletro_tag(tag):
    """Il tag senza il testo degli attributi visibili (didascalie ecc.)."""
    for a in ATTR_TESTO:
        tag = re.sub(rf'(\b{a}=")[^"]*(")', r"\1\2", tag)
    return tag

def ripara_md(o, t):
    """Rimette al loro posto i blocchi di codice originali e ripristina i tag HTML,
    tenendo solo il testo tradotto di caption/alt/title. Se i conteggi non tornano, non tocca niente."""
    bo, bt = BLOCCO.findall(o), BLOCCO.findall(t)
    if len(bo) == len(bt):
        it = iter(bo)
        t = BLOCCO.sub(lambda m: next(it), t)
    # tag HTML fuori dai blocchi, per posizione
    seg_o = BLOCCO.split(o)
    to = [m for s in seg_o for m in TAG.findall(s)]
    pezzi = re.split(r"(^```.*?^```)", t, flags=re.S | re.M)
    tt = [m for p in pezzi if not p.startswith("```") for m in TAG.findall(p)]
    if len(to) == len(tt):
        it = iter(to)
        def sistema(m):
            orig = next(it)
            trad = m.group(0)
            return trad if _scheletro_tag(orig) == _scheletro_tag(trad) else orig
        pezzi = [p if p.startswith("```") else TAG.sub(sistema, p) for p in pezzi]
        t = "".join(pezzi)
    # destinazioni dei link ](...) fuori dai blocchi, per posizione: il testo del link resta tradotto
    LINK = re.compile(r"\]\(([^)\s]+)\)")
    lo = [m for s in BLOCCO.split(o) for m in LINK.findall(s)]
    pezzi = re.split(r"(^```.*?^```)", t, flags=re.S | re.M)
    lt = [m for p in pezzi if not p.startswith("```") for m in LINK.findall(p)]
    if len(lo) == len(lt):
        it = iter(lo)
        pezzi = [p if p.startswith("```") else LINK.sub(lambda m: f"]({next(it)})", p) for p in pezzi]
        t = "".join(pezzi)
    return t

def controlli_md(o, t):
    errori = []
    def conf(nome, a, b):
        if sorted(a) != sorted(b):
            spariti = [x for x in a if x not in b][:2]
            errori.append(f"{nome} {len(a)}->{len(b)} es. {spariti!r:.160}")
    conf("blocchi", BLOCCO.findall(o), BLOCCO.findall(t))
    conf("direttive", re.findall(r"\{\{#[^}]*\}\}", o), re.findall(r"\{\{#[^}]*\}\}", t))
    fo, ft = _fuori_blocchi(o), _fuori_blocchi(t)
    inl = re.compile(r"(`+)(.+?)\1")
    # ogni pezzo di codice originale deve esserci ancora (ripetizioni ed extra ammessi).
    # Si ignorano i falsi pezzi nati da apici accoppiati male (iniziano o finiscono con uno spazio).
    pulito = lambda s: {m.group(0) for m in inl.finditer(s)
                        if not (m.group(2).startswith(" ") or m.group(2).endswith(" "))
                        or m.group(1) != "`"}
    mancano = [x for x in sorted(pulito(fo)) if x not in ft]
    if mancano:
        errori.append(f"codice-inline mancante {mancano[:3]!r:.160}")
    dest = lambda s: (re.findall(r"\]\(([^)\s]+)\)", s)
                      + [f"[{e}]: {u}" for e, u in re.findall(r"^\[([^\]^][^\]]*)\]:\s*(\S+)", s, re.M)])
    conf("link", dest(fo), dest(ft))
    conf("html", [_scheletro_tag(x) for x in TAG.findall(fo)], [_scheletro_tag(x) for x in TAG.findall(ft)])
    # i commenti HTML sono invisibili: basta che ci siano tutti (il testo puo' essere tradotto)
    if len(re.findall(r"<!--.*?-->", fo, re.S)) != len(re.findall(r"<!--.*?-->", ft, re.S)):
        errori.append("commenti HTML mancanti")
    po = len([p for p in re.split(r"\n\s*\n", o) if p.strip()])
    pt = len([p for p in re.split(r"\n\s*\n", t) if p.strip()])
    if abs(po - pt) > max(2, po // 20):
        errori.append(f"paragrafi {po}->{pt}")
    if len(t.split()) < 0.7 * len(o.split()):
        errori.append(f"testo troppo corto {len(o.split())}->{len(t.split())} parole")
    return errori


# ---------- controlli quiz ----------
TRADUCIBILI = {"prompt.prompt", "prompt.distractors", "prompt.choices", "context"}

def _piatto(d, pre=""):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(_piatto(v, f"{pre}{k}."))
        else:
            out[f"{pre}{k}"] = v
    return out

def _inline(v):
    s = json.dumps(v, ensure_ascii=False)
    s = re.sub(r"```.*?```", "", s, flags=re.S)
    return sorted({m.group(0) for m in re.finditer(r"(`+)(.+?)\1", s)})

def controlli_quiz(o, t):
    try:
        qo = tomllib.loads(o).get("questions", [])
        qt = tomllib.loads(t).get("questions", [])
    except Exception as e:
        return [f"TOML non valido: {e}"]
    errori = []
    if len(qo) != len(qt):
        return [f"domande {len(qo)}->{len(qt)}"]
    for a, b in zip(qo, qt):
        fa, fb = _piatto(a), _piatto(b)
        if set(fa) != set(fb):
            errori.append(f"chiavi diverse {a.get('id','?')[:8]}")
            continue
        for k, va in fa.items():
            libero = k in TRADUCIBILI or (k == "answer.answer" and a.get("type") == "MultipleChoice")
            if libero:
                # ogni pezzo di codice originale deve esserci ancora (extra ammessi);
                # i segnaposto tra < > possono essere tradotti (es. <the_string> -> <la_stringa>)
                vb = json.dumps(fb[k], ensure_ascii=False)
                senza_segnaposto = lambda s: re.sub(r"<[a-z_ ]+>", "<>", s)
                mancano = [x for x in _inline(va)
                           if x not in vb and senza_segnaposto(x) not in senza_segnaposto(vb)]
                if mancano:
                    errori.append(f"codice-inline {a.get('id','?')[:8]} {k} {mancano[:2]}")
            elif va != fb[k]:
                errori.append(f"campo fisso cambiato {a.get('id','?')[:8]} {k}")
    return errori


def traduci_file(rel, tipo, stato):
    sorgente = (SRC / rel).read_text(encoding="utf-8")
    if not sorgente.strip():
        stato[rel] = "vuoto"
        return
    sistema, lingua, controlli = ((SISTEMA_MD, "markdown|md", controlli_md) if tipo == "md"
                                  else (SISTEMA_QUIZ, "toml", controlli_quiz))
    ripara = ripara_md if tipo == "md" else (lambda o, t: t)
    # 1) prima prova a recuperare i tentativi gia' fatti (scarti/), senza usare il modello
    for vecchio in sorted((RADICE / "scarti").glob(rel.replace("/", "__") + ".t*")):
        trad = ripara(sorgente, pulisci(vecchio.read_text(encoding="utf-8"), lingua))
        if not controlli(sorgente, trad):
            (DST / rel).write_text(trad, encoding="utf-8")
            stato[rel] = "ok"
            log(f"OK   {rel} (recuperato da {vecchio.name}, senza modello)")
            return
    # 2) altrimenti chiede al modello
    for n in range(1, TENTATIVI + 1):
        t0 = time.time()
        try:
            trad = ripara(sorgente, pulisci(chiedi(sistema, sorgente), lingua))
            errori = controlli(sorgente, trad)
        except Exception as e:
            trad, errori = None, [f"eccezione: {e}"]
        dt = time.time() - t0
        if not errori:
            (DST / rel).write_text(trad, encoding="utf-8")
            stato[rel] = "ok"
            log(f"OK   {rel} ({len(sorgente.split())} parole, {dt:.0f}s, tentativo {n})")
            return
        log(f"RIPROVO {rel} tentativo {n}: {'; '.join(errori)[:300]}")
        if trad:
            (RADICE / "scarti").mkdir(exist_ok=True)
            (RADICE / "scarti" / (rel.replace("/", "__") + f".t{n}")).write_text(trad, encoding="utf-8")
    stato[rel] = "inglese"
    log(f"FALLITO {rel}: resta in inglese")


def main():
    args = sys.argv[1:]
    limite = int(args[args.index("--prova") + 1]) if "--prova" in args else None
    if not DST.exists():
        sys.exit(f"manca {DST}: crealo prima con rsync da upstream")
    stato = json.loads(STATO.read_text()) if STATO.exists() else {}
    lavori = []
    if "--solo-quiz" not in args:
        lavori += [(f"src/{p.name}", "md") for p in sorted((SRC / "src").glob("*.md"))]
    if "--solo-md" not in args:
        lavori += [(f"quizzes/{p.name}", "quiz") for p in sorted((SRC / "quizzes").glob("*.toml"))]
    da_fare = [(r, t) for r, t in lavori if stato.get(r) not in ("ok", "vuoto")]
    if limite:
        da_fare = da_fare[:limite]
    log(f"=== INIZIO: {len(da_fare)} file da tradurre (su {len(lavori)})")
    t0 = time.time()
    for i, (rel, tipo) in enumerate(da_fare, 1):
        log(f"[{i}/{len(da_fare)}] {rel}")
        traduci_file(rel, tipo, stato)
        STATO.write_text(json.dumps(stato, indent=1, ensure_ascii=False))
    conta = {v: list(stato.values()).count(v) for v in set(stato.values())}
    log(f"=== FINE in {(time.time()-t0)/60:.0f} min: {conta}")


if __name__ == "__main__":
    main()
