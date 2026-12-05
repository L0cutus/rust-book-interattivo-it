<!-- Old headings. Do not remove or links may break. -->

<a id="digging-into-the-traits-for-async"></a>

## Un'analisi più approfondita dei trait per l'async {#a-closer-look-at-the-traits-for-async}

Nel corso del capitolo, abbiamo utilizzato i trait `Future`, `Stream` e `StreamExt` in vari modi. Finora, tuttavia, abbiamo evitato di addentrarci troppo nei dettagli su come funzionano o su come si integrano tra loro, il che va bene per la maggior parte del lavoro quotidiano in Rust. A volte, però, ti capiteranno situazioni in cui dovrai comprendere alcuni dettagli aggiuntivi di questi trait, insieme al tipo `Pin` e al trait `Unpin`. In questa sezione, approfondiremo quanto basta per aiutarti in quegli scenari, lasciando l'analisi _davvero_ approfondita ad altra documentazione.

<!-- Old headings. Do not remove or links may break. -->

<a id="future"></a>

### Il trait `Future` {#the-future-trait}

Iniziamo dando un'occhiata più attenta a come funziona il trait `Future`. Ecco come Rust lo definisce:

```rust
use std::pin::Pin;
use std::task::{Context, Poll};

pub trait Future {
    type Output;

    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output>;
}
```

Questa definizione di trait include una serie di nuovi tipi e anche una sintassi che non abbiamo ancora visto, quindi analizziamo la definizione pezzo per pezzo.

Innanzitutto, il tipo associato `Output` di `Future` indica a cosa si risolve il future. Questo è analogo al tipo associato `Item` del trait `Iterator`. In secondo luogo, `Future` ha il metodo `poll`, che accetta un riferimento speciale `Pin` per il suo parametro `self` e un riferimento mutabile a un tipo `Context`, e restituisce un `Poll<Self::Output>`. Parleremo più di `Pin` e `Context` tra un momento. Per ora, concentriamoci su ciò che il metodo restituisce, il tipo `Poll`:

```rust
pub enum Poll<T> {
    Ready(T),
    Pending,
}
```

Questo tipo `Poll` è simile a un `Option`. Ha una variante che contiene un valore, `Ready(T)`, e una che non ne contiene, `Pending`. Tuttavia, `Poll` significa qualcosa di piuttosto diverso da `Option`! La variante `Pending` indica che il future ha ancora lavoro da fare, quindi il chiamante dovrà ricontrollare in seguito. La variante `Ready` indica che il `Future` ha terminato il suo lavoro e il valore `T` è disponibile.

> Nota: È raro dover chiamare `poll` direttamente, ma se ne hai bisogno, tieni presente che con la maggior parte dei future, il chiamante non dovrebbe chiamare `poll` di nuovo dopo che il future ha restituito `Ready`. Molti future andranno in panic se interrogati di nuovo dopo essere diventati pronti. I future che è sicuro interrogare di nuovo lo dichiarano esplicitamente nella loro documentazione. Questo è simile al comportamento di `Iterator::next`.

Quando vedi codice che usa `await`, Rust lo compila sotto il cofano in codice che chiama `poll`. Se guardi indietro alla Lista 17-4, dove abbiamo stampato il titolo della pagina per un singolo URL una volta risolto, Rust lo compila in qualcosa di simile (anche se non esattamente) a questo:

```rust,ignore
match page_title(url).poll() {
    Ready(page_title) => match page_title {
        Some(title) => println!("The title for {url} was {title}"),
        None => println!("{url} had no title"),
    }
    Pending => {
        // But what goes here?
    }
}
```

Cosa dovremmo fare quando il future è ancora `Pending`? Abbiamo bisogno di un modo per riprovare, ancora e ancora, finché il future non è finalmente pronto. In altre parole, abbiamo bisogno di un ciclo:

```rust,ignore
let mut page_title_fut = page_title(url);
loop {
    match page_title_fut.poll() {
        Ready(value) => match page_title {
            Some(title) => println!("The title for {url} was {title}"),
            None => println!("{url} had no title"),
        }
        Pending => {
            // continue
        }
    }
}
```

