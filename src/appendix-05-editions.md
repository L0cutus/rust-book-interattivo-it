## Appendice E: Edizioni {#appendix-e-editions}

Nel Capitolo 1, hai visto che `cargo new` aggiunge un po' di metadati al tuo file _Cargo.toml_ riguardo a un'edizione. Questo appendice spiega cosa significa!

Il linguaggio e il compilatore Rust hanno un ciclo di rilascio di sei settimane, il che significa che gli utenti ricevono un flusso costante di nuove funzionalità. Altri linguaggi di programmazione rilasciano modifiche più grandi meno spesso; Rust rilascia aggiornamenti più piccoli più frequentemente. Dopo un po', tutte queste piccole modifiche si accumulano. Ma da un rilascio all'altro, può essere difficile guardarsi indietro e dire: “Wow, tra Rust 1.10 e Rust 1.31, Rust è cambiato molto!”

Circa ogni tre anni, il team di Rust produce una nuova _edizione_ di Rust. Ogni edizione riunisce le funzionalità che sono state introdotte in un pacchetto chiaro con documentazione e strumenti completamente aggiornati. Le nuove edizioni vengono rilasciate come parte del normale processo di rilascio di sei settimane.

Le edizioni servono a scopi diversi per persone diverse:

- Per gli utenti attivi di Rust, una nuova edizione riunisce le modifiche incrementali in un pacchetto facile da comprendere.
- Per i non utenti, una nuova edizione segnala che sono state introdotte alcune importanti innovazioni, che potrebbero rendere Rust degno di un'altra occhiata.
- Per chi sviluppa Rust, una nuova edizione fornisce un punto di raccolta per il progetto nel suo complesso.

Al momento della stesura di questo testo, sono disponibili quattro edizioni di Rust: Rust 2015, Rust 2018, Rust 2021 e Rust 2024. Questo libro è scritto utilizzando gli idiomi dell'edizione Rust 2024.

La chiave `edition` in _Cargo.toml_ indica quale edizione il compilatore dovrebbe usare per il tuo codice. Se la chiave non esiste, Rust usa `2015` come valore dell'edizione per motivi di compatibilità con le versioni precedenti.

Ogni progetto può scegliere di utilizzare un'edizione diversa dall'edizione predefinita 2015. Le edizioni possono contenere modifiche incompatibili, come l'inclusione di una nuova parola chiave che entra in conflitto con gli identificatori nel codice. Tuttavia, a meno che tu non scelga di adottare tali modifiche, il tuo codice continuerà a compilarsi anche quando aggiorni la versione del compilatore Rust che utilizzi.

Tutte le versioni del compilatore Rust supportano qualsiasi edizione esistente prima del rilascio di quel compilatore, e possono collegare insieme crate di qualsiasi edizione supportata. Le modifiche dell'edizione influenzano solo il modo in cui il compilatore analizza inizialmente il codice. Pertanto, se stai usando Rust 2015 e una delle tue dipendenze usa Rust 2018, il tuo progetto si compilerà e sarà in grado di usare quella dipendenza. Funziona anche la situazione opposta, in cui il tuo progetto usa Rust 2018 e una dipendenza usa Rust 2015.

Per essere chiari: la maggior parte delle funzionalità sarà disponibile in tutte le edizioni. Gli sviluppatori che utilizzano qualsiasi edizione di Rust continueranno a vedere miglioramenti man mano che vengono effettuate nuove versioni stabili. Tuttavia, in alcuni casi, principalmente quando vengono aggiunte nuove parole chiave, alcune nuove funzionalità potrebbero essere disponibili solo nelle edizioni successive. Dovrai cambiare edizione se vuoi sfruttare tali funzionalità.

Per maggiori dettagli, vedi [_The Rust Edition Guide_][edition-guide]. Questo è un libro completo che elenca le differenze tra le edizioni e spiega come aggiornare automaticamente il tuo codice a una nuova edizione tramite `cargo fix`.

[edition-guide]: https://doc.rust-lang.org/stable/edition-guide
