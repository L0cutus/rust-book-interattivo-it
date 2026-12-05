## `RefCell<T>` e il pattern di mutabilità interna {#refcellt-and-the-interior-mutability-pattern}

La _mutabilità interna_ è un pattern di progettazione in Rust che consente di modificare i dati anche quando esistono riferimenti immutabili a quei dati; normalmente, questa azione è vietata dalle regole del prestito (borrowing). Per modificare i dati, il pattern utilizza codice `unsafe` all'interno di una struttura dati per aggirare le solite regole di Rust che governano la mutabilità e il prestito. Il codice unsafe indica al compilatore che stiamo controllando manualmente le regole invece di affidarci al compilatore affinché le controlli per noi; discuteremo il codice unsafe più approfonditamente nel Capitolo 20.

Possiamo utilizzare tipi che impiegano il pattern di mutabilità interna solo quando possiamo garantire che le regole del prestito saranno rispettate a runtime, anche se il compilatore non può garantirlo. Il codice `unsafe` coinvolto viene quindi incapsulato in un'API sicura, e il tipo esterno rimane comunque immutabile.

Esploriamo questo concetto esaminando il tipo `RefCell<T>` che segue il pattern di mutabilità interna.

<!-- Old headings. Do not remove or links may break. -->

<a id="enforcing-borrowing-rules-at-runtime-with-refcellt"></a>

### Applicare le regole del prestito a runtime {#enforcing-borrowing-rules-at-runtime}

A differenza di `Rc<T>`, il tipo `RefCell<T>` rappresenta un'unica ownership sui dati che contiene. Quindi, cosa rende `RefCell<T>` diverso da un tipo come `Box<T>`? Ricorda le regole del prestito che hai imparato nel Capitolo 4:

- In qualsiasi momento, puoi avere _o_ un riferimento mutabile o qualsiasi numero di riferimenti immutabili (ma non entrambi).
- I riferimenti devono sempre essere validi.

Con i riferimenti e `Box<T>`, gli invarianti delle regole del prestito sono applicati a tempo di compilazione. Con `RefCell<T>`, questi invarianti sono applicati _a runtime_. Con i riferimenti, se infrangi queste regole, otterrai un errore del compilatore. Con `RefCell<T>`, se infrangi queste regole, il tuo programma andrà in panic e terminerà.

I vantaggi del controllo delle regole del prestito a tempo di compilazione sono che gli errori vengono rilevati prima nel processo di sviluppo e non c'è alcun impatto sulle prestazioni a runtime perché tutta l'analisi viene completata in anticipo. Per queste ragioni, il controllo delle regole del prestito a tempo di compilazione è la scelta migliore nella maggior parte dei casi, ed è per questo che è il comportamento predefinito di Rust.

Il vantaggio del controllo delle regole del prestito a runtime invece è che vengono consentiti alcuni scenari di sicurezza della memoria che sarebbero stati vietati dai controlli a tempo di compilazione. L'analisi statica, come quella del compilatore Rust, è intrinsecamente conservativa. Alcune proprietà del codice sono impossibili da rilevare analizzando il codice: l'esempio più famoso è il Problema della Fermata (Halting Problem), che va oltre l'ambito di questo libro ma è un argomento interessante da approfondire.

Poiché alcune analisi sono impossibili, se il compilatore Rust non può essere sicuro che il codice rispetti le regole di ownership, potrebbe rifiutare un programma corretto; in questo modo, è conservativo. Se Rust accettasse un programma errato, gli utenti non potrebbero fidarsi delle garanzie che Rust offre. Tuttavia, se Rust rifiuta un programma corretto, il programmatore sarà inconveniente, ma non accadrà nulla di catastrofico. Il tipo `RefCell<T>` è utile quando sei sicuro che il tuo codice segua le regole del prestito ma il compilatore non è in grado di comprenderlo e garantirlo.

Simile a `Rc<T>`, `RefCell<T>` è destinato solo all'uso in scenari single-threaded e ti darà un errore a tempo di compilazione se provi a usarlo in un contesto multithreaded. Parleremo di come ottenere la funzionalità di `RefCell<T>` in un programma multithreaded nel Capitolo 16.

Ecco un riepilogo delle ragioni per scegliere `Box<T>`, `Rc<T>` o `RefCell<T>`:

