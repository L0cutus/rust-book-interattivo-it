#!/usr/bin/env python3
"""Aggiunge a it/ l'avviso di traduzione non ufficiale (book.toml + pagina del titolo). Idempotente."""
from pathlib import Path

IT = Path.home() / "sviluppo/rust-book-it/it"
REPO = "https://github.com/L0cutus/rust-book-interattivo-it"

p = IT / "book.toml"
s = p.read_text()
if "avviso-traduzione.js" not in s:
    s = s.replace('  "ferris.js",\n', '  "ferris.js",\n  "avviso-traduzione.js",\n', 1)
s = s.replace('git-repository-url = "https://github.com/cognitive-engineering-lab/rust-book"',
              f'git-repository-url = "{REPO}"')
p.write_text(s)

NOTA = f"""> **Nota sulla traduzione.** Questa è una traduzione italiana **automatica e non ufficiale**
> dell'edizione interattiva della Brown University (<https://rust-book.cs.brown.edu/>), con quiz e
> diagrammi della memoria. È stata prodotta con un modello linguistico locale e non è ancora stata
> rivista a mano: il codice degli esempi è identico all'originale, ma nel testo possono esserci
> imprecisioni. Non è affiliata alla Brown University né al progetto Rust.
> Segnalazioni e correzioni: <{REPO}/issues>. Licenza: MIT / Apache-2.0, come l'originale.

"""
p = IT / "src/title-page.md"
s = p.read_text()
if "Nota sulla traduzione" not in s:
    i = s.index("\n", s.index("# ")) + 1
    s = s[:i] + "\n" + NOTA + s[i:].lstrip("\n")
    p.write_text(s)
print("ok")
