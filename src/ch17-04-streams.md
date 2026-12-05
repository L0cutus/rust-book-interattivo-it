<!-- Old headings. Do not remove or links may break. -->

<a id="streams"></a>

## Stream: Futures in sequenza {#streams-futures-in-sequence}

Ricorda come abbiamo usato il ricevitore per il nostro canale async all'inizio di questo capitolo nella sezione [“Passaggio di messaggi”][17-02-messages]<!-- ignore -->. Il metodo async `recv` produce una sequenza di elementi nel tempo. Questo è un esempio di un pattern molto più generale noto come _stream_. Molti concetti sono rappresentati naturalmente come stream: elementi che diventano disponibili in una coda, blocchi di dati estratti incrementalmente dal filesystem quando l'insieme completo dei dati è troppo grande per la memoria del computer, o dati che arrivano sulla rete nel tempo. Poiché gli stream sono futures, possiamo usarli con qualsiasi altro tipo di future e combinarli in modi interessanti. Ad esempio, possiamo raggruppare gli eventi per evitare di attivare troppe chiamate di rete, impostare timeout su sequenze di operazioni a lunga esecuzione o limitare la frequenza degli eventi dell'interfaccia utente per evitare di eseguire lavori inutili.

Abbiamo visto una sequenza di elementi nel Capitolo 13, quando abbiamo esaminato il trait Iterator nella sezione [“Il trait Iterator e il metodo `next`”][iterator-trait]<!-- ignore -->, ma ci sono due differenze tra gli iteratori e il ricevitore del canale async. La prima differenza riguarda il tempo: gli iteratori sono sincroni, mentre il ricevitore del canale è asincrono. La seconda differenza riguarda l'API. Quando lavoriamo direttamente con `Iterator`, chiamiamo il suo metodo sincrono `next`. Con lo stream `trpl::Receiver` in particolare, abbiamo chiamato invece un metodo asincrono `recv`. Per il resto, queste API sembrano molto simili, e questa somiglianza non è una coincidenza. Uno stream è come una forma asincrona di iterazione. Mentre `trpl::Receiver` aspetta specificamente di ricevere messaggi, l'API generale degli stream è molto più ampia: fornisce l'elemento successivo nel modo in cui fa `Iterator`, ma in modo asincrono.

La somiglianza tra iteratori e stream in Rust significa che possiamo effettivamente creare uno stream da qualsiasi iteratore. Come con un iteratore, possiamo lavorare con uno stream chiamando il suo metodo `next` e poi attendendo l'output, come nella Lista 17-21, che non compila ancora.

<Listing number="17-21" caption="Creare uno stream da un iteratore e stamparne i valori" file-name="src/main.rs">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch17-async-await/listing-17-21/src/main.rs:stream}}
```

</Listing>

Iniziamo con un array di numeri, che convertiamo in un iteratore e poi chiamiamo `map` per raddoppiare tutti i valori. Poi convertiamo l'iteratore in uno stream usando la funzione `trpl::stream_from_iter`. Successivamente, scorriamo gli elementi nello stream man mano che arrivano con il ciclo `while let`.

Sfortunatamente, quando proviamo a eseguire il codice, non compila ma invece segnala che non c'è un metodo `next` disponibile:

<!-- manual-regeneration
cd listings/ch17-async-await/listing-17-21
cargo build
copy only the error output
-->

```text
error[E0599]: no method named `next` found for struct `tokio_stream::iter::Iter` in the current scope
  --> src/main.rs:10:40
   |
10 |         while let Some(value) = stream.next().await {
   |                                        ^^^^
   |
   = help: items from traits can only be used if the trait is in scope
help: the following traits which provide `next` are implemented but not in scope; perhaps you want to import one of them
   |
1  + use crate::trpl::StreamExt;
   |
1  + use futures_util::stream::stream::StreamExt;
   |
1  + use std::iter::Iterator;
   |
1  + use std::str::pattern::Searcher;
   |
help: there is a method `try_next` with a similar name
   |
10 |         while let Some(value) = stream.try_next().await {
   |                                        ~~~~~~~~
```

Come spiega questa uscita, la ragione dell'errore del compilatore è che abbiamo bisogno del trait giusto nell'ambito (scope) per poter usare il metodo `next`. Data la nostra discussione finora, potresti ragionevolmente aspettarti che quel trait sia `Stream`, ma in realtà è `StreamExt`. Abbreviazione di _extension_, `Ext` è un pattern comune nella community Rust per estendere un trait con un altro.

Il trait `Stream` definisce un'interfaccia a basso livello che combina efficacemente i trait `Iterator` e `Future`. `StreamExt` fornisce un insieme di API di livello superiore sopra `Stream`, incluso il metodo `next` così come altri metodi di utilità simili a quelli forniti dal trait `Iterator`. `Stream` e `StreamExt` non fanno ancora parte della libreria standard di Rust, ma la maggior parte delle crate dell'ecosistema usano definizioni simili.

La correzione dell'errore del compilatore è aggiungere un'istruzione `use` per `trpl::StreamExt`, come nella Lista 17-22.

<Listing number="17-22" caption="Usare con successo un iteratore come base per uno stream" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-22/src/main.rs:all}}
```

</Listing>

Con tutti questi pezzi messi insieme, questo codice funziona come vogliamo! Inoltre, ora che abbiamo `StreamExt` nell'ambito, possiamo usare tutti i suoi metodi di utilità, proprio come con gli iteratori.

{{#quiz ../quizzes/async-04-streams.toml}}

[17-02-messages]: ch17-02-concurrency-with-async.html#message-passing
[iterator-trait]: ch13-02-iterators.html#the-iterator-trait-and-the-next-method