- `Rc<T>` consente più proprietari degli stessi dati; `Box<T>` e `RefCell<T>` hanno un singolo proprietario.
- `Box<T>` consente prestiti immutabili o mutabili controllati a tempo di compilazione; `Rc<T>` consente solo prestiti immutabili controllati a tempo di compilazione; `RefCell<T>` consente prestiti immutabili o mutabili controllati a runtime.
- Poiché `RefCell<T>` consente prestiti mutabili controllati a runtime, puoi modificare il valore all'interno del `RefCell<T>` anche quando il `RefCell<T>` è immutabile.

Modificare il valore all'interno di un valore immutabile è il pattern di mutabilità interna. Vediamo una situazione in cui la mutabilità interna è utile ed esaminiamo come è possibile.

<!-- Old headings. Do not remove or links may break. -->

<a id="interior-mutability-a-mutable-borrow-to-an-immutable-value"></a>

### Utilizzare la mutabilità interna {#using-interior-mutability}

Una conseguenza delle regole del prestito è che quando hai un valore immutabile, non puoi prestarlo in modo mutabile. Ad esempio, questo codice non verrà compilato:

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch15-smart-pointers/no-listing-01-cant-borrow-immutable-as-mutable/src/main.rs}}
```

Se provassi a compilare questo codice, otterresti il seguente errore:

```console
{{#include ../listings/ch15-smart-pointers/no-listing-01-cant-borrow-immutable-as-mutable/output.txt}}
```

Tuttavia, ci sono situazioni in cui sarebbe utile che un valore si modifichi da solo nei suoi metodi ma appaia immutabile ad altro codice. Il codice esterno ai metodi del valore non sarebbe in grado di modificare il valore. L'uso di `RefCell<T>` è un modo per ottenere la capacità di avere mutabilità interna, ma `RefCell<T>` non aggira completamente le regole del prestito: il borrow checker nel compilatore consente questa mutabilità interna, e le regole del prestito sono controllate a runtime invece. Se violi le regole, otterrai un `panic!` invece di un errore del compilatore.

Lavoriamo attraverso un esempio pratico in cui possiamo usare `RefCell<T>` per modificare un valore immutabile e vediamo perché è utile.

<!-- Old headings. Do not remove or links may break. -->

<a id="a-use-case-for-interior-mutability-mock-objects"></a>

#### Testare con oggetti mock {#testing-with-mock-objects}

A volte durante i test, un programmatore utilizzerà un tipo al posto di un altro tipo, per osservare un comportamento particolare e affermare che è implementato correttamente. Questo tipo segnaposto è chiamato _test double_. Pensalo nel senso di una controfigura nel cinema, dove una persona sostituisce un attore per eseguire una scena particolarmente difficile. I test double sostituiscono altri tipi quando eseguiamo i test. Gli _oggetti mock_ sono tipi specifici di test double che registrano cosa succede durante un test in modo da poter affermare che le azioni corrette sono state eseguite.

Rust non ha oggetti nello stesso senso in cui altri linguaggi hanno oggetti, e Rust non ha la funzionalità di oggetto mock integrata nella libreria standard come alcuni altri linguaggi fanno. Tuttavia, puoi sicuramente creare una struct che servirà agli stessi scopi di un oggetto mock.

Ecco lo scenario che testeremo: creeremo una libreria che tiene traccia di un valore rispetto a un valore massimo e invia messaggi basati su quanto il valore corrente è vicino al valore massimo. Questa libreria potrebbe essere usata per tenere traccia della quota di un utente per il numero di chiamate API che è autorizzato a fare, ad esempio.

La nostra libreria fornirà solo la funzionalità di tracciare quanto un valore è vicino al massimo e quali messaggi dovrebbero essere inviati in quali momenti. Le applicazioni che usano la nostra libreria dovranno fornire il meccanismo per inviare i messaggi: l'applicazione potrebbe mostrare il messaggio direttamente all'utente, inviare un'email, inviare un messaggio di testo o fare qualcos'altro. La libreria non ha bisogno di conoscere quel dettaglio. Tutto ciò che le serve è qualcosa che implementa un trait che forniremo, chiamato `Messenger`. La Listing 15-20 mostra il codice della libreria.

<Listing number="15-20" file-name="src/lib.rs" caption="Una libreria per tenere traccia di quanto un valore è vicino a un valore massimo e avvisare quando il valore raggiunge certi livelli">

```rust,noplayground
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-20/src/lib.rs}}
```

</Listing>

Una parte importante di questo codice è che il trait `Messenger` ha un metodo chiamato `send` che prende un riferimento immutabile a `self` e il testo del messaggio. Questo trait è l'interfaccia che il nostro oggetto mock deve implementare affinché il mock possa essere usato nello stesso modo in cui viene usato un oggetto reale. L'altra parte importante è che vogliamo testare il comportamento del metodo `set_value` su `LimitTracker`. Possiamo cambiare ciò che passiamo per il parametro `value`, ma `set_value` non restituisce nulla su cui fare affermazioni. Vogliamo essere in grado di dire che se creiamo un `LimitTracker` con qualcosa che implementa il trait `Messenger` e un valore particolare per `max`, al messenger viene detto di inviare i messaggi appropriati quando passiamo numeri diversi per `value`.

Abbiamo bisogno di un oggetto mock che, invece di inviare un'email o un messaggio di testo quando chiamiamo `send`, tenga solo traccia dei messaggi che gli viene detto di inviare. Possiamo creare una nuova istanza dell'oggetto mock, creare un `LimitTracker` che usa l'oggetto mock, chiamare il metodo `set_value` su `LimitTracker`, e poi verificare che l'oggetto mock abbia i messaggi che ci aspettiamo. La Listing 15-21 mostra un tentativo di implementare un oggetto mock per fare proprio questo, ma il borrow checker non lo consente.

<Listing number="15-21" file-name="src/lib.rs" caption="Un tentativo di implementare un `MockMessenger` che non è consentito dal borrow checker">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-21/src/lib.rs:here}}
```