Se Rust lo compilasse esattamente in quel codice, però, ogni `await` sarebbe bloccante—esattamente l'opposto di ciò che volevamo ottenere! Invece, Rust assicura che il ciclo possa passare il controllo a qualcosa che possa mettere in pausa il lavoro su questo future per lavorare su altri future e poi ricontrollare questo in seguito. Come abbiamo visto, quel qualcosa è un runtime async, e questo lavoro di scheduling e coordinamento è uno dei suoi compiti principali.

Nella sezione ["Invio di dati tra due task tramite passaggio di messaggi"][message-passing]<!-- ignore -->, abbiamo descritto l'attesa su `rx.recv`. La chiamata `recv` restituisce un future, e attendere il future lo interroga (poll). Abbiamo notato che un runtime metterà in pausa il future finché non è pronto con `Some(message)` o `None` quando il canale si chiude. Con la nostra comprensione più approfondita del trait `Future`, e in particolare di `Future::poll`, possiamo vedere come funziona. Il runtime sa che il future non è pronto quando restituisce `Poll::Pending`. Viceversa, il runtime sa che il future _è_ pronto e lo fa avanzare quando `poll` restituisce `Poll::Ready(Some(message))` o `Poll::Ready(None)`.

I dettagli esatti di come un runtime fa questo sono oltre l'ambito di questo libro, ma la chiave è vedere la meccanica di base dei future: un runtime _interroga_ (poll) ogni future di cui è responsabile, rimettendo il future a dormire quando non è ancora pronto.

<!-- Old headings. Do not remove or links may break. -->

<a id="pinning-and-the-pin-and-unpin-traits"></a>
<a id="the-pin-and-unpin-traits"></a>

### Il tipo `Pin` e il trait `Unpin` {#the-pin-type-and-the-unpin-trait}

Nella Lista 17-13, abbiamo usato la macro `trpl::join!` per attendere tre future. Tuttavia, è comune avere una collezione, come un vettore, contenente un certo numero di future che non saranno noti fino al runtime. Modifichiamo la Lista 17-13 nel codice della Lista 17-23 che mette i tre future in un vettore e chiama la funzione `trpl::join_all` invece, che non compila ancora.

<Listing number="17-23" caption="Attendere future in una collezione"  file-name="src/main.rs">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch17-async-await/listing-17-23/src/main.rs:here}}
```

</Listing>

Mettiamo ogni future dentro un `Box` per trasformarli in _trait object_, proprio come abbiamo fatto nella sezione "Restituire errori da `run`" nel Capitolo 12. (Tratteremo i trait object in dettaglio nel Capitolo 18.) L'uso dei trait object ci permette di trattare ciascuno dei future anonimi prodotti da questi tipi come lo stesso tipo, perché tutti implementano il trait `Future`.

Questo potrebbe essere sorprendente. Dopotutto, nessuno dei blocchi async restituisce nulla, quindi ognuno produce un `Future<Output = ()>`. Ricorda però che `Future` è un trait, e che il compilatore crea un enum unico per ogni blocco async, anche quando hanno tipi di output identici. Proprio come non puoi mettere due struct scritte a mano diverse in un `Vec`, non puoi mescolare enum generati dal compilatore.

Poi passiamo la collezione di future alla funzione `trpl::join_all` e attendiamo il risultato. Tuttavia, questo non compila; ecco la parte rilevante dei messaggi di errore.

<!-- manual-regeneration
cd listings/ch17-async-await/listing-17-23
cargo build
copy *only* the final `error` block from the errors
-->

```text
error[E0277]: `dyn Future<Output = ()>` cannot be unpinned
  --> src/main.rs:48:33
   |
48 |         trpl::join_all(futures).await;
   |                                 ^^^^^ the trait `Unpin` is not implemented for `dyn Future<Output = ()>`
   |
   = note: consider using the `pin!` macro
           consider using `Box::pin` if you need to access the pinned value outside of the current scope
   = note: required for `Box<dyn Future<Output = ()>>` to implement `Future`
note: required by a bound in `futures_util::future::join_all::JoinAll`
  --> file:///home/.cargo/registry/src/index.crates.io-1949cf8c6b5b557f/futures-util-0.3.30/src/future/join_all.rs:29:8
   |
27 | pub struct JoinAll<F>
   |            ------- required by a bound in this struct
28 | where
29 |     F: Future,
   |        ^^^^^^ required by this bound in `JoinAll`
