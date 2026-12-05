## Mettere tutto insieme: future, task e thread {#putting-it-all-together-futures-tasks-and-threads}

Come abbiamo visto nel [Capitolo 16][ch16]<!-- ignore -->, i thread offrono un approccio alla concorrenza. In questo capitolo ne abbiamo visto un altro: l'uso di `async` con future e stream. Se ti stai chiedendo quando scegliere un metodo rispetto all'altro, la risposta è: dipende! E in molti casi, la scelta non è tra thread _o_ async, ma piuttosto tra thread _e_ async.

Molti sistemi operativi forniscono modelli di concorrenza basati sui thread da decenni e, di conseguenza, molti linguaggi di programmazione li supportano. Tuttavia, questi modelli non sono privi di compromessi. Su molti sistemi operativi, ogni thread utilizza una quantità significativa di memoria. I thread sono inoltre un'opzione disponibile solo quando il sistema operativo e l'hardware li supportano. A differenza dei computer desktop e mobili più diffusi, alcuni sistemi embedded non hanno affatto un sistema operativo, e quindi non hanno nemmeno i thread.

Il modello async offre un diverso—e in ultima analisi complementare—insieme di compromessi. Nel modello async, le operazioni concorrenti non richiedono i propri thread. Possono invece essere eseguite su task, come quando abbiamo usato `trpl::spawn_task` per avviare un lavoro da una funzione sincrona nella sezione sugli stream. Un task è simile a un thread, ma invece di essere gestito dal sistema operativo, è gestito da codice a livello di libreria: il runtime.

C'è un motivo per cui le API per l'avvio dei thread e dei task sono così simili. I thread agiscono come un confine per insiemi di operazioni sincrone; la concorrenza è possibile _tra_ i thread. I task agiscono come un confine per insiemi di operazioni _asincrone_; la concorrenza è possibile sia _tra_ che _all'interno_ dei task, perché un task può passare da una future all'altra nel suo corpo. Infine, le future sono l'unità di concorrenza più granulare di Rust, e ogni future può rappresentare un albero di altre future. Il runtime—in particolare, il suo executor—gestisce i task, e i task gestiscono le future. In questo senso, i task sono simili a thread leggeri gestiti dal runtime, con capacità aggiuntive derivanti dall'essere gestiti da un runtime invece che dal sistema operativo.

Questo non significa che i task async siano sempre migliori dei thread (o viceversa). La concorrenza con i thread è in un certo senso un modello di programmazione più semplice rispetto alla concorrenza con `async`. Questo può essere un punto di forza o di debolezza. I thread sono in qualche modo "lancia e dimentica"; non hanno un equivalente nativo di una future, quindi semplicemente vengono eseguiti fino al completamento senza essere interrotti, se non dal sistema operativo stesso.

Si scopre inoltre che thread e task spesso funzionano molto bene insieme, perché i task possono (almeno in alcuni runtime) essere spostati tra i thread. In effetti, sotto il cofano, il runtime che abbiamo utilizzato—incluso le funzioni `spawn_blocking` e `spawn_task`—è multithreaded per impostazione predefinita! Molti runtime utilizzano un approccio chiamato _work stealing_ per spostare in modo trasparente i task tra i thread, in base a come i thread sono attualmente utilizzati, per migliorare le prestazioni complessive del sistema. Questo approccio richiede effettivamente thread _e_ task, e quindi anche future.

Quando pensi a quale metodo usare e quando, considera queste regole pratiche:

- Se il lavoro è _molto parallelizzabile_ (ovvero, limitato dalla CPU), come l'elaborazione di un grande volume di dati dove ogni parte può essere elaborata separatamente, i thread sono una scelta migliore.
- Se il lavoro è _molto concorrente_ (ovvero, limitato dall'I/O), come la gestione di messaggi provenienti da molte fonti diverse che possono arrivare a intervalli o velocità diverse, async è una scelta migliore.

E se hai bisogno sia di parallelismo che di concorrenza, non devi scegliere tra thread e async. Puoi usarli insieme liberamente, lasciando che ciascuno svolga il ruolo in cui eccelle. Ad esempio, la Lista 17-25 mostra un esempio abbastanza comune di questo tipo di miscela nel codice Rust reale.

<Listing number="17-25" caption="Invio di messaggi con codice bloccante in un thread e attesa dei messaggi in un blocco async" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-25/src/main.rs:all}}
```

</Listing>

Iniziamo creando un canale async, quindi avviamo un thread che assume la proprietà del lato mittente del canale usando la parola chiave `move`. All'interno del thread, inviamo i numeri da 1 a 10, dormendo per un secondo tra uno e l'altro. Infine, eseguiamo una future creata con un blocco async passato a `trpl::block_on`, proprio come abbiamo fatto per tutto il capitolo. In quella future, attendiamo quei messaggi, proprio come negli altri esempi di passaggio di messaggi che abbiamo visto.

Per tornare allo scenario con cui abbiamo aperto il capitolo, immagina di eseguire un insieme di task di codifica video usando un thread dedicato (perché la codifica video è limitata dalla CPU) ma notificando all'interfaccia utente che queste operazioni sono terminate tramite un canale async. Ci sono innumerevoli esempi di questo tipo di combinazioni in casi d'uso reali.

## Riepilogo {#summary}

Non è l'ultima volta che vedrai la concorrenza in questo libro. Il progetto nel [Capitolo 21][ch21]<!-- ignore --> applicherà questi concetti in una situazione più realistica rispetto ai semplici esempi discussi qui e confronterà più direttamente la risoluzione dei problemi con i thread rispetto ai task e alle future.

Indipendentemente dall'approccio che scegli, Rust ti fornisce gli strumenti necessari per scrivere codice concorrente sicuro e veloce—che si tratti di un server web ad alta produttività o di un sistema operativo embedded.

Successivamente, parleremo di modi idiomatici per modellare i problemi e strutturare le soluzioni man mano che i tuoi programmi Rust diventano più grandi. Inoltre, discuteremo come gli idiomi di Rust si relazionano a quelli che potresti conoscere dalla programmazione orientata agli oggetti.

[ch16]: http://localhost:3000/ch16-00-concurrency.html
[combining-futures]: ch17-03-more-futures.html#building-our-own-async-abstractions
[streams]: ch17-04-streams.html#composing-streams
[ch21]: ch21-00-final-project-a-web-server.html
