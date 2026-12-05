<!-- Old headings. Do not remove or links may break. -->

<a id="concurrency-with-async"></a>

## Applicare la concorrenza con Async {#applying-concurrency-with-async}

In questa sezione, applicheremo `async` ad alcune delle stesse sfide di concorrenza che abbiamo affrontato con i thread nel Capitolo 16. Poiché abbiamo già discusso molte delle idee chiave in quel capitolo, qui ci concentreremo su ciò che differenzia i thread dai future.

In molti casi, le API per lavorare con la concorrenza usando `async` sono molto simili a quelle per l'uso dei thread. In altri casi, finiscono per essere piuttosto diverse. Anche quando le API _sembrano_ simili tra thread e `async`, spesso hanno comportamenti diversi e quasi sempre presentano caratteristiche di prestazioni differenti.

<!-- Old headings. Do not remove or links may break. -->

<a id="counting"></a>

### Creare un nuovo task con `spawn_task` {#creating-a-new-task-with-spawn_task}

La prima operazione che abbiamo affrontato nella sezione ["Creare un nuovo thread con `spawn`"][thread-spawn]<!-- ignore --> del Capitolo 16 era contare fino a due su due thread separati. Facciamo la stessa cosa usando `async`. La crate `trpl` fornisce una funzione `spawn_task` che sembra molto simile all'API `thread::spawn`, e una funzione `sleep` che è una versione `async` dell'API `thread::sleep`. Possiamo usarle insieme per implementare l'esempio di conteggio, come mostrato nella Lista 17-6.

<Listing number="17-6" caption="Creare un nuovo task per stampare una cosa mentre il task principale ne stampa un'altra" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-06/src/main.rs:all}}
```

</Listing>

Come punto di partenza, impostiamo la nostra funzione `main` con `trpl::block_on` in modo che la nostra funzione di livello superiore possa essere `async`.

> Nota: Da questo punto in avanti nel capitolo, ogni esempio includerà esattamente questo stesso codice di wrapping con `trpl::block_on` in `main`, quindi spesso lo ometteremo proprio come facciamo con `main`. Ricordati di includerlo nel tuo codice!

Scriviamo quindi due cicli all'interno di quel blocco, ciascuno contenente una chiamata `trpl::sleep`, che attende mezzo secondo (500 millisecondi) prima di inviare il messaggio successivo. Mettiamo un ciclo nel corpo di un `trpl::spawn_task` e l'altro in un ciclo `for` di livello superiore. Aggiungiamo anche un `await` dopo le chiamate `sleep`.

Questo codice si comporta in modo simile all'implementazione basata sui thread, incluso il fatto che potresti vedere i messaggi apparire in un ordine diverso nel tuo terminale quando lo esegui:

<!-- Not extracting output because changes to this output aren't significant;
the changes are likely to be due to the threads running differently rather than
changes in the compiler -->

```text
hi number 1 from the second task!
hi number 1 from the first task!
hi number 2 from the first task!
hi number 2 from the second task!
hi number 3 from the first task!
hi number 3 from the second task!
hi number 4 from the first task!
hi number 4 from the second task!
hi number 5 from the first task!
```

Questa versione si ferma non appena il ciclo `for` nel corpo del blocco `async` principale termina, perché il task generato da `spawn_task` viene chiuso quando la funzione `main` termina. Se vuoi che venga eseguito fino al completamento del task, dovrai usare un join handle per attendere il completamento del primo task. Con i thread, abbiamo usato il metodo `join` per "bloccare" fino a quando il thread non aveva finito di eseguire. Nella Lista 17-7, possiamo usare `await` per fare la stessa cosa, perché l'handle del task stesso è un future. Il suo tipo `Output` è un `Result`, quindi lo facciamo anche `unwrap` dopo averlo atteso.

<Listing number="17-7" caption="Usare `await` con un join handle per eseguire un task fino al completamento" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-07/src/main.rs:handle}}
```

</Listing>

Questa versione aggiornata viene eseguita fino a quando _entrambi_ i cicli finiscono:

<!-- Not extracting output because changes to this output aren't significant;
the changes are likely to be due to the threads running differently rather than
changes in the compiler -->