```

La nota in questo messaggio di errore ci dice che dovremmo usare la macro `pin!` per _fissare_ (pin) i valori, il che significa metterli dentro il tipo `Pin` che garantisce che i valori non verranno spostati in memoria. Il messaggio di errore dice che il fissaggio è richiesto perché `dyn Future<Output = ()>` deve implementare il trait `Unpin` e attualmente non lo fa.

La funzione `trpl::join_all` restituisce una struct chiamata `JoinAll`. Quella struct è generica su un tipo `F`, che è vincolato a implementare il trait `Future`. Attendere direttamente un future con `await` fissa implicitamente il future. Ecco perché non abbiamo bisogno di usare `pin!` ovunque vogliamo attendere future.

Tuttavia, non stiamo attendendo direttamente un future qui. Invece, costruiamo un nuovo future, JoinAll, passando una collezione di future alla funzione `join_all`. La firma di `join_all` richiede che i tipi degli elementi nella collezione implementino tutti il trait `Future`, e `Box<T>` implementa `Future` solo se il `T` che avvolge è un future che implementa il trait `Unpin`.

C'è molto da assimilare! Per capirlo davvero, approfondiamo un po' di più come funziona effettivamente il trait `Future`, in particolare riguardo al fissaggio (pinning). Guarda di nuovo la definizione del trait `Future`:

```rust
use std::pin::Pin;
use std::task::{Context, Poll};

pub trait Future {
    type Output;

