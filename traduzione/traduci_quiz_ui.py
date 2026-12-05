#!/usr/bin/env python3
"""Traduce in italiano le scritte dell'interfaccia dei quiz (mdbook-quiz 0.5.0) nel sito gia' costruito.
Da lanciare dopo ogni `mdbook build`.  Uso: traduci_quiz_ui.py <cartella-sito>
Ogni sostituzione e' un testo esatto del file compilato: se una non viene trovata lo dice
(succede se cambia la versione di mdbook-quiz)."""
import sys
from pathlib import Path

JS = [
    # intestazione e avvio
    ('"Question"," ",(e.attempt', '"Domanda"," ",(e.attempt'),
    ('" question",n.questions.length>1&&"s"', '" domand",n.questions.length>1?"e":"a"'),
    ('o.started=!0})},"Start")', 'o.started=!0})},"Inizia")'),
    ('"Why is this quiz fullscreen?"', '"Perché questo quiz è a schermo intero?"'),
    ('"We want to know how much you are learning that can be recalled without assistance. '
     'Please complete the quiz without re-reading the text, e.g. by opening it in another tab."',
     '"Serve a capire quanto ricordi senza aiuti: completa il quiz senza rileggere il testo, '
     'per esempio aprendolo in un\'altra scheda."'),
    # domande
    ('"Question ",r)', '"Domanda ",r)'),
    ('"Question ",e.substring(0,1)," has multiple parts.")', '"La domanda ",e.substring(0,1)," ha più parti.")'),
    ('" The box below contains the shared context for each part."',
     '" Il riquadro qui sotto contiene il contesto comune a tutte le parti."'),
    ('onClick:()=>T(!0)},"Submit")', 'onClick:()=>T(!0)},"Invia")'),
    ('"In 1-2 sentences, please explain why you picked this answer.',
     '"In 1-2 frasi, spiega perché hai scelto questa risposta.'),
    ('placeholder:"Write your answer here..."', 'placeholder:"Scrivi qui la risposta..."'),
    # domande "tracing" (il programma compila?)
    ('"Determine whether the program will pass the compiler. If it passes, write the expected output '
     'of the program if it were executed."',
     '"Stabilisci se il programma supera il compilatore. Se lo supera, scrivi l\'output che '
     'produrrebbe una volta eseguito."'),
    ('"This program:"', '"Questo programma:"'),
    ('"DOES compile"', '"compila"'),
    ('"does NOT compile"', '"NON compila"'),
    ('"The output of this program will be:"', '"L\'output di questo programma sarà:"'),
    ('placeholder:"Write the program\'s stdout here..."', 'placeholder:"Scrivi qui lo stdout del programma..."'),
    ('e.doesCompile?"does":"does not")," compile."', 'e.doesCompile?"compila":"NON compila"),"."'),
    ('"This program"," "', '"Questo programma"," "'),
    # riepilogo finale
    ('"Answer Review"', '"Riepilogo delle risposte"'),
    ('"You answered"," "', '"Risposte corrette:"," "'),
    ('" ","questions correctly."', '" ","."'),
    ('"You can either"," "', '"Puoi"," "'),
    ('"retry the quiz")," ","or"," "', '"rifare il quiz")," ","oppure"," "'),
    ('"see the correct answers"', '"vedere le risposte giuste"'),
    ('"You answered:"', '"Hai risposto:"'),
    ('"The correct answer is:"', '"La risposta giusta è:"'),
    ('`**Context**:', '`**Spiegazione**:'),
    # segnalazione errori (di solito nascosta)
    ('"h3",null,"Report a bug")', '"h3",null,"Segnala un errore")'),
    ('"If you found an issue in this question (e.g. a typo or an incorrect answer), please describe the issue and report it:"',
     '"Se hai trovato un problema in questa domanda (un refuso, una risposta sbagliata), descrivilo:"'),
]
CSS = [
    ('content:"✓ Correct"', 'content:"✓ Giusto"'),
    ('content:"✗ Incorrect"', 'content:"✗ Sbagliato"'),
]


def applica(percorso, sostituzioni):
    testo = percorso.read_text(encoding="utf-8")
    mancanti = 0
    for vecchio, nuovo in sostituzioni:
        n = testo.count(vecchio)
        if n == 0 and nuovo not in testo:
            print(f"  NON TROVATO in {percorso.name}: {vecchio[:70]}")
            mancanti += 1
        testo = testo.replace(vecchio, nuovo)
    percorso.write_text(testo, encoding="utf-8")
    return mancanti


def main():
    sito = Path(sys.argv[1])
    m = applica(sito / "quiz/quiz-embed.iife.js", JS)
    css = [p for p in (sito / "quiz").glob("*.css")]
    m += sum(applica(p, CSS) for p in css)
    print("Interfaccia quiz tradotta" + (f", {m} testi non trovati" if m else ": tutto trovato"))


if __name__ == "__main__":
    main()
