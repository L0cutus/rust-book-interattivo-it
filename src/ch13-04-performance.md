<!-- Old headings. Do not remove or links may break. -->

<a id="comparing-performance-loops-vs-iterators"></a>

## Prestazioni: cicli vs iteratori {#performance-in-loops-vs-iterators}

Per decidere se usare i cicli o gli iteratori, devi sapere quale implementazione è più veloce: la versione della funzione `search` con un ciclo `for` esplicito o la versione che utilizza gli iteratori.

Abbiamo eseguito un benchmark caricando l'intero contenuto di _Le avventure di Sherlock Holmes_ di Sir Arthur Conan Doyle in una `String` e cercando la parola _the_ nel testo. Ecco i risultati del benchmark per la versione di `search` che utilizza il ciclo `for` e per quella che utilizza gli iteratori:

```text
test bench_search_for  ... bench:  19,620,300 ns/iter (+/- 915,700)
test bench_search_iter ... bench:  19,234,900 ns/iter (+/- 657,200)
```

Le due implementazioni hanno prestazioni simili! Non spiegheremo qui il codice del benchmark perché lo scopo non è dimostrare che le due versioni sono equivalenti, ma avere un'idea generale di come queste due implementazioni si confrontino in termini di prestazioni.

Per un benchmark più completo, dovresti verificare l'utilizzo di vari testi di diverse dimensioni come `contents`, diverse parole e parole di diversa lunghezza come `query`, e ogni sorta di altre varianti. Il punto è questo: gli iteratori, sebbene siano un'astrazione di alto livello, vengono compilati in codice sostanzialmente identico a quello che avresti scritto tu stesso a basso livello. Gli iteratori sono una delle _astrazioni a costo zero_ di Rust, il che significa che l'uso dell'astrazione non impone alcun overhead aggiuntivo in fase di esecuzione. Questo è analogo a come Bjarne Stroustrup, il progettista e implementatore originale di C++, definisce il "zero-overhead" nel suo keynote ETAPS del 2012 intitolato “Foundations of C++”:

> In generale, le implementazioni C++ rispettano il principio di zero-overhead: ciò che non usi, non lo paghi. E inoltre: ciò che usi, non potresti scriverlo a mano in modo migliore.

In molti casi, il codice Rust che utilizza gli iteratori viene compilato nello stesso assembly che scriveresti a mano. Ottimizzazioni come l'unrolling dei cicli e l'eliminazione dei controlli dei limiti nell'accesso agli array vengono applicate e rendono il codice risultante estremamente efficiente. Ora che lo sai, puoi usare iteratori e closure senza timore! Rendono il codice più simile a quello di alto livello, ma non impongono alcuna penalità di prestazioni in fase di esecuzione per farlo.

## Riepilogo {#summary}

Le closure e gli iteratori sono funzionalità di Rust ispirate alle idee dei linguaggi di programmazione funzionali. Contribuiscono alla capacità di Rust di esprimere chiaramente idee di alto livello con prestazioni di basso livello. Le implementazioni delle closure e degli iteratori sono tali da non influire sulle prestazioni in fase di esecuzione. Questo fa parte dell'obiettivo di Rust di fornire astrazioni a costo zero.

Ora che abbiamo migliorato l'espressività del nostro progetto I/O, diamo un'occhiata ad alcune altre funzionalità di `cargo` che ci aiuteranno a condividere il progetto con il mondo.