```text
hi number 1 from the second task!
hi number 1 from the first task!
hi number 2 from the first task!
hi number 2 from the second task!
hi number 3 from the first task!
hi number 3 from the second task!
hi number 4 from the first task!
hi number 4 from the second task!
hi number 5 from the first task!
hi number 6 from the first task!
hi number 7 from the first task!
hi number 8 from the first task!
hi number 9 from the first task!
```

Finora, sembra che `async` e i thread ci offrano risultati simili, solo con una sintassi diversa: usare `await` invece di chiamare `join` sull'handle di join, e attendere le chiamate `sleep`.

La differenza più grande è che non abbiamo dovuto generare un altro thread del sistema operativo per fare questo. In effetti, non abbiamo nemmeno bisogno di generare un task qui. Poiché i blocchi `async` vengono compilati in future anonimi, possiamo mettere ogni ciclo in un blocco `async` e far sì che il runtime li esegua entrambi fino al completamento usando la funzione `trpl::join`.

Nella sezione ["Attendere che tutti i thread finiscano"][join-handles]<!-- ignore --> del Capitolo 16, abbiamo mostrato come usare il metodo `join` sul tipo `JoinHandle` restituito quando si chiama `std::thread::spawn`. La funzione `trpl::join` è simile, ma per i future. Quando gli dai due future, produce un singolo nuovo future il cui output è una tupla contenente l'output di ciascun future che hai passato una volta che _entrambi_ sono completati. Quindi, nella Lista 17-8, usiamo `trpl::join` per attendere che sia `fut1` che `fut2` finiscano. Non attendiamo `fut1` e `fut2`, ma invece il nuovo future prodotto da `trpl::join`. Ignoriamo l'output, perché è solo una tupla contenente due valori unit.

<Listing number="17-8" caption="Usare `trpl::join` per attendere due future anonimi" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-08/src/main.rs:join}}
```

</Listing>

Quando eseguiamo questo, vediamo entrambi i future eseguire fino al completamento:

<!-- Not extracting output because changes to this output aren't significant;
the changes are likely to be due to the threads running differently rather than
changes in the compiler -->

```text
hi number 1 from the first task!
hi number 1 from the second task!
hi number 2 from the first task!
hi number 2 from the second task!
hi number 3 from the first task!
hi number 3 from the second task!
hi number 4 from the first task!
hi number 4 from the second task!
hi number 5 from the first task!
hi number 6 from the first task!
hi number 7 from the first task!
hi number 8 from the first task!
hi number 9 from the first task!
```

Ora, vedrai esattamente lo stesso ordine ogni volta, il che è molto diverso da ciò che abbiamo visto con i thread e con `trpl::spawn_task` nella Lista 17-7. Questo perché la funzione `trpl::join` è _equa_ (fair), il che significa che controlla ciascun future con la stessa frequenza, alternandosi tra loro, e non lascia mai che uno prenda il sopravvento se l'altro è pronto. Con i thread, il sistema operativo decide quale thread controllare e per quanto tempo lasciarlo eseguire. Con Rust `async`, il runtime decide quale task controllare. (In pratica, i dettagli si complicano perché un runtime `async` potrebbe usare thread del sistema operativo sotto il cofano come parte del modo in cui gestisce la concorrenza, quindi garantire l'equità può richiedere più lavoro per un runtime, ma è comunque possibile!) I runtime non devono garantire l'equità per qualsiasi operazione data, e spesso offrono API diverse per permetterti di scegliere se vuoi o meno l'equità.

Prova alcune di queste varianti nell'attesa dei future e vedi cosa fanno:

- Rimuovi il blocco `async` da attorno a uno o entrambi i cicli.
- Attendi ogni blocco `async` immediatamente dopo averlo definito.
- Avvolgi solo il primo ciclo in un blocco `async`, e attendi il future risultante dopo il corpo del secondo ciclo.

Per una sfida extra, prova a capire quale sarà l'output in ciascun caso _prima_ di eseguire il codice!

<!-- Old headings. Do not remove or links may break. -->

<a id="message-passing"></a>
<a id="counting-up-on-two-tasks-using-message-passing"></a>

### Inviare dati tra due task usando il passaggio di messaggi {#sending-data-between-two-tasks-using-message-passing}

Condividere dati tra future sarà anche familiare: useremo di nuovo il passaggio di messaggi, ma questa volta con versioni `async` dei tipi e delle funzioni. Percorreremo un sentiero leggermente diverso rispetto a quello che abbiamo fatto nella sezione ["Trasferire dati tra thread con il passaggio di messaggi"][message-passing-threads]<!-- ignore --> del Capitolo 16 per illustrare alcune delle differenze chiave tra la concorrenza basata sui thread e quella basata sui future. Nella Lista 17-9, inizieremo con un solo blocco `async`, _non_ generando un task separato come abbiamo fatto generando un thread separato.

<Listing number="17-9" caption="Creare un canale async e assegnare le due metà a `tx` e `rx`" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-09/src/main.rs:channel}}
```