</Listing>

Questo codice di test definisce una struct `MockMessenger` che ha un campo `sent_messages` con un `Vec` di valori `String` per tenere traccia dei messaggi che gli viene detto di inviare. Definiamo anche una funzione associata `new` per rendere conveniente creare nuovi valori `MockMessenger` che iniziano con una lista vuota di messaggi. Poi implementiamo il trait `Messenger` per `MockMessenger` in modo da poter dare un `MockMessenger` a un `LimitTracker`. Nella definizione del metodo `send`, prendiamo il messaggio passato come parametro e lo memorizziamo nella lista `sent_messages` del `MockMessenger`.

Nel test, stiamo testando cosa succede quando al `LimitTracker` viene detto di impostare `value` su qualcosa che è più del 75 percento del valore `max`. Prima, creiamo un nuovo `MockMessenger`, che inizierà con una lista vuota di messaggi. Poi, creiamo un nuovo `LimitTracker` e gli diamo un riferimento al nuovo `MockMessenger` e un valore `max` di `100`. Chiamiamo il metodo `set_value` sul `LimitTracker` con un valore di `80`, che è più del 75 percento di 100. Poi, affermiamo che la lista di messaggi che il `MockMessenger` sta tenendo traccia dovrebbe ora avere un messaggio al suo interno.

Tuttavia, c'è un problema con questo test, come mostrato qui:

```console
{{#include ../listings/ch15-smart-pointers/listing-15-21/output.txt}}
```

Non possiamo modificare il `MockMessenger` per tenere traccia dei messaggi, perché il metodo `send` prende un riferimento immutabile a `self`. Non possiamo nemmeno seguire il suggerimento del testo dell'errore di usare `&mut self` sia nel metodo `impl` che nella definizione del trait. Non vogliamo cambiare il trait `Messenger` solo per sake del testing. Invece, dobbiamo trovare un modo per far funzionare correttamente il nostro codice di test con il nostro design esistente.

Questa è una situazione in cui la mutabilità interna può aiutare! Memorizzeremo `sent_messages` all'interno di un `RefCell<T>`, e poi il metodo `send` sarà in grado di modificare `sent_messages` per memorizzare i messaggi che abbiamo visto. La Listing 15-22 mostra come appare.

<Listing number="15-22" file-name="src/lib.rs" caption="Using `RefCell<T>` per modificare un valore interno mentre il valore esterno è considerato immutabile">

