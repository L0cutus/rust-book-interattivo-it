## Concorrenza con stato condiviso {#shared-state-concurrency}

Il passaggio di messaggi è un ottimo modo per gestire la concorrenza, ma non è l'unico. Un altro metodo consiste nel far accedere più thread agli stessi dati condivisi. Consideriamo di nuovo questa parte dello slogan della documentazione del linguaggio Go: "Non comunicare condividendo la memoria".

Come sarebbe comunicare condividendo la memoria? Inoltre, perché gli entusiasti del passaggio di messaggi sconsigliano di usare la condivisione della memoria?

In un certo senso, i canali in qualsiasi linguaggio di programmazione sono simili all'ownership singola perché, una volta trasferito un valore attraverso un canale, non dovresti più usare quel valore. La concorrenza con memoria condivisa è simile all'ownership multipla: più thread possono accedere alla stessa posizione di memoria contemporaneamente. Come hai visto nel Capitolo 15, dove i puntatori intelligenti hanno reso possibile l'ownership multipla, l'ownership multipla può aggiungere complessità perché questi diversi proprietari devono essere gestiti. Il sistema di tipi di Rust e le regole di ownership aiutano notevolmente a gestire questa complessità in modo corretto. Per un esempio, diamo un'occhiata ai mutex, uno dei primitivi di concorrenza più comuni per la memoria condivisa.

<!-- Old headings. Do not remove or links may break. -->

<a id="using-mutexes-to-allow-access-to-data-from-one-thread-at-a-time"></a>

### Controllare l'accesso con i Mutex {#controlling-access-with-mutexes}

_Mutex_ è un'abbreviazione per _mutual exclusion_ (esclusione reciproca), nel senso che un mutex consente solo a un thread di accedere a certi dati in un dato momento. Per accedere ai dati in un mutex, un thread deve prima segnalare che desidera l'accesso chiedendo di acquisire il lock del mutex. Il _lock_ è una struttura dati che fa parte del mutex e tiene traccia di chi ha attualmente l'accesso esclusivo ai dati. Pertanto, si dice che il mutex _protegge_ i dati che contiene tramite il sistema di locking.

I mutex hanno la reputazione di essere difficili da usare perché devi ricordare due regole:

1. Devi tentare di acquisire il lock prima di usare i dati.
2. Quando hai finito con i dati protetti dal mutex, devi sbloccare i dati in modo che altri thread possano acquisire il lock.

Per una metafora del mondo reale di un mutex, immagina un dibattito a una conferenza con un solo microfono. Prima che un membro del panel possa parlare, deve chiedere o segnalare che vuole usare il microfono. Quando ottiene il microfono, può parlare per tutto il tempo che desidera e poi passare il microfono al prossimo membro del panel che chiede di parlare. Se un membro del panel dimentica di passare il microfono quando ha finito, nessun altro potrà parlare. Se la gestione del microfono condiviso va storta, il panel non funzionerà come previsto!

La gestione dei mutex può essere incredibilmente complicata da fare correttamente, ed è per questo che così tante persone sono entusiaste dei canali. Tuttavia, grazie al sistema di tipi di Rust e alle regole di ownership, non puoi sbagliare a bloccare e sbloccare.

#### L'API di `Mutex<T>` {#the-api-of-mutext}

Come esempio di come usare un mutex, iniziamo usando un mutex in un contesto a thread singolo, come mostrato nella Lista 16-12.

<Listing number="16-12" file-name="src/main.rs" caption="Exploring the API of `Mutex<T>` in un contesto a thread singolo per semplicità">

```rust
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-12/src/main.rs}}
```

</Listing>

Come per molti tipi, creiamo un `Mutex<T>` usando la funzione associata `new`. Per accedere ai dati all'interno del mutex, usiamo il metodo `lock` per acquisire il lock. Questa chiamata bloccherà il thread corrente in modo che non possa fare alcun lavoro finché non sarà il suo turno di avere il lock.

La chiamata a `lock` fallirebbe se un altro thread che detiene il lock andasse in panic. In quel caso, nessuno sarebbe mai in grado di ottenere il lock, quindi abbiamo scelto di usare `unwrap` e far andare in panic questo thread se ci troviamo in quella situazione.

Dopo aver acquisito il lock, possiamo trattare il valore restituito, chiamato `num` in questo caso, come un riferimento mutabile ai dati interni. Il sistema di tipi assicura che acquisiamo un lock prima di usare il valore in `m`. Il tipo di `m` è `Mutex<i32>`, non `i32`, quindi _devi_ chiamare `lock` per poter usare il valore `i32`. Non possiamo dimenticarcene; il sistema di tipi non ci permetterà di accedere all'`i32` interno altrimenti.

