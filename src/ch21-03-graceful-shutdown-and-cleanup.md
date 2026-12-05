## Spegnimento controllato e pulizia {#graceful-shutdown-and-cleanup}

Il codice nella Listing 21-20 risponde alle richieste in modo asincrono tramite l'uso di un thread pool, come avevamo intenzione di fare. Riceviamo alcuni avvisi sui campi `workers`, `id` e `thread` che non stiamo usando in modo diretto, il che ci ricorda che non stiamo effettuando alcuna pulizia. Quando usiamo il metodo meno elegante <kbd>ctrl</kbd>-<kbd>C</kbd> per fermare il thread principale, anche tutti gli altri thread vengono fermati immediatamente, anche se sono nel bel mezzo del servizio di una richiesta.

Successivamente, implementeremo il trait `Drop` per chiamare `join` su ciascuno dei thread nel pool, in modo che possano completare le richieste su cui stanno lavorando prima di chiudersi. Poi, implementeremo un modo per dire ai thread di smettere di accettare nuove richieste e di spegnersi. Per vedere questo codice in azione, modificheremo il nostro server per accettare solo due richieste prima di spegnere in modo controllato il suo thread pool.

Una cosa da notare mentre procediamo: nulla di tutto ciò influisce sulle parti del codice che gestiscono l'esecuzione delle closure, quindi tutto qui sarebbe lo stesso se stessimo usando un thread pool per un runtime asincrono.

### Implementazione del trait `Drop` su `ThreadPool` {#implementing-the-drop-trait-on-threadpool}

Iniziamo implementando `Drop` sul nostro thread pool. Quando il pool viene eliminato, i nostri thread dovrebbero tutti unirsi (join) per assicurarsi di aver completato il loro lavoro. La Listing 21-22 mostra un primo tentativo di implementazione di `Drop`; questo codice non funzionerà ancora del tutto.