```rust,noplayground
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-22/src/lib.rs:here}}
```

</Listing>

Il campo `sent_messages` è ora di tipo `RefCell<Vec<String>>` invece di `Vec<String>`. Nella funzione `new`, creiamo una nuova istanza di `RefCell<Vec<String>>` attorno al vettore vuoto.

Per l'implementazione del metodo `send`, il primo parametro è ancora un prestito immutabile di `self`, che corrisponde alla definizione del trait. Chiamiamo `borrow_mut` sul `RefCell<Vec<String>>` in `self.sent_messages` per ottenere un riferimento mutabile al valore all'interno del `RefCell<Vec<String>>`, che è il vettore. Poi, possiamo chiamare `push` sul riferimento mutabile al vettore per tenere traccia dei messaggi inviati durante il test.

L'ultima modifica che dobbiamo fare è nell'affermazione: per vedere quanti elementi ci sono nel vettore interno, chiamiamo `borrow` sul `RefCell<Vec<String>>` per ottenere un riferimento immutabile al vettore.

Ora che hai visto come usare `RefCell<T>`, approfondiamo come funziona!

<!-- Old headings. Do not remove or links may break. -->

<a id="keeping-track-of-borrows-at-runtime-with-refcellt"></a>

#### Tenere traccia dei prestiti a runtime {#tracking-borrows-at-runtime}

Quando creiamo riferimenti immutabili e mutabili, usiamo rispettivamente la sintassi `&` e `&mut`. Con `RefCell<T>`, usiamo i metodi `borrow` e `borrow_mut`, che fanno parte dell'API sicura che appartiene a `RefCell<T>`. Il metodo `borrow` restituisce il tipo di smart pointer `Ref<T>`, e `borrow_mut` restituisce il tipo di smart pointer `RefMut<T>`. Entrambi i tipi implementano `Deref`, quindi possiamo trattarli come riferimenti regolari.

Il `RefCell<T>` tiene traccia di quanti smart pointer `Ref<T>` e `RefMut<T>` sono attualmente attivi. Ogni volta che chiamiamo `borrow`, il `RefCell<T>` aumenta il suo conteggio di quanti prestiti immutabili sono attivi. Quando un valore `Ref<T>` esce dall'ambito (scope), il conteggio dei prestiti immutabili diminuisce di 1. Proprio come le regole del prestito a tempo di compilazione, `RefCell<T>` ci consente di avere molti prestiti immutabili o un prestito mutabile in qualsiasi momento.

Se proviamo a violare queste regole, invece di ottenere un errore del compilatore come faremmo con i riferimenti, l'implementazione di `RefCell<T>` andrà in panic a runtime. La Listing 15-23 mostra una modifica dell'implementazione di `send` nella Listing 15-22. Stiamo deliberatamente cercando di creare due prestiti mutabili attivi per lo stesso ambito per illustrare che `RefCell<T>` ci impedisce di farlo a runtime.

<Listing number="15-23" file-name="src/lib.rs" caption="Creating two mutable references in the same scope to see that `RefCell<T>` andrà in panic">

```rust,ignore,panics
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-23/src/lib.rs:here}}
```

</Listing>

Creiamo una variabile `one_borrow` per lo smart pointer `RefMut<T>` restituito da `borrow_mut`. Poi, creiamo un altro prestito mutabile nello stesso modo nella variabile `two_borrow`. Questo crea due riferimenti mutabili nello stesso ambito, il che non è consentito. Quando eseguiamo i test per la nostra libreria, il codice nella Listing 15-23 verrà compilato senza errori, ma il test fallirà:

```console
{{#include ../listings/ch15-smart-pointers/listing-15-23/output.txt}}
```

Nota che il codice è andato in panic con il messaggio `already borrowed: BorrowMutError`. Questo è come `RefCell<T>` gestisce le violazioni delle regole del prestito a runtime.

Scegliere di catturare gli errori di prestito a runtime piuttosto che a tempo di compilazione, come abbiamo fatto qui, significa che potresti trovare errori nel tuo codice più tardi nel processo di sviluppo: forse non fino a quando il tuo codice non è stato distribuito in produzione. Inoltre, il tuo codice subirebbe una piccola penalità di prestazioni a runtime come risultato del tenere traccia dei prestiti a runtime piuttosto che a tempo di compilazione. Tuttavia, usare `RefCell<T>` rende possibile scrivere un oggetto mock che può modificarsi per tenere traccia dei messaggi che ha visto mentre lo usi in un contesto in cui sono consentiti solo valori immutabili. Puoi usare `RefCell<T>` nonostante i suoi compromessi per ottenere più funzionalità di quelle fornite dai riferimenti regolari.

