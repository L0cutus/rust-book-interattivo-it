# Il linguaggio di programmazione Rust — edizione interattiva, in italiano

**Leggi online:** https://l0cutus.github.io/rust-book-interattivo-it/

Questa è una traduzione italiana **automatica e non ufficiale** dell'edizione interattiva del
Rust Book curata dalla Brown University (https://rust-book.cs.brown.edu/), quella con i **quiz**
e i **diagrammi della memoria** (Aquascope). Non è affiliata alla Brown University né al progetto Rust.

## Com'è stata fatta

- Il testo è stato tradotto il 5 dicembre 2026 con un modello linguistico **locale**
  (Qwen3.8 Flash-Next, quantizzato IQ3_XXS), un file alla volta: 121 capitoli e 93 quiz.
- Ogni file tradotto è stato verificato in automatico: blocchi di codice, direttive mdBook,
  link e tag HTML devono essere identici all'originale. Quando il modello li aveva toccati,
  sono stati rimessi quelli originali. **Il codice degli esempi è quindi identico all'inglese.**
- Sono tradotti: testo, titoli, didascalie degli esempi, quiz e le scritte dell'interfaccia dei quiz.
- **Non c'è ancora stata una revisione umana completa.** Il testo è comprensibile ma a tratti
  letterale. Correzioni benvenute: apri una *issue* o una *pull request*.

La storia del repository ha due passi: il primo commit è l'originale inglese senza modifiche,
il secondo la traduzione. `git diff HEAD~1` mostra esattamente cosa è cambiato.

## Struttura

- `src/` — i capitoli in Markdown (tradotti)
- `quizzes/` — i quiz in TOML (tradotti)
- `traduzione/` — gli script usati per tradurre e per adattare il sito
- il resto è identico all'originale (vedi `README.md`, in inglese)

## Costruire il sito

Servono gli stessi strumenti dell'originale (vedi `README.md` e `.github/workflows/main.yml`):
mdBook 0.5.2, mdbook-quiz 0.5.0, mdbook-aquascope 0.4.0 con la toolchain `nightly-2026-05-01`
e i plugin di `packages/mdbook-trpl`. Poi:

```bash
mdbook build -d build
python3 traduzione/traduci_quiz_ui.py build   # traduce le scritte dell'interfaccia dei quiz
```

Il pulsante di feedback verso i ricercatori della Brown è disattivato in questa copia.

## Licenza

Come l'originale: MIT oppure Apache-2.0, a scelta (vedi `LICENSE-MIT`, `LICENSE-APACHE`, `COPYRIGHT`).
Testo originale © gli autori di "The Rust Programming Language" e la Brown University.