</Listing>

Qui, usiamo `trpl::channel`, una versione `async` dell'API del canale multi-produttore, singolo-consumatore che abbiamo usato con i thread nel Capitolo 16. La versione `async` dell'API è solo leggermente diversa dalla versione basata sui thread: usa un ricevitore `rx` mutabile invece che immutabile, e il suo metodo `recv` produce un future che dobbiamo attendere invece di produrre il valore direttamente. Ora possiamo inviare messaggi dal mittente al ricevitore. Nota che non dobbiamo generare un thread separato o nemmeno un task; abbiamo solo bisogno di attendere la chiamata `rx.recv`.

Il metodo `Receiver::recv` sincrono in `std::mpsc::channel` blocca fino a quando non riceve un messaggio. Il metodo `trpl::Receiver::recv` non lo fa, perché è `async`. Invece di bloccare, restituisce il controllo al runtime fino a quando non viene ricevuto un messaggio o il lato di invio del canale si chiude. Al contrario, non attendiamo la chiamata `send`, perché non blocca. Non ne ha bisogno, perché il canale in cui stiamo inviando è illimitato.

> Nota: Poiché tutto questo codice `async` viene eseguito in un blocco `async` in una chiamata `trpl::block_on`, tutto al suo interno può evitare di bloccare. Tuttavia, il codice _fuori_ da esso bloccherà sul ritorno della funzione `block_on`. Questo è il punto centrale della funzione `trpl::block_on`: ti permette di _scegliere_ dove bloccare su un certo insieme di codice `async`, e quindi dove passare tra codice sincrono e `async`.

Nota due cose su questo esempio. Primo, il messaggio arriverà immediatamente. Secondo, sebbene usiamo un future qui, non c'è ancora concorrenza. Tutto nella lista accade in sequenza, proprio come accadrebbe se non ci fossero future coinvolti.

Affrontiamo la prima parte inviando una serie di messaggi e dormendo tra uno e l'altro, come mostrato nella Lista 17-10.

<!-- We cannot test this one because it never stops! -->

<Listing number="17-10" caption="Inviare e ricevere più messaggi sul canale async e dormire con un `await` tra ogni messaggio" file-name="src/main.rs">

```rust,ignore
{{#rustdoc_include ../listings/ch17-async-await/listing-17-10/src/main.rs:many-messages}}
```

</Listing>

Oltre a inviare i messaggi, dobbiamo riceverli. In questo caso, poiché sappiamo quanti messaggi stanno arrivando, potremmo farlo manualmente chiamando `rx.recv().await` quattro volte. Nel mondo reale, però, staremo generalmente aspettando un numero _sconosciuto_ di messaggi, quindi dobbiamo continuare ad aspettare finché non determiniamo che non ci sono più messaggi.

Nella Lista 16-10, abbiamo usato un ciclo `for` per elaborare tutti gli elementi ricevuti da un canale sincrono. Rust non ha ancora un modo per usare un ciclo `for` con una serie di elementi _prodotti in modo asincrono_, quindi dobbiamo usare un ciclo che non abbiamo mai visto prima: il ciclo condizionale `while let`. Questa è la versione a ciclo della costruzione `if let` che abbiamo visto nella sezione ["Controllo di flusso conciso con `if let` e `let...else`"][if-let]<!-- ignore --> del Capitolo 6. Il ciclo continuerà a eseguire finché il pattern che specifica continua a corrispondere al valore.

La chiamata `rx.recv` produce un future, che attendiamo. Il runtime metterà in pausa il future fino a quando non è pronto. Una volta che un messaggio arriva, il future si risolverà in `Some(message)` ogni volta che un messaggio arriva. Quando il canale si chiude, indipendentemente dal fatto che _alcuni_ messaggi siano arrivati o meno, il future si risolverà invece in `None` per indicare che non ci sono più valori e quindi dovremmo smettere di interrogare, cioè smettere di attendere.