<!-- Old headings. Do not remove or links may break. -->

<a id="having-multiple-owners-of-mutable-data-by-combining-rc-t-and-ref-cell-t"></a>
<a id="allowing-multiple-owners-of-mutable-data-with-rct-and-refcellt"></a>

### Consentire più proprietari di dati mutabili {#allowing-multiple-owners-of-mutable-data}

Un modo comune di usare `RefCell<T>` è in combinazione con `Rc<T>`. Ricorda che `Rc<T>` ti consente di avere più proprietari di alcuni dati, ma fornisce solo accesso immutabile a quei dati. Se hai un `Rc<T>` che contiene un `RefCell<T>`, puoi ottenere un valore che può avere più proprietari _e_ che puoi modificare!

Ad esempio, ricorda l'esempio della lista cons nella Listing 15-18 dove abbiamo usato `Rc<T>` per consentire a più liste di condividere l'ownership di un'altra lista. Poiché `Rc<T>` contiene solo valori immutabili, non possiamo cambiare nessuno dei valori nella lista una volta che li abbiamo creati. Aggiungiamo `RefCell<T>` per la sua capacità di cambiare i valori nelle liste. La Listing 15-24 mostra che usando un `RefCell<T>` nella definizione di `Cons`, possiamo modificare il valore memorizzato in tutte le liste.

<Listing number="15-24" file-name="src/main.rs" caption="Using `Rc<RefCell<i32>>` per creare una `List` che possiamo modificare">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-24/src/main.rs}}
```

</Listing>

Creiamo un valore che è un'istanza di `Rc<RefCell<i32>>` e lo memorizziamo in una variabile chiamata `value` in modo da poterlo accedere direttamente in seguito. Poi, creiamo una `List` in `a` con una variante `Cons` che contiene `value`. Dobbiamo clonare `value` in modo che sia `a` che `value` abbiano l'ownership del valore interno `5` piuttosto che trasferire l'ownership da `value` ad `a` o far sì che `a` prenda in prestito da `value`.

Avvolgiamo la lista `a` in un `Rc<T>` in modo che quando creiamo le liste `b` e `c`, entrambe possano riferirsi ad `a`, che è ciò che abbiamo fatto nella Listing 15-18.

Dopo aver creato le liste in `a`, `b` e `c`, vogliamo aggiungere 10 al valore in `value`. Facciamo questo chiamando `borrow_mut` su `value`, che usa la funzione di dereferenziazione automatica di cui abbiamo discusso nel Capitolo 4 per dereferenziare l'`Rc<T>` al valore `RefCell<T>` interno. Il metodo `borrow_mut` restituisce uno smart pointer `RefMut<T>`, e usiamo l'operatore di dereferenziazione su di esso e cambiamo il valore interno.

Quando stampiamo `a`, `b` e `c`, possiamo vedere che hanno tutti il valore modificato di `15` piuttosto che `5`:

```console
{{#include ../listings/ch15-smart-pointers/listing-15-24/output.txt}}
```

Questa tecnica è piuttosto elegante! Usando `RefCell<T>`, abbiamo un valore `List` esteriormente immutabile. Ma possiamo usare i metodi su `RefCell<T>` che forniscono accesso alla sua mutabilità interna in modo da poter modificare i nostri dati quando ne abbiamo bisogno. I controlli a runtime delle regole del prestito ci proteggono dalle race condition sui dati, e a volte vale la pena scambiare un po' di velocità per questa flessibilità nelle nostre strutture dati. Nota che `RefCell<T>` non funziona per codice multithreaded! `Mutex<T>` è la versione thread-safe di `RefCell<T>`, e discuteremo `Mutex<T>` nel Capitolo 16.

{{#quiz ../quizzes/ch15-05-interior-mutability.toml}}

[wheres-the---operator]: ch05-03-method-syntax.html#wheres-the---operator