La chiamata a `lock` restituisce un tipo chiamato `MutexGuard`, avvolto in un `LockResult` che abbiamo gestito con la chiamata a `unwrap`. Il tipo `MutexGuard` implementa `Deref` per puntare ai nostri dati interni; il tipo ha anche un'implementazione di `Drop` che rilascia il lock automaticamente quando un `MutexGuard` esce dall'ambito (scope), il che accade alla fine dell'ambito interno. Di conseguenza, non rischiamo di dimenticare di rilasciare il lock e bloccare il mutex dall'essere usato da altri thread perché il rilascio del lock avviene automaticamente.

Dopo aver rilasciato il lock, possiamo stampare il valore del mutex e vedere che siamo stati in grado di cambiare l'`i32` interno a `6`.

<!-- Old headings. Do not remove or links may break. -->

<a id="sharing-a-mutext-between-multiple-threads"></a>

#### Accesso condiviso a `Mutex<T>` {#shared-access-to-mutext}

Ora proviamo a condividere un valore tra più thread usando `Mutex<T>`. Avvieremo 10 thread e faremo sì che ognuno incrementi un valore di contatore di 1, così il contatore passerà da 0 a 10. L'esempio nella Lista 16-13 avrà un errore del compilatore, e useremo quell'errore per imparare di più sull'uso di `Mutex<T>` e su come Rust ci aiuta a usarlo correttamente.