    // Required method
    fn poll(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<Self::Output>;
}
```

Il parametro `cx` e il suo tipo `Context` sono la chiave per sapere come un runtime sa effettivamente quando controllare un dato future restando pigro. Ancora una volta, i dettagli di come funziona sono oltre l'ambito di questo capitolo, e in genere devi pensarci solo quando scrivi un'implementazione `Future` personalizzata. Ci concentreremo invece sul tipo per `self`, poiché questa è la prima volta che vediamo un metodo dove `self` ha un'annotazione di tipo. Un'annotazione di tipo per `self` funziona come le annotazioni di tipo per altri parametri di funzione ma con due differenze chiave:

- Dice a Rust che tipo deve essere `self` affinché il metodo possa essere chiamato.
- Non può essere un tipo qualsiasi. È limitato al tipo su cui il metodo è implementato, un riferimento o un puntatore intelligente a quel tipo, o un `Pin` che avvolge un riferimento a quel tipo.

Vedremo di più su questa sintassi nel [Capitolo 18][ch-18]<!-- ignore -->. Per ora, è sufficiente sapere che se vogliamo interrogare (poll) un future per verificare se è `Pending` o `Ready(Output)`, abbiamo bisogno di un riferimento mutabile avvolto in `Pin` al tipo.

`Pin` è un wrapper per tipi simili a puntatori come `&`, `&mut`, `Box` e `Rc`. (Tecnicamente, `Pin` funziona con tipi che implementano i trait `Deref` o `DerefMut`, ma questo è efficacemente equivalente a lavorare solo con riferimenti e puntatori intelligenti.) `Pin` non è un puntatore stesso e non ha alcun comportamento proprio come `Rc` e `Arc` fanno con il conteggio dei riferimenti; è puramente uno strumento che il compilatore può usare per imporre vincoli sull'uso dei puntatori.

Ricordando che `await` è implementato in termini di chiamate a `poll` inizia a spiegare il messaggio di errore che abbiamo visto prima, ma era in termini di `Unpin`, non di `Pin`. Quindi come esattamente `Pin` si relaziona a `Unpin`, e perché `Future` ha bisogno che `self` sia in un tipo `Pin` per chiamare `poll`?

Ricorda da prima in questo capitolo che una serie di punti di attesa in un future viene compilata in una macchina a stati, e il compilatore assicura che quella macchina a stati segua tutte le normali regole di sicurezza di Rust, inclusi prestito (borrowing) e ownership. Per far funzionare questo, Rust guarda quali dati sono necessari tra un punto di attesa e il successivo punto di attesa o la fine del blocco async. Crea quindi una variante corrispondente nella macchina a stati compilata. Ogni variante ottiene l'accesso di cui ha bisogno ai dati che saranno usati in quella sezione del codice sorgente, sia prendendo ownership di quei dati sia ottenendo un riferimento mutabile o immutabile ad essi.

Fin qui tutto bene: se sbagliamo qualcosa riguardo all'ownership o ai riferimenti in un dato blocco async, il borrow checker ce lo dirà. Quando vogliamo spostare il future che corrisponde a quel blocco—come spostarlo in un `Vec` per passarlo a `join_all`—le cose si complicano.

Quando spostiamo un future—sia spingendolo in una struttura dati da usare come iteratore con `join_all` sia restituendolo da una funzione—questo significa effettivamente spostare la macchina a stati che Rust crea per noi. E a differenza della maggior parte degli altri tipi in Rust, i future che Rust crea per i blocchi async possono finire con riferimenti a se stessi nei campi di qualsiasi variante, come mostrato nell'illustrazione semplificata nella Figura 17-4.

<figure>

<img alt="A single-column, three-row table representing a future, fut1, which has data values 0 and 1 in the first two rows and an arrow pointing from the third row back to the second row, representing an internal reference within the future." src="img/trpl17-04.svg" class="center" />

<figcaption>Figura 17-4: Un tipo di dati auto-riferenziato</figcaption>

</figure>

Per impostazione predefinita, però, qualsiasi oggetto che ha un riferimento a se stesso non è sicuro da spostare, perché i riferimenti puntano sempre all'indirizzo di memoria effettivo di ciò a cui si riferiscono (vedi Figura 17-5). Se sposti la struttura dati stessa, quei riferimenti interni resteranno puntando alla vecchia posizione. Tuttavia, quella posizione di memoria è ora non valida. Per un verso, il suo valore non verrà aggiornato quando apporti modifiche alla struttura dati. Per un altro—più importante—la computer è ora libero di riutilizzare quella memoria per altri scopi! Potresti finire per leggere dati completamente non correlati in seguito.

<figure>

<img alt="Two tables, depicting two futures, fut1 and fut2, each of which has one column and three rows, representing the result of having moved a future out of fut1 into fut2. The first, fut1, is grayed out, with a question mark in each index, representing unknown memory. The second, fut2, has 0 and 1 in the first and second rows and an arrow pointing from its third row back to the second row of fut1, representing a pointer that is referencing the old location in memory of the future before it was moved." src="img/trpl17-05.svg" class="center" />

<figcaption>Figura 17-5: Il risultato non sicuro dello spostamento di un tipo di dati auto-riferenziato</figcaption>

</figure>

Teoricamente, il compilatore Rust potrebbe provare ad aggiornare ogni riferimento a un oggetto ogni volta che viene spostato, ma ciò potrebbe aggiungere un sacco di overhead di prestazioni, specialmente se una rete intera di riferimenti deve essere aggiornata. Se potessimo invece assicurarci che la struttura dati in questione _non si muova in memoria_, non dovremmo aggiornare alcun riferimento. Questo è esattamente ciò per cui serve il borrow checker di Rust: in codice sicuro, ti impedisce di spostare qualsiasi elemento con un riferimento attivo ad esso.

`Pin` si basa su questo per darci la garanzia esatta di cui abbiamo bisogno. Quando _fissiamo_ (pin) un valore avvolgendo un puntatore a quel valore in `Pin`, non può più muoversi. Quindi, se hai `Pin<Box<SomeType>>`, fissi effettivamente il valore `SomeType`, _non_ il puntatore `Box`. La Figura 17-6 illustra questo processo.

<figure>

<img alt="Three boxes laid out side by side. The first is labeled “Pin”, the second “b1”, and the third “pinned”. Within “pinned” is a table labeled “fut”, with a single column; it represents a future with cells for each part of the data structure. Its first cell has the value “0”, its second cell has an arrow coming out of it and pointing to the fourth and final cell, which has the value “1” in it, and the third cell has dashed lines and an ellipsis to indicate there may be other parts to the data structure. All together, the “fut” table represents a future which is self-referential. An arrow leaves the box labeled “Pin”, goes through the box labeled “b1” and terminates inside the “pinned” box at the “fut” table." src="img/trpl17-06.svg" class="center" />

<figcaption>Figura 17-6: Fissaggio di un `Box` che punta a un tipo di future auto-riferenziato</figcaption>

</figure>

In effetti, il puntatore `Box` può ancora muoversi liberamente. Ricorda: ci interessa assicurarci che i dati infine referenziati restino al loro posto. Se un puntatore si muove, _ma i dati a cui punta_ sono nello stesso posto, come nella Figura 17-7, non c'è alcun potenziale problema. (Come esercizio indipendente, guarda la documentazione dei tipi così come il modulo `std::pin` e prova a capire come faresti questo con un `Pin` che avvolge un `Box`.) La chiave è che il tipo auto-riferenziato stesso non può muoversi, perché è ancora fissato.

<figure>

<img alt="Four boxes laid out in three rough columns, identical to the previous diagram with a change to the second column. Now there are two boxes in the second column, labeled “b1” and “b2”, “b1” is grayed out, and the arrow from “Pin” goes through “b2” instead of “b1”, indicating that the pointer has moved from “b1” to “b2”, but the data in “pinned” has not moved." src="img/trpl17-07.svg" class="center" />

<figcaption>Figura 17-7: Spostamento di un `Box` che punta a un tipo di future auto-riferenziato</figcaption>

</figure>

Tuttavia, la maggior parte dei tipi è perfettamente sicura da spostare, anche se si trovano dietro un puntatore `Pin`. Dobbiamo pensare al fissaggio solo quando gli elementi hanno riferimenti interni. I valori primitivi come numeri e booleani sono sicuri perché ovviamente non hanno alcun riferimento interno. Nemmeno la maggior parte dei tipi con cui lavori normalmente in Rust. Puoi spostare un `Vec`, ad esempio, senza preoccupazioni. Dato ciò che abbiamo visto finora, se avessi un `Pin<Vec<String>>`, dovresti fare tutto tramite le API sicure ma restrittive fornite da `Pin`, anche se un `Vec<String>` è sempre sicuro da spostare se non ci sono altri riferimenti ad esso. Abbiamo bisogno di un modo per dire al compilatore che è ok spostare elementi in casi come questo—ed è qui che entra in gioco `Unpin`.

`Unpin` è un trait marker, simile ai trait `Send` e `Sync` che abbiamo visto nel Capitolo 16, e quindi non ha funzionalità propria. I trait marker esistono solo per dire al compilatore che è sicuro usare il tipo che implementa un dato trait in un particolare contesto. `Unpin` informa il compilatore che un dato tipo _non_ deve mantenere alcuna garanzia sul fatto che il valore in questione possa essere spostato in sicurezza.

<!--
  The inline `<code>` in the next block is to allow the inline `<em>` inside it,
  matching what NoStarch does style-wise, and emphasizing within the text here
  that it is something distinct from a normal type.
-->

Proprio come con `Send` e `Sync`, il compilatore implementa `Unpin` automaticamente per tutti i tipi dove può dimostrare che è sicuro. Un caso speciale, ancora una volta simile a `Send` e `Sync`, è dove `Unpin` _non_ è implementato per un tipo. La notazione per questo è <code>impl !Unpin for <em>SomeType</em></code>, dove <code><em>SomeType</em></code> è il nome di un tipo che _deve_ mantenere quelle garanzie per essere sicuro ogni volta che un puntatore a quel tipo è usato in un `Pin`.

In altre parole, ci sono due cose da tenere a mente riguardo alla relazione tra `Pin` e `Unpin`. Primo, `Unpin` è il caso "normale", e `!Unpin` è il caso speciale. Secondo, se un tipo implementa `Unpin` o `!Unpin` _solo_ conta quando stai usando un puntatore fissato a quel tipo come <code>Pin<&mut <em>SomeType</em>></code>.

Per renderlo concreto, pensa a una `String`: ha una lunghezza e i caratteri Unicode che la compongono. Possiamo avvolgere una `String` in `Pin`, come visto nella Figura 17-8. Tuttavia, `String` implementa automaticamente `Unpin`, così come la maggior parte degli altri tipi in Rust.

<figure>

<img alt="A box labeled “Pin” on the left with an arrow going from it to a box labeled “String” on the right. The “String” box contains the data 5usize, representing the length of the string, and the letters “h”, “e”, “l”, “l”, and “o” representing the characters of the string “hello” stored in this String instance. A dotted rectangle surrounds the “String” box and its label, but not the “Pin” box." src="img/trpl17-08.svg" class="center" />

<figcaption>Figura 17-8: Fissaggio di una `String`; la linea tratteggiata indica che la `String` implementa il trait `Unpin` e quindi non è fissata</figcaption>

</figure>

Di conseguenza, possiamo fare cose che sarebbero illegali se `String` implementasse `!Unpin` invece, come sostituire una stringa con un'altra nella stessa identica posizione in memoria come nella Figura 17-9. Questo non viola il contratto di `Pin`, perché `String` non ha riferimenti interni che la rendano non sicura da spostare. Questo è precisamente il motivo per cui implementa `Unpin` piuttosto che `!Unpin`.

<figure>

<img alt="The same “hello” string data from the previous example, now labeled “s1” and grayed out. The “Pin” box from the previous example now points to a different String instance, one that is labeled “s2”, is valid, has a length of 7usize, and contains the characters of the string “goodbye”. s2 is surrounded by a dotted rectangle because it, too, implements the Unpin trait." src="img/trpl17-09.svg" class="center" />

<figcaption>Figura 17-9: Sostituzione della `String` con una `String` completamente diversa in memoria</figcaption>

</figure>

Ora sappiamo abbastanza per capire gli errori riportati per quella chiamata `join_all` dalla Lista 17-23. Inizialmente abbiamo provato a spostare i future prodotti dai blocchi async in un `Vec<Box<dyn Future<Output = ()>>>`, ma come abbiamo visto, quei future possono avere riferimenti interni, quindi non implementano automaticamente `Unpin`. Una volta che li fissiamo, possiamo passare il tipo `Pin` risultante nel `Vec`, sicuri che i dati sottostanti nei future _non_ verranno spostati. La Lista 17-24 mostra come correggere il codice chiamando la macro `pin!` dove ciascuno dei tre future è definito e aggiustando il tipo di trait object.

<Listing number="17-24" caption="Fissaggio dei future per abilitare il loro spostamento nel vettore">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-24/src/main.rs:here}}
```

</Listing>

Questo esempio ora compila ed esegue, e potremmo aggiungere o rimuovere future dal vettore al runtime e unirli tutti.

`Pin` e `Unpin` sono principalmente importanti per costruire librerie di basso livello, o quando stai costruendo un runtime stesso, piuttosto che per il codice Rust quotidiano. Tuttavia, quando vedi questi trait nei messaggi di errore, ora avrai un'idea migliore di come correggere il tuo codice!

> Nota: Questa combinazione di `Pin` e `Unpin` rende possibile implementare in sicurezza un'intera classe di tipi complessi in Rust che altrimenti risulterebbero impegnativi perché sono auto-riferenziati. I tipi che richiedono `Pin` compaiono più comunemente nell'async Rust oggi, ma ogni tanto potresti vederli anche in altri contesti.
>
> I dettagli su come funzionano `Pin` e `Unpin`, e le regole che devono mantenere, sono trattati estesamente nella documentazione API di `std::pin`, quindi se sei interessato ad approfondire, è un ottimo punto di partenza.
>
> Se vuoi capire come funzionano le cose sotto il cofano in ancora più dettaglio, vedi i Capitoli [2][under-the-hood]<!-- ignore --> e [4][pinning]<!-- ignore --> di [_Asynchronous Programming in Rust_][async-book].

### Il trait `Stream` {#the-stream-trait}

Ora che hai una comprensione più profonda dei trait `Future`, `Pin` e `Unpin`, possiamo rivolgere la nostra attenzione al trait `Stream`. Come hai imparato prima nel capitolo, gli stream sono simili agli iteratori asincroni. A differenza di `Iterator` e `Future`, tuttavia, `Stream` non ha una definizione nella libreria standard al momento della stesura, ma _c'è_ una definizione molto comune dal crate `futures` usata in tutto l'ecosistema.

Rivediamo le definizioni dei trait `Iterator` e `Future` prima di guardare come un trait `Stream` potrebbe unirli. Da `Iterator`, abbiamo l'idea di una sequenza: il suo metodo `next` fornisce un `Option<Self::Item>`. Da `Future`, abbiamo l'idea di prontezza nel tempo: il suo metodo `poll` fornisce un `Poll<Self::Output>`. Per rappresentare una sequenza di elementi che diventano pronti nel tempo, definiamo un trait `Stream` che mette insieme quelle caratteristiche:

```rust
use std::pin::Pin;
use std::task::{Context, Poll};

trait Stream {
    type Item;

    fn poll_next(
        self: Pin<&mut Self>,
        cx: &mut Context<'_>
    ) -> Poll<Option<Self::Item>>;
}
```

Il trait `Stream` definisce un tipo associato chiamato `Item` per il tipo degli elementi prodotti dallo stream. Questo è simile a `Iterator`, dove possono esserci da zero a molti elementi, e a differenza di `Future`, dove c'è sempre un singolo `Output`, anche se è il tipo unitario `()`.

`Stream` definisce anche un metodo per ottenere quegli elementi. Lo chiamiamo `poll_next`, per chiarire che interroga (poll) nello stesso modo in cui fa `Future::poll` e produce una sequenza di elementi nello stesso modo in cui fa `Iterator::next`. Il suo tipo di restituzione combina `Poll` con `Option`. Il tipo esterno è `Poll`, perché deve essere controllato per la prontezza, proprio come un future. Il tipo interno è `Option`, perché deve segnalare se ci sono più messaggi, proprio come un iteratore.

Qualcosa di molto simile a questa definizione probabilmente finirà per far parte della libreria standard di Rust. Nel frattempo, fa parte della cassetta degli attrezzi della maggior parte dei runtime, quindi puoi fare affidamento su di essa, e tutto ciò che tratteremo di seguito dovrebbe generalmente applicarsi!

Negli esempi che abbiamo visto nella sezione ["Stream: Future in sequenza"][streams]<!-- ignore -->, però, non abbiamo usato `poll_next` _né_ `Stream`, ma abbiamo usato `next` e `StreamExt`. Potremmo _lavorare_ direttamente in termini di API `poll_next` scrivendo a mano le nostre macchine a stati `Stream`, ovviamente, proprio come potremmo _lavorare_ con i future direttamente tramite il loro metodo `poll`. Usare `await` è molto più piacevole, però, e il trait `StreamExt` fornisce il metodo `next` così possiamo fare proprio questo:

```rust
{{#rustdoc_include ../listings/ch17-async-await/no-listing-stream-ext/src/lib.rs:here}}
```

<!--
TODO: update this if/when tokio/etc. update their MSRV and switch to using async functions
in traits, since the lack thereof is the reason they do not yet have this.
-->

> Nota: La definizione effettiva che abbiamo usato prima nel capitolo sembra leggermente diversa da questa, perché supporta versioni di Rust che non supportavano ancora l'uso di funzioni async nei trait. Di conseguenza, sembra così:
>
> ```rust,ignore
> fn next(&mut self) -> Next<'_, Self> where Self: Unpin;
> ```
>
> Quel tipo `Next` è una `struct` che implementa `Future` e ci permette di nominare il lifetime del riferimento a `self` con `Next<'_, Self>`, così che `await` possa funzionare con questo metodo.

Il trait `StreamExt` è anche la casa di tutti i metodi interessanti disponibili da usare con gli stream. `StreamExt` è implementato automaticamente per ogni tipo che implementa `Stream`, ma questi trait sono definiti separatamente per consentire alla comunità di iterare sulle API di convenienza senza influenzare il trait fondamentale.

Nella versione di `StreamExt` usata nel crate `trpl`, il trait non solo definisce il metodo `next` ma fornisce anche un'implementazione predefinita di `next` che gestisce correttamente i dettagli della chiamata a `Stream::poll_next`. Questo significa che anche quando devi scrivere il tuo tipo di dati di streaming, devi _solo_ implementare `Stream`, e poi chiunque usi il tuo tipo di dati può usare `StreamExt` e i suoi metodi con esso automaticamente.

Questo è tutto ciò che tratteremo per i dettagli di basso livello su questi trait. Per concludere, consideriamo come i future (inclusi gli stream), i task e i thread si incastrano tutti insieme!

{{#quiz ../quizzes/async-05-traits-for-async.toml}}

[message-passing]: ch17-02-concurrency-with-async.md#sending-data-between-two-tasks-using-message-passing
[ch-18]: ch18-00-oop.html
[async-book]: https://rust-lang.github.io/async-book/
[under-the-hood]: https://rust-lang.github.io/async-book/02_execution/01_chapter.html
[pinning]: https://rust-lang.github.io/async-book/04_pinning/01_chapter.html
[first-async]: ch17-01-futures-and-syntax.html#our-first-async-program
[any-number-futures]: ch17-03-more-futures.html#working-with-any-number-of-futures
[streams]: ch17-04-streams.html