<Listing number="21-22" file-name="src/lib.rs" caption="Unire ogni thread quando il thread pool esce dall'ambito (scope)">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch21-web-server/listing-21-22/src/lib.rs:here}}
```

</Listing>

Per prima cosa, iteriamo attraverso ciascuno dei `workers` del thread pool. Usiamo `&mut` per questo perché `self` è un riferimento mutabile, e dobbiamo anche essere in grado di modificare `worker`. Per ogni `worker`, stampiamo un messaggio che dice che questa particolare istanza di `Worker` si sta spegnendo, e poi chiamiamo `join` sul thread di quell'istanza di `Worker`. Se la chiamata a `join` fallisce, usiamo `unwrap` per far andare in panic Rust ed entrare in uno spegnimento non controllato.

Ecco l'errore che otteniamo quando compiliamo questo codice:

```console
{{#include ../listings/ch21-web-server/listing-21-22/output.txt}}
```

L'errore ci dice che non possiamo chiamare `join` perché abbiamo solo un prestito mutabile di ogni `worker` e `join` prende la proprietà del suo argomento. Per risolvere questo problema, dobbiamo spostare il thread fuori dall'istanza di `Worker` che possiede `thread` in modo che `join` possa consumare il thread. Un modo per farlo è adottare lo stesso approccio che abbiamo usato nella Listing 18-15. Se `Worker` contenesse un `Option<thread::JoinHandle<()>>`, potremmo chiamare il metodo `take` sull'`Option` per spostare il valore fuori dalla variante `Some` e lasciare una variante `None` al suo posto. In altre parole, un `Worker` in esecuzione avrebbe una variante `Some` in `thread`, e quando volessimo pulire un `Worker`, sostituiremmo `Some` con `None` in modo che il `Worker` non avesse un thread da eseguire.

Tuttavia, l'_unico_ momento in cui questo si presenterebbe sarebbe quando si elimina il `Worker`. In cambio, dovremmo gestire un `Option<thread::JoinHandle<()>>` ovunque accedessimo a `worker.thread`. Il Rust idiomatico usa molto `Option`, ma quando ti ritrovi a incapsulare qualcosa che sai sarà sempre presente in un `Option` come soluzione alternativa come questa, è una buona idea cercare approcci alternativi per rendere il tuo codice più pulito e meno soggetto a errori.

In questo caso, esiste un'alternativa migliore: il metodo `Vec::drain`. Accetta un parametro di intervallo per specificare quali elementi rimuovere dal vettore e restituisce un iteratore di quegli elementi. Passare la sintassi dell'intervallo `..` rimuoverà *ogni* valore dal vettore.

Quindi, dobbiamo aggiornare l'implementazione di `drop` di `ThreadPool` in questo modo:

<Listing file-name="src/lib.rs">

```rust
{{#rustdoc_include ../listings/ch21-web-server/no-listing-04-update-drop-definition/src/lib.rs:here}}
```

</Listing>

Questo risolve l'errore del compilatore e non richiede altre modifiche al nostro codice. Nota che, poiché `drop` può essere chiamato durante un panic, l'`unwrap` potrebbe anche andare in panic e causare un doppio panic, che fa crashare immediatamente il programma e termina qualsiasi pulizia in corso. Questo va bene per un programma di esempio, ma non è raccomandato per il codice di produzione.

### Segnalare ai thread di smettere di ascoltare i lavori {#signaling-to-the-threads-to-stop-listening-for-jobs}

Con tutte le modifiche apportate, il nostro codice compila senza alcun avviso. Tuttavia, la cattiva notizia è che questo codice non funziona ancora come vorremmo. La chiave è la logica nelle closure eseguite dai thread delle istanze di `Worker`: al momento, chiamiamo `join`, ma questo non spegnerà i thread, perché fanno `loop` all'infinito cercando lavori. Se proviamo a eliminare il nostro `ThreadPool` con la nostra attuale implementazione di `drop`, il thread principale si bloccherà per sempre, aspettando che il primo thread finisca.

Per risolvere questo problema, avremo bisogno di una modifica nell'implementazione di `drop` di `ThreadPool` e poi di una modifica nel loop di `Worker`.

Per prima cosa, cambieremo l'implementazione di `drop` di `ThreadPool` per eliminare esplicitamente il `sender` prima di aspettare che i thread finiscano. La Listing 21-23 mostra le modifiche a `ThreadPool` per eliminare esplicitamente `sender`. A differenza del thread, qui _dobbiamo_ usare un `Option` per poter spostare `sender` fuori da `ThreadPool` con `Option::take`.

<Listing number="21-23" file-name="src/lib.rs" caption="Eliminare esplicitamente `sender` prima di unire i thread di `Worker`">

```rust,noplayground,not_desired_behavior
{{#rustdoc_include ../listings/ch21-web-server/listing-21-23/src/lib.rs:here}}
```

</Listing>

Eliminare `sender` chiude il canale, il che indica che non verranno inviati altri messaggi. Quando ciò accade, tutte le chiamate a `recv` che le istanze di `Worker` fanno nel loop infinito restituiranno un errore. Nella Listing 21-24, modifichiamo il loop di `Worker` per uscire in modo controllato dal loop in quel caso, il che significa che i thread finiranno quando l'implementazione di `drop` di `ThreadPool` chiamerà `join` su di essi.

<Listing number="21-24" file-name="src/lib.rs" caption="Uscire esplicitamente dal loop quando `recv` restituisce un errore">

```rust,noplayground
{{#rustdoc_include ../listings/ch21-web-server/listing-21-24/src/lib.rs:here}}
```

</Listing>

Per vedere questo codice in azione, modifichiamo `main` per accettare solo due richieste prima di spegnere in modo controllato il server, come mostrato nella Listing 21-25.

<Listing number="21-25" file-name="src/main.rs" caption="Spegnere il server dopo aver servito due richieste uscendo dal loop">

```rust,ignore
{{#rustdoc_include ../listings/ch21-web-server/listing-21-25/src/main.rs:here}}
```

</Listing>

Non vorresti che un vero server web si spegnesse dopo aver servito solo due richieste. Questo codice dimostra semplicemente che lo spegnimento controllato e la pulizia funzionano correttamente.

Il metodo `take` è definito nel trait `Iterator` e limita l'iterazione a un massimo dei primi due elementi. Il `ThreadPool` uscirà dall'ambito (scope) alla fine di `main`, e l'implementazione di `drop` verrà eseguita.

Avvia il server con `cargo run` e fai tre richieste. La terza richiesta dovrebbe dare errore, e nel tuo terminale dovresti vedere un output simile a questo:

<!-- manual-regeneration
cd listings/ch21-web-server/listing-21-25
cargo run
curl http://127.0.0.1:7878
curl http://127.0.0.1:7878
curl http://127.0.0.1:7878
third request will error because server will have shut down
copy output below
Can't automate because the output depends on making requests
-->

```console
$ cargo run
   Compiling hello v0.1.0 (file:///projects/hello)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.41s
     Running `target/debug/hello`
Worker 0 got a job; executing.
Shutting down.
Shutting down worker 0
Worker 3 got a job; executing.
Worker 1 disconnected; shutting down.
Worker 2 disconnected; shutting down.
Worker 3 disconnected; shutting down.
Worker 0 disconnected; shutting down.
Shutting down worker 1
Shutting down worker 2
Shutting down worker 3
```

Potresti vedere un ordine diverso degli ID dei `Worker` e dei messaggi stampati. Possiamo vedere come funziona questo codice dai messaggi: le istanze di `Worker` 0 e 3 hanno ricevuto le prime due richieste. Il server ha smesso di accettare connessioni dopo la seconda connessione, e l'implementazione di `Drop` su `ThreadPool` inizia l'esecuzione prima che `Worker 3` inizi anche solo il suo lavoro. Eliminare il `sender` disconnette tutte le istanze di `Worker` e dice loro di spegnersi. Le istanze di `Worker` stampano ciascuna un messaggio quando si disconnettono, e poi il thread pool chiama `join` per aspettare che ogni thread di `Worker` finisca.

Nota un aspetto interessante di questa particolare esecuzione: il `ThreadPool` ha eliminato il `sender`, e prima che qualsiasi `Worker` ricevesse un errore, abbiamo provato a unire `Worker 0`. `Worker 0` non aveva ancora ricevuto un errore da `recv`, quindi il thread principale si è bloccato, aspettando che `Worker 0` finisse. Nel frattempo, `Worker 3` ha ricevuto un lavoro e poi tutti i thread hanno ricevuto un errore. Quando `Worker 0` ha finito, il thread principale ha aspettato che il resto delle istanze di `Worker` finissero. A quel punto, avevano tutte uscito dai loro loop e si erano fermate.

Congratulazioni! Abbiamo ora completato il nostro progetto; abbiamo un server web di base che usa un thread pool per rispondere in modo asincrono. Siamo in grado di eseguire uno spegnimento controllato del server, che pulisce tutti i thread nel pool.

Ecco il codice completo per riferimento:

<Listing file-name="src/main.rs">

```rust,ignore
{{#rustdoc_include ../listings/ch21-web-server/no-listing-07-final-code/src/main.rs}}
```

</Listing>

<Listing file-name="src/lib.rs">

```rust,noplayground
{{#rustdoc_include ../listings/ch21-web-server/no-listing-07-final-code/src/lib.rs}}
```

</Listing>

Potremmo fare di più qui! Se vuoi continuare a migliorare questo progetto, ecco alcune idee:

- Aggiungi più documentazione a `ThreadPool` e ai suoi metodi pubblici.
- Aggiungi test per la funzionalità della libreria.
- Cambia le chiamate a `unwrap` in una gestione degli errori più robusta.
- Usa `ThreadPool` per eseguire un compito diverso dal servire richieste web.
- Trova un crate di thread pool su [crates.io](https://crates.io/) e implementa un server web simile usando quel crate invece. Poi, confronta la sua API e la sua robustezza con il thread pool che abbiamo implementato.

## Riepilogo {#summary}

Ben fatto! Sei arrivato alla fine del libro! Vogliamo ringraziarti per averci accompagnato in questo tour di Rust. Ora sei pronto per implementare i tuoi progetti Rust e aiutare con i progetti di altre persone. Tieni presente che c'è una comunità accogliente di altri Rustacean che sarebbero felici di aiutarti con qualsiasi sfida che incontri nel tuo viaggio con Rust.