<Listing number="16-13" file-name="src/main.rs" caption="Ten threads, each incrementing a counter guarded by a `Mutex<T>`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-13/src/main.rs}}
```

</Listing>

Creiamo una variabile `counter` per contenere un `i32` dentro un `Mutex<T>`, come abbiamo fatto nella Lista 16-12. Successivamente, creiamo 10 thread iterando su un intervallo di numeri. Usiamo `thread::spawn` e diamo a tutti i thread la stessa closure: una che sposta il counter nel thread, acquisisce un lock sul `Mutex<T>` chiamando il metodo `lock`, e poi aggiunge 1 al valore nel mutex. Quando un thread finisce di eseguire la sua closure, `num` uscirà dall'ambito (scope) e rilascerà il lock in modo che un altro thread possa acquisirlo.

Nel thread principale, raccogliamo tutti gli handle di join. Poi, come abbiamo fatto nella Lista 16-2, chiamiamo `join` su ogni handle per assicurarci che tutti i thread finiscano. A quel punto, il thread principale acquisirà il lock e stamperà il risultato di questo programma.

Abbiamo anticipato che questo esempio non sarebbe compilato. Ora scopriamo perché!

```console
{{#include ../listings/ch16-fearless-concurrency/listing-16-13/output.txt}}
```

Il messaggio di errore afferma che il valore `counter` è stato spostato nell'iterazione precedente del ciclo. Rust ci sta dicendo che non possiamo spostare l'ownership del lock `counter` in più thread. Correggiamo l'errore del compilatore con il metodo di ownership multipla discusso nel Capitolo 15.

#### Ownership multipla con più thread {#multiple-ownership-with-multiple-threads}

Nel Capitolo 15, abbiamo dato un valore a più proprietari usando il puntatore intelligente `Rc<T>` per creare un valore con conteggio dei riferimenti. Facciamo la stessa cosa qui e vediamo cosa succede. Avvolgeremo il `Mutex<T>` in un `Rc<T>` nella Lista 16-14 e cloneremo l'`Rc<T>` prima di spostare l'ownership nel thread.

<Listing number="16-14" file-name="src/main.rs" caption="Attempting to use `Rc<T>` per permettere a più thread di possedere il `Mutex<T>`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-14/src/main.rs}}
```

</Listing>

Ancora una volta, compiliamo e otteniamo... errori diversi! Il compilatore ci sta insegnando molto:

```console
{{#include ../listings/ch16-fearless-concurrency/listing-16-14/output.txt}}
```

Wow, quel messaggio di errore è molto prolisso! Ecco la parte importante su cui concentrarsi: `` `Rc<Mutex<i32>>` cannot be sent between threads safely ``. Il compilatore ci sta anche dicendo la ragione per cui: `` the trait `Send` is not implemented for `Rc<Mutex<i32>>` ``. Parleremo di `Send` nella prossima sezione: è uno dei trait che assicura che i tipi che usiamo con i thread siano destinati all'uso in situazioni concorrenti.

Sfortunatamente, `Rc<T>` non è sicuro da condividere tra thread. Quando `Rc<T>` gestisce il conteggio dei riferimenti, aggiunge al conteggio per ogni chiamata a `clone` e sottrae dal conteggio quando ogni clone viene rilasciato. Ma non usa alcun primitivo di concorrenza per assicurarsi che le modifiche al conteggio non possano essere interrotte da un altro thread. Questo potrebbe portare a conteggi errati—bug sottili che potrebbero a loro volta portare a perdite di memoria o a un valore che viene rilasciato prima che abbiamo finito di usarlo. Ciò di cui abbiamo bisogno è un tipo che sia esattamente come `Rc<T>`, ma che apporti modifiche al conteggio dei riferimenti in modo sicuro per i thread.

#### Conteggio atomico dei riferimenti con `Arc<T>` {#atomic-reference-counting-with-arct}

Fortunatamente, `Arc<T>` _è_ un tipo come `Rc<T>` che è sicuro da usare in situazioni concorrenti. La _a_ sta per _atomic_, il che significa che è un tipo con _conteggio atomico dei riferimenti_. Gli atomici sono un'ulteriore categoria di primitivi di concorrenza che non tratteremo in dettaglio qui: consulta la documentazione della libreria standard per [`std::sync::atomic`][atomic]<!-- ignore --> per maggiori dettagli. A questo punto, devi solo sapere che gli atomici funzionano come i tipi primitivi ma sono sicuri da condividere tra thread.

Potresti allora chiederti perché tutti i tipi primitivi non siano atomici e perché i tipi della libreria standard non siano implementati per usare `Arc<T>` per impostazione predefinita. La ragione è che la sicurezza dei thread comporta una penalità di prestazioni che vuoi pagare solo quando ne hai davvero bisogno. Se stai semplicemente eseguendo operazioni sui valori all'interno di un singolo thread, il tuo codice può funzionare più velocemente se non deve imporre le garanzie fornite dagli atomici.

Torniamo al nostro esempio: `Arc<T>` e `Rc<T>` hanno la stessa API, quindi correggiamo il nostro programma cambiando la riga `use`, la chiamata a `new` e la chiamata a `clone`. Il codice nella Lista 16-15 finalmente compilerà ed eseguirà.

<Listing number="16-15" file-name="src/main.rs" caption="Using an `Arc<T>` per avvolgere il `Mutex<T>` per poter condividere l'ownership tra più thread">

```rust
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-15/src/main.rs}}
```

</Listing>

Questo codice stamperà quanto segue:

<!-- Not extracting output because changes to this output aren't significant;
the changes are likely to be due to the threads running differently rather than
changes in the compiler -->

```text
Result: 10
```

Ce l'abbiamo fatta! Abbiamo contato da 0 a 10, il che potrebbe non sembrare molto impressionante, ma ci ha insegnato molto su `Mutex<T>` e sulla sicurezza dei thread. Potresti anche usare la struttura di questo programma per fare operazioni più complicate che semplicemente incrementare un contatore. Usando questa strategia, puoi dividere un calcolo in parti indipendenti, distribuire quelle parti tra i thread, e poi usare un `Mutex<T>` per far sì che ogni thread aggiorni il risultato finale con la sua parte.

Nota che se stai facendo semplici operazioni numeriche, ci sono tipi più semplici dei tipi `Mutex<T>` forniti dal [modulo `std::sync::atomic` della libreria standard][atomic]<!-- ignore -->. Questi tipi forniscono un accesso atomico, sicuro e concorrente ai tipi primitivi. Abbiamo scelto di usare `Mutex<T>` con un tipo primitivo per questo esempio in modo da poterci concentrare su come funziona `Mutex<T>`.

<!-- Old headings. Do not remove or links may break. -->

<a id="similarities-between-refcelltrct-and-mutextarct"></a>

### Confronto tra `RefCell<T>`/`Rc<T>` e `Mutex<T>`/`Arc<T>` {#comparing-refcelltrct-and-mutextarct}

Potresti aver notato che `counter` è immutabile ma che potremmo ottenere un riferimento mutabile al valore al suo interno; questo significa che `Mutex<T>` fornisce mutabilità interna, come fa la famiglia `Cell`. Nello stesso modo in cui abbiamo usato `RefCell<T>` nel Capitolo 15 per permetterci di modificare i contenuti dentro un `Rc<T>`, usiamo `Mutex<T>` per modificare i contenuti dentro un `Arc<T>`.

Un altro dettaglio da notare è che Rust non può proteggerti da tutti i tipi di errori logici quando usi `Mutex<T>`. Ricorda dal Capitolo 15 che usare `Rc<T>` comportava il rischio di creare cicli di riferimenti, dove due valori `Rc<T>` si riferiscono l'uno all'altro, causando perdite di memoria. Allo stesso modo, `Mutex<T>` comporta il rischio di creare _deadlock_. Questi si verificano quando un'operazione deve bloccare due risorse e due thread hanno acquisito ciascuno uno dei lock, facendoli aspettare l'uno l'altro per sempre. Se sei interessato ai deadlock, prova a creare un programma Rust che abbia un deadlock; poi, studia le strategie di mitigazione dei deadlock per i mutex in qualsiasi linguaggio e prova a implementarle in Rust. La documentazione dell'API della libreria standard per `Mutex<T>` e `MutexGuard` offre informazioni utili.

Concluderemo questo capitolo parlando dei trait `Send` e `Sync` e di come possiamo usarli con tipi personalizzati.

{{#quiz ../quizzes/ch16-03-shared-state.toml}}

[atomic]: https://doc.rust-lang.org/std/sync/atomic/index.html