Il ciclo `while let` mette insieme tutto questo. Se il risultato della chiamata `rx.recv().await` è `Some(message)`, otteniamo accesso al messaggio e possiamo usarlo nel corpo del ciclo, proprio come potremmo fare con `if let`. Se il risultato è `None`, il ciclo termina. Ogni volta che il ciclo completa, raggiunge di nuovo il punto di attesa, quindi il runtime lo mette di nuovo in pausa fino a quando non arriva un altro messaggio.

Il codice ora invia e riceve con successo tutti i messaggi. Sfortunatamente, ci sono ancora un paio di problemi. Per prima cosa, i messaggi non arrivano a intervalli di mezzo secondo. Arrivano tutti in una volta, 2 secondi (2.000 millisecondi) dopo aver avviato il programma. Per un'altra cosa, questo programma non esce mai! Invece, aspetta per sempre nuovi messaggi. Dovrai spegnerlo usando <kbd>ctrl</kbd>-<kbd>C</kbd>.

#### Il codice all'interno di un blocco async viene eseguito linearmente {#code-within-one-async-block-executes-linearly}

Iniziamo esaminando perché i messaggi arrivano tutti in una volta dopo l'intero ritardo, piuttosto che arrivare con ritardi tra uno e l'altro. All'interno di un dato blocco `async`, l'ordine in cui le parole chiave `await` appaiono nel codice è anche l'ordine in cui vengono eseguite quando il programma viene eseguito.

C'è solo un blocco `async` nella Lista 17-10, quindi tutto al suo interno viene eseguito linearmente. Non c'è ancora concorrenza. Tutte le chiamate `tx.send` accadono, intervallate da tutte le chiamate `trpl::sleep` e dai loro punti di attesa associati. Solo allora il ciclo `while let` arriva a passare attraverso uno qualsiasi dei punti di `await` sulle chiamate `recv`.

Per ottenere il comportamento che vogliamo, dove il ritardo del sonno accade tra ogni messaggio, dobbiamo mettere le operazioni `tx` e `rx` nei loro blocchi `async` separati, come mostrato nella Lista 17-11. Quindi il runtime può eseguire ciascuno di essi separatamente usando `trpl::join`, proprio come nella Lista 17-8. Ancora una volta, attendiamo il risultato della chiamata a `trpl::join`, non i singoli future. Se avessimo atteso i singoli future in sequenza, saremmo tornati a un flusso sequenziale, esattamente ciò che stiamo cercando di _non_ fare.

<!-- We cannot test this one because it never stops! -->

<Listing number="17-11" caption="Separare `send` e `recv` nei loro blocchi `async` e attendere i future per quei blocchi" file-name="src/main.rs">

```rust,ignore
{{#rustdoc_include ../listings/ch17-async-await/listing-17-11/src/main.rs:futures}}
```

</Listing>

Con il codice aggiornato nella Lista 17-11, i messaggi vengono stampati a intervalli di 500 millisecondi, piuttosto che tutti in fretta dopo 2 secondi.

#### Spostare l'ownership in un blocco async {#moving-ownership-into-an-async-block}

Il programma comunque non esce mai, a causa del modo in cui il ciclo `while let` interagisce con `trpl::join`:

- Il future restituito da `trpl::join` completa solo una volta che _entrambi_ i future passati ad esso sono completati.
- Il future `tx_fut` completa una volta che finisce di dormire dopo aver inviato l'ultimo messaggio in `vals`.
- Il future `rx_fut` non completerà fino a quando il ciclo `while let` non termina.
- Il ciclo `while let` non terminerà fino a quando attendere `rx.recv` non produce `None`.
- Attendere `rx.recv` restituirà `None` solo una volta che l'altra estremità del canale è chiusa.
- Il canale si chiuderà solo se chiamiamo `rx.close` o quando il lato mittente, `tx`, viene rilasciato (dropped).
- Non chiamiamo `rx.close` da nessuna parte, e `tx` non verrà rilasciato fino a quando il blocco `async` più esterno passato a `trpl::block_on` non termina.
- Il blocco non può terminare perché è bloccato sul completamento di `trpl::join`, il che ci riporta all'inizio di questa lista.

Al momento, il blocco `async` dove inviamo i messaggi solo _prende in prestito_ (borrows) `tx` perché inviare un messaggio non richiede l'ownership, ma se potessimo _spostare_ (move) `tx` in quel blocco `async`, verrebbe rilasciato una volta che quel blocco termina. Nella sezione ["Catturare riferimenti o spostare l'ownership"][capture-or-move]<!-- ignore --> del Capitolo 13, hai imparato come usare la parola chiave `move` con le closure, e, come discusso nella sezione ["Usare closure `move` con i thread"][move-threads]<!-- ignore --> del Capitolo 16, spesso dobbiamo spostare i dati nelle closure quando lavoriamo con i thread. Le stesse dinamiche di base si applicano ai blocchi `async`, quindi la parola chiave `move` funziona con i blocchi `async` proprio come fa con le closure.

Nella Lista 17-12, cambiamo il blocco usato per inviare i messaggi da `async` a `async move`.

<Listing number="17-12" caption="Una revisione del codice dalla Lista 17-11 che si spegne correttamente quando completo" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-12/src/main.rs:with-move}}
```

</Listing>

Quando eseguiamo _questa_ versione del codice, si spegne elegantemente dopo che l'ultimo messaggio è stato inviato e ricevuto. Successivamente, vediamo cosa dovrebbe cambiare per inviare dati da più di un future.

#### Unire un numero di future con la macro `join!` {#joining-a-number-of-futures-with-the-join-macro}

Questo canale `async` è anche un canale multi-produttore, quindi possiamo chiamare `clone` su `tx` se vogliamo inviare messaggi da più future, come mostrato nella Lista 17-13.

<Listing number="17-13" caption="Usare più produttori con blocchi async" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-13/src/main.rs:here}}
```

</Listing>

Prima, cloniamo `tx`, creando `tx1` fuori dal primo blocco `async`. Spostiamo `tx1` in quel blocco proprio come abbiamo fatto prima con `tx`. Poi, più tardi, spostiamo l'originale `tx` in un _nuovo_ blocco `async`, dove inviamo più messaggi con un ritardo leggermente più lento. Capita che mettiamo questo nuovo blocco `async` dopo il blocco `async` per ricevere i messaggi, ma potrebbe andare prima altrettanto bene. La chiave è l'ordine in cui i future vengono attesi, non in cui vengono creati.

Entrambi i blocchi `async` per inviare i messaggi devono essere blocchi `async move` in modo che sia `tx` che `tx1` vengano rilasciati quando quei blocchi finiscono. Altrimenti, finiremo di nuovo nello stesso ciclo infinito in cui abbiamo iniziato.

Infine, passiamo da `trpl::join` a `trpl::join!` per gestire il future aggiuntivo: la macro `join!` attende un numero arbitrario di future dove conosciamo il numero di future al momento della compilazione. Discuteremo l'attesa di una raccolta di un numero sconosciuto di future più avanti in questo capitolo.

Ora vediamo tutti i messaggi da entrambi i future di invio, e poiché i future di invio usano ritardi leggermente diversi dopo l'invio, i messaggi vengono anche ricevuti a quegli intervalli diversi:

<!-- Not extracting output because changes to this output aren't significant;
the changes are likely to be due to the threads running differently rather than
changes in the compiler -->

```text
received 'hi'
received 'more'
received 'from'
received 'the'
received 'messages'
received 'future'
received 'for'
received 'you'
```

Abbiamo esplorato come usare il passaggio di messaggi per inviare dati tra future, come il codice all'interno di un blocco `async` viene eseguito sequenzialmente, come spostare l'ownership in un blocco `async`, e come unire più future. Successivamente, discutiamo come e perché dire al runtime che può passare a un altro task.

{{#quiz ../quizzes/async-02-concurrency-with-async.toml}}

[thread-spawn]: ch16-01-threads.html#creating-a-new-thread-with-spawn
[join-handles]: ch16-01-threads.html#waiting-for-all-threads-to-finish
[message-passing-threads]: ch16-02-message-passing.html
[if-let]: ch06-03-if-let.html
[capture-or-move]: ch13-01-closures.html#capturing-references-or-moving-ownership
[move-threads]: ch16-01-threads.html#using-move-closures-with-threads
