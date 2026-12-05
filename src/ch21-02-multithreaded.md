<!-- Old headings. Do not remove or links may break. -->

<a id="turning-our-single-threaded-server-into-a-multithreaded-server"></a>
<a id="from-single-threaded-to-multithreaded-server"></a>

## Da un server a thread singolo a un server multithread {#from-a-single-threaded-to-a-multithreaded-server}

Al momento, il server elabora ogni richiesta a turno, il che significa che non elaborerà una seconda connessione finché la prima non avrà finito di essere elaborata. Se il server ricevesse sempre più richieste, questa esecuzione seriale sarebbe sempre meno ottimale. Se il server riceve una richiesta che richiede molto tempo per essere elaborata, le richieste successive dovranno attendere fino al completamento della richiesta lunga, anche se le nuove richieste potrebbero essere elaborate rapidamente. Dobbiamo risolvere questo problema, ma prima lo osserveremo in azione.

<!-- Old headings. Do not remove or links may break. -->

<a id="simulating-a-slow-request-in-the-current-server-implementation"></a>

### Simulare una richiesta lenta {#simulating-a-slow-request}

Esamineremo come una richiesta elaborata lentamente possa influenzare altre richieste fatte alla nostra attuale implementazione del server. La Listing 21-10 implementa la gestione di una richiesta a _/sleep_ con una risposta simulata lenta che farà dormire il server per cinque secondi prima di rispondere.

<Listing number="21-10" file-name="src/main.rs" caption="Simulare una richiesta lenta dormendo per cinque secondi">

```rust,no_run
{{#rustdoc_include ../listings/ch21-web-server/listing-21-10/src/main.rs:here}}
```

</Listing>

Siamo passati da `if` a `match` ora che abbiamo tre casi. Dobbiamo fare il match esplicitamente su una slice di `request_line` per fare il pattern-match contro i valori letterali di stringa; `match` non esegue il riferimento e il dereferenziamento automatici, come fa il metodo di uguaglianza.

Il primo ramo è lo stesso del blocco `if` della Listing 21-9. Il secondo ramo corrisponde a una richiesta a _/sleep_. Quando quella richiesta viene ricevuta, il server dormirà per cinque secondi prima di renderizzare la pagina HTML di successo. Il terzo ramo è lo stesso del blocco `else` della Listing 21-9.

Puoi vedere quanto è primitivo il nostro server: le librerie reali gestirebbero il riconoscimento di più richieste in un modo molto meno verboso!

Avvia il server usando `cargo run`. Poi, apri due finestre del browser: una per _http://127.0.0.1:7878_ e l'altra per _http://127.0.0.1:7878/sleep_. Se inserisci l'URI _/_ alcune volte, come prima, vedrai che risponde rapidamente. Ma se inserisci _/sleep_ e poi carichi _/_, vedrai che _/_ aspetta finché `sleep` non ha dormito per tutti i suoi cinque secondi prima di caricarsi.

Ci sono diverse tecniche che potremmo usare per evitare che le richieste si accumulino dietro una richiesta lenta, incluso l'uso di async come abbiamo fatto nel Capitolo 17; quella che implementeremo è un thread pool.

### Migliorare la throughput con un thread pool {#improving-throughput-with-a-thread-pool}

Un _thread pool_ è un gruppo di thread generati che sono pronti e in attesa di gestire un'attività. Quando il programma riceve una nuova attività, assegna uno dei thread nel pool all'attività, e quel thread elaborerà l'attività. I thread rimanenti nel pool sono disponibili per gestire qualsiasi altra attività che arriva mentre il primo thread sta elaborando. Quando il primo thread ha finito di elaborare la sua attività, viene restituito al pool di thread inattivi, pronto a gestire una nuova attività. Un thread pool ti permette di elaborare le connessioni in modo concorrente, aumentando la throughput del tuo server.

Limitiamo il numero di thread nel pool a un numero piccolo per proteggerci dagli attacchi DoS; se avessimo fatto creare al nostro programma un nuovo thread per ogni richiesta che arriva, qualcuno che fa 10 milioni di richieste al nostro server potrebbe causare il caos esaurendo tutte le risorse del nostro server e fermando l'elaborazione delle richieste.

Quindi, invece di generare un numero illimitato di thread, avremo un numero fisso di thread in attesa nel pool. Le richieste che arrivano vengono inviate al pool per l'elaborazione. Il pool manterrà una coda di richieste in entrata. Ognuno dei thread nel pool preleverà una richiesta da questa coda, gestirà la richiesta e poi chiederà un'altra richiesta alla coda. Con questo design, possiamo elaborare fino a _`N`_ richieste in modo concorrente, dove _`N`_ è il numero di thread. Se ogni thread sta rispondendo a una richiesta di lunga durata, le richieste successive possono ancora accumularsi nella coda, ma abbiamo aumentato il numero di richieste di lunga durata che possiamo gestire prima di raggiungere quel punto.

Questa tecnica è solo uno dei molti modi per migliorare la throughput di un web server. Altre opzioni che potresti esplorare sono il modello fork/join, il modello async I/O a thread singolo e il modello async I/O multithread. Se sei interessato a questo argomento, puoi leggere di più su altre soluzioni e provare a implementarle; con un linguaggio di basso livello come Rust, tutte queste opzioni sono possibili.

Prima di iniziare a implementare un thread pool, parliamo di come dovrebbe apparire l'uso del pool. Quando stai cercando di progettare il codice, scrivere prima l'interfaccia client può aiutarti a guidare il tuo design. Scrivi l'API del codice in modo che sia strutturata nel modo in cui vuoi chiamarla; poi, implementa la funzionalità all'interno di quella struttura invece di implementare la funzionalità e poi progettare l'API pubblica.

Simile a come abbiamo usato lo sviluppo guidato dai test nel progetto nel Capitolo 12, useremo qui lo sviluppo guidato dal compilatore. Scriveremo il codice che chiama le funzioni che vogliamo, e poi guarderemo gli errori del compilatore per determinare cosa dovremmo cambiare dopo per far funzionare il codice. Prima di farlo, però, esploreremo la tecnica che non useremo come punto di partenza.

<!-- Old headings. Do not remove or links may break. -->

<a id="code-structure-if-we-could-spawn-a-thread-for-each-request"></a>

#### Generare un thread per ogni richiesta {#spawning-a-thread-for-each-request}

Prima, esploriamo come potrebbe apparire il nostro codice se creasse un nuovo thread per ogni connessione. Come menzionato in precedenza, questo non è il nostro piano finale a causa dei problemi con il potenziale generare un numero illimitato di thread, ma è un punto di partenza per ottenere prima un server multithread funzionante. Poi, aggiungeremo il thread pool come miglioramento, e il confronto tra le due soluzioni sarà più facile.

La Listing 21-11 mostra le modifiche da apportare a `main` per generare un nuovo thread per gestire ogni stream all'interno del ciclo `for`.

<Listing number="21-11" file-name="src/main.rs" caption="Generare un nuovo thread per ogni stream">

```rust,no_run
{{#rustdoc_include ../listings/ch21-web-server/listing-21-11/src/main.rs:here}}
```

</Listing>

Come hai imparato nel Capitolo 16, `thread::spawn` creerà un nuovo thread e poi eseguirà il codice nella closure nel nuovo thread. Se esegui questo codice e carichi _/sleep_ nel tuo browser, poi _/_ in altre due schede del browser, vedrai effettivamente che le richieste a _/_ non devono aspettare che _/sleep_ finisca. Tuttavia, come abbiamo menzionato, questo alla fine sovraccaricherà il sistema perché staresti creando nuovi thread senza alcun limite.

Potresti anche ricordare dal Capitolo 17 che questa è esattamente la situazione in cui async e await brillano davvero! Tienilo a mente mentre costruiamo il thread pool e pensa a come le cose apparirebbero diverse o le stesse con async.

<!-- Old headings. Do not remove or links may break. -->

<a id="creating-a-similar-interface-for-a-finite-number-of-threads"></a>

#### Creare un numero finito di thread {#creating-a-finite-number-of-threads}

Vogliamo che il nostro thread pool funzioni in modo simile e familiare, così che passare dai thread a un thread pool non richieda grandi modifiche al codice che usa la nostra API. La Listing 21-12 mostra l'interfaccia ipotetica per una struct `ThreadPool` che vogliamo usare invece di `thread::spawn`.

<Listing number="21-12" file-name="src/main.rs" caption="La nostra interfaccia ideale per `ThreadPool`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch21-web-server/listing-21-12/src/main.rs:here}}
```

</Listing>

Usiamo `ThreadPool::new` per creare un nuovo thread pool con un numero configurabile di thread, in questo caso quattro. Poi, nel ciclo `for`, `pool.execute` ha un'interfaccia simile a `thread::spawn` in quanto accetta una closure che il pool dovrebbe eseguire per ogni stream. Dobbiamo implementare `pool.execute` in modo che accetti la closure e la dia a un thread nel pool da eseguire. Questo codice non compilerà ancora, ma proveremo così che il compilatore possa guidarci su come correggerlo.

<!-- Old headings. Do not remove or links may break. -->

<a id="building-the-threadpool-struct-using-compiler-driven-development"></a>

#### Costruire la struct `ThreadPool` usando lo sviluppo guidato dal compilatore {#building-threadpool-using-compiler-driven-development}

Apporta le modifiche nella Listing 21-12 a _src/main.rs_, e poi usiamo gli errori del compilatore da `cargo check` per guidare il nostro sviluppo. Ecco il primo errore che otteniamo:

```console
{{#include ../listings/ch21-web-server/listing-21-12/output.txt}}
```

Fantastico! Questo errore ci dice che abbiamo bisogno di un tipo o modulo `ThreadPool`, quindi ne costruiremo uno ora. La nostra implementazione di `ThreadPool` sarà indipendente dal tipo di lavoro che il nostro web server sta facendo. Quindi, cambiamo la crate `hello` da una crate binaria a una crate libreria per contenere la nostra implementazione di `ThreadPool`. Dopo aver cambiato in una crate libreria, potremmo anche usare la libreria del thread pool separata per qualsiasi lavoro che vogliamo fare usando un thread pool, non solo per servire richieste web.

Crea un file _src/lib.rs_ che contiene il seguente, che è la definizione più semplice di una struct `ThreadPool` che possiamo avere per ora:

<Listing file-name="src/lib.rs">

```rust,noplayground
{{#rustdoc_include ../listings/ch21-web-server/no-listing-01-define-threadpool-struct/src/lib.rs}}
```

</Listing>


Poi, modifica il file _main.rs_ per portare `ThreadPool` nell'ambito (scope) dalla crate libreria aggiungendo il seguente codice all'inizio di _src/main.rs_:

<Listing file-name="src/main.rs">

```rust,ignore
{{#rustdoc_include ../listings/ch21-web-server/no-listing-01-define-threadpool-struct/src/main.rs:here}}
```

</Listing>

Questo codice ancora non funzionerà, ma controlliamolo di nuovo per ottenere il prossimo errore che dobbiamo affrontare:

```console
{{#include ../listings/ch21-web-server/no-listing-01-define-threadpool-struct/output.txt}}
```

Questo errore indica che il prossimo passo è creare una funzione associata chiamata `new` per `ThreadPool`. Sappiamo anche che `new` deve avere un parametro che può accettare `4` come argomento e dovrebbe restituire un'istanza di `ThreadPool`. Implementiamo la funzione `new` più semplice che avrà quelle caratteristiche:

<Listing file-name="src/lib.rs">

```rust,noplayground
{{#rustdoc_include ../listings/ch21-web-server/no-listing-02-impl-threadpool-new/src/lib.rs}}
```

</Listing>

Abbiamo scelto `usize` come tipo del parametro `size` perché sappiamo che un numero negativo di thread non ha senso. Sappiamo anche che useremo questo `4` come numero di elementi in una collezione di thread, che è ciò per cui è pensato il tipo `usize`, come discusso nella sezione ["Tipi Integeri"][integer-types]<!-- ignore --> nel Capitolo 3.

Controlliamo di nuovo il codice:

```console
{{#include ../listings/ch21-web-server/no-listing-02-impl-threadpool-new/output.txt}}
```

Ora l'errore si verifica perché non abbiamo un metodo `execute` su `ThreadPool`. Ricorda dalla sezione ["Creare un numero finito di thread"](#creating-a-finite-number-of-threads)<!-- ignore --> che abbiamo deciso che il nostro thread pool dovrebbe avere un'interfaccia simile a `thread::spawn`. Inoltre, implementeremo la funzione `execute` in modo che accetti la closure che le viene data e la dia a un thread inattivo nel pool da eseguire.

Definiremo il metodo `execute` su `ThreadPool` per accettare una closure come parametro. Ricorda dalla sezione ["Spostare i valori catturati fuori dalle closure"][moving-out-of-closures]<!-- ignore --> nel Capitolo 13 che possiamo accettare closure come parametri con tre diversi trait: `Fn`, `FnMut` e `FnOnce`. Dobbiamo decidere quale tipo di closure usare qui. Sappiamo che alla fine faremo qualcosa di simile all'implementazione di `thread::spawn` della libreria standard, quindi possiamo guardare quali vincoli ha la firma di `thread::spawn` sul suo parametro. La documentazione ci mostra il seguente:

```rust,ignore
pub fn spawn<F, T>(f: F) -> JoinHandle<T>
    where
        F: FnOnce() -> T,
        F: Send + 'static,
        T: Send + 'static,
```

Il parametro di tipo `F` è quello che ci interessa qui; il parametro di tipo `T` è correlato al valore di ritorno, e non ci interessa. Possiamo vedere che `spawn` usa `FnOnce` come vincolo di trait su `F`. Questo è probabilmente ciò che vogliamo anche noi, perché alla fine passeremo l'argomento che otteniamo in `execute` a `spawn`. Possiamo essere ulteriormente sicuri che `FnOnce` è il trait che vogliamo usare perché il thread per eseguire una richiesta eseguirà solo la closure di quella richiesta una volta, il che corrisponde a `Once` in `FnOnce`.

Il parametro di tipo `F` ha anche il vincolo di trait `Send` e il vincolo di lifetime `'static`, che sono utili nella nostra situazione: abbiamo bisogno di `Send` per trasferire la closure da un thread a un altro e di `'static` perché non sappiamo quanto tempo impiegherà il thread per eseguire. Creiamo un metodo `execute` su `ThreadPool` che accetterà un parametro generico di tipo `F` con questi vincoli:

<Listing file-name="src/lib.rs">

```rust,noplayground
{{#rustdoc_include ../listings/ch21-web-server/no-listing-03-define-execute/src/lib.rs:here}}
```

</Listing>

Usiamo ancora `()` dopo `FnOnce` perché questo `FnOnce` rappresenta una closure che non accetta parametri e restituisce il tipo unit `()`. Proprio come le definizioni di funzione, il tipo di ritorno può essere omesso dalla firma, ma anche se non abbiamo parametri, abbiamo ancora bisogno delle parentesi.

Ancora una volta, questa è l'implementazione più semplice del metodo `execute`: non fa nulla, ma stiamo solo cercando di far compilare il nostro codice. Controlliamolo di nuovo:

```console
{{#include ../listings/ch21-web-server/no-listing-03-define-execute/output.txt}}
```

Compila! Ma nota che se provi `cargo run` e fai una richiesta nel browser, vedrai gli errori nel browser che abbiamo visto all'inizio del capitolo. La nostra libreria non sta effettivamente chiamando la closure passata a `execute`!

> Nota: Un detto che potresti sentire sui linguaggi con compilatori rigorosi, come Haskell e Rust, è "Se il codice compila, funziona". Ma questo detto non è universalmente vero. Il nostro progetto compila, ma non fa assolutamente nulla! Se stessimo costruendo un progetto reale e completo, questo sarebbe un buon momento per iniziare a scrivere test unitari per verificare che il codice compili _e_ abbia il comportamento che vogliamo.

Considera: cosa sarebbe diverso qui se dovessimo eseguire un future invece di una closure?

#### Validare il numero di thread in `new` {#validating-the-number-of-threads-in-new}

Non stiamo facendo nulla con i parametri di `new` e `execute`. Implementiamo i corpi di queste funzioni con il comportamento che vogliamo. Per iniziare, pensiamo a `new`. Prima abbiamo scelto un tipo unsigned per il parametro `size` perché un pool con un numero negativo di thread non ha senso. Tuttavia, un pool con zero thread non ha senso, eppure zero è un `usize` perfettamente valido. Aggiungeremo codice per verificare che `size` sia maggiore di zero prima di restituire un'istanza di `ThreadPool`, e faremo andare in panic il programma se riceve uno zero usando la macro `assert!`, come mostrato nella Listing 21-13.

<Listing number="21-13" file-name="src/lib.rs" caption="Implementare `ThreadPool::new` per andare in panic se `size` è zero">

```rust,noplayground
{{#rustdoc_include ../listings/ch21-web-server/listing-21-13/src/lib.rs:here}}
```

</Listing>

Abbiamo anche aggiunto una documentazione per la nostra `ThreadPool` con commenti doc. Nota che abbiamo seguito buone pratiche di documentazione aggiungendo una sezione che evidenzia le situazioni in cui la nostra funzione può andare in panic, come discusso nel Capitolo 14. Prova a eseguire `cargo doc --open` e clicca sulla struct `ThreadPool` per vedere come appare la documentazione generata per `new`!

Invece di aggiungere la macro `assert!` come abbiamo fatto qui, potremmo cambiare `new` in `build` e restituire un `Result` come abbiamo fatto con `Config::build` nel progetto I/O nella Listing 12-9. Ma abbiamo deciso in questo caso che provare a creare un thread pool senza thread dovrebbe essere un errore irrecuperabile. Se ti senti ambizioso, prova a scrivere una funzione chiamata `build` con la seguente firma per confrontarla con la funzione `new`:

```rust,ignore
pub fn build(size: usize) -> Result<ThreadPool, PoolCreationError> {
```

#### Creare spazio per memorizzare i thread {#creating-space-to-store-the-threads}

Ora che abbiamo un modo per sapere che abbiamo un numero valido di thread da memorizzare nel pool, possiamo creare quei thread e memorizzarli nella struct `ThreadPool` prima di restituire la struct. Ma come "memorizziamo" un thread? Diamo un'altra occhiata alla firma di `thread::spawn`:

```rust,ignore
pub fn spawn<F, T>(f: F) -> JoinHandle<T>
    where
        F: FnOnce() -> T,
        F: Send + 'static,
        T: Send + 'static,
```

La funzione `spawn` restituisce un `JoinHandle<T>`, dove `T` è il tipo che la closure restituisce. Proviamo a usare `JoinHandle` anche noi e vediamo cosa succede. Nel nostro caso, le closure che passiamo al thread pool gestiranno la connessione e non restituiranno nulla, quindi `T` sarà il tipo unit `()`.

Il codice nella Listing 21-14 compilerà, ma non crea ancora alcun thread. Abbiamo cambiato la definizione di `ThreadPool` per contenere un vettore di istanze `thread::JoinHandle<()>`, inizializzato il vettore con una capacità di `size`, impostato un ciclo `for` che eseguirà del codice per creare i thread, e restituito un'istanza di `ThreadPool` contenente questi.

<Listing number="21-14" file-name="src/lib.rs" caption="Creare un vettore per `ThreadPool` per contenere i thread">

```rust,ignore,not_desired_behavior
{{#rustdoc_include ../listings/ch21-web-server/listing-21-14/src/lib.rs:here}}
```

</Listing>

Abbiamo portato `std::thread` nell'ambito (scope) nella crate libreria perché stiamo usando `thread::JoinHandle` come tipo degli elementi nel vettore in `ThreadPool`.

Una volta ricevuto un size valido, il nostro `ThreadPool` crea un nuovo vettore che può contenere `size` elementi. La funzione `with_capacity` esegue lo stesso compito di `Vec::new` ma con una differenza importante: pre-alloca spazio nel vettore. Perché sappiamo di dover memorizzare `size` elementi nel vettore, fare questa allocazione in anticipo è leggermente più efficiente che usare `Vec::new`, che si ridimensiona man mano che gli elementi vengono inseriti.

Quando esegui di nuovo `cargo check`, dovrebbe avere successo.

<!-- Old headings. Do not remove or links may break. -->
<a id ="a-worker-struct-responsible-for-sending-code-from-the-threadpool-to-a-thread"></a>

#### Inviare codice dal `ThreadPool` a un thread {#sending-code-from-the-threadpool-to-a-thread}

Abbiamo lasciato un commento nel ciclo `for` nella Listing 21-14 riguardo alla creazione dei thread. Qui, esamineremo come creiamo effettivamente i thread. La libreria standard fornisce `thread::spawn` come modo per creare thread, e `thread::spawn` si aspetta di ottenere del codice che il thread dovrebbe eseguire non appena il thread è creato. Tuttavia, nel nostro caso, vogliamo creare i thread e farli _aspettare_ per il codice che invieremo in seguito. L'implementazione dei thread della libreria standard non include alcun modo per farlo; dobbiamo implementarlo manualmente.

Implementeremo questo comportamento introducendo una nuova struttura dati tra il `ThreadPool` e i thread che gestirà questo nuovo comportamento. Chiameremo questa struttura dati _Worker_, che è un termine comune nelle implementazioni di pooling. Il `Worker` preleva il codice che deve essere eseguito e lo esegue nel suo thread.

Pensa alle persone che lavorano in cucina in un ristorante: i lavoratori aspettano finché gli ordini non arrivano dai clienti, e poi sono responsabili di prendere quegli ordini e di evaderli.

Invece di memorizzare un vettore di istanze `JoinHandle<()>` nel thread pool, memorizzeremo istanze della struct `Worker`. Ogni `Worker` memorizzerà una singola istanza `JoinHandle<()>`. Poi, implementeremo un metodo su `Worker` che accetterà una closure di codice da eseguire e la invierà al thread già in esecuzione per l'esecuzione. Daremo anche a ogni `Worker` un `id` così che possiamo distinguere tra le diverse istanze di `Worker` nel pool quando facciamo logging o debugging.

Ecco il nuovo processo che avverrà quando creeremo un `ThreadPool`. Implementeremo il codice che invia la closure al thread dopo aver configurato `Worker` in questo modo:

1. Definire una struct `Worker` che contiene un `id` e un `JoinHandle<()>`.
2. Cambiare `ThreadPool` per contenere un vettore di istanze `Worker`.
3. Definire una funzione `Worker::new` che accetta un numero `id` e restituisce un'istanza `Worker` che contiene l'`id` e un thread generato con una closure vuota.
4. In `ThreadPool::new`, usare il contatore del ciclo `for` per generare un `id`, creare un nuovo `Worker` con quell'`id`, e memorizzare il `Worker` nel vettore.

Se ti senti all'altezza della sfida, prova a implementare queste modifiche da solo prima di guardare il codice nella Listing 21-15.

Pronto? Ecco la Listing 21-15 con un modo per apportare le modifiche precedenti.

<Listing number="21-15" file-name="src/lib.rs" caption="Modificare `ThreadPool` per contenere istanze `Worker` invece di contenere direttamente i thread">

```rust,noplayground
{{#rustdoc_include ../listings/ch21-web-server/listing-21-15/src/lib.rs:here}}
```

</Listing>

Abbiamo cambiato il nome del campo su `ThreadPool` da `threads` a `workers` perché ora contiene istanze `Worker` invece di istanze `JoinHandle<()>`. Usiamo il contatore nel ciclo `for` come argomento per `Worker::new`, e memorizziamo ogni nuovo `Worker` nel vettore chiamato `workers`.

Il codice esterno (come il nostro server in _src/main.rs_) non ha bisogno di conoscere i dettagli dell'implementazione riguardo all'uso di una struct `Worker` all'interno di `ThreadPool`, quindi rendiamo la struct `Worker` e la sua funzione `new` private. La funzione `Worker::new` usa l'`id` che le diamo e memorizza un'istanza `JoinHandle<()>` creata generando un nuovo thread usando una closure vuota.

> Nota: Se il sistema operativo non può creare un thread perché non ci sono abbastanza risorse di sistema, `thread::spawn` andrà in panic. Questo causerà il panic dell'intero server, anche se la creazione di alcuni thread potrebbe avere successo. Per semplicità, questo comportamento va bene, ma in un'implementazione di thread pool di produzione, probabilmente vorresti usare [`std::thread::Builder`][builder]<!-- ignore --> e il suo metodo [`spawn`][builder-spawn]<!-- ignore --> che restituisce un `Result` invece.

Questo codice compilerà e memorizzerà il numero di istanze `Worker` che abbiamo specificato come argomento per `ThreadPool::new`. Ma _ancora_ non stiamo elaborando la closure che otteniamo in `execute`. Vediamo come farlo dopo.

#### Inviare richieste ai thread tramite canali {#sending-requests-to-threads-via-channels}

Il prossimo problema che affronteremo è che le closure date a `thread::spawn` non fanno assolutamente nulla. Attualmente, otteniamo la closure che vogliamo eseguire nel metodo `execute`. Ma dobbiamo dare a `thread::spawn` una closure da eseguire quando creiamo ogni `Worker` durante la creazione del `ThreadPool`.

Vogliamo che le struct `Worker` che abbiamo appena creato prelevino il codice da eseguire da una coda mantenuta nel `ThreadPool` e invino quel codice al suo thread da eseguire.

I canali di cui abbiamo parlato nel Capitolo 16—un modo semplice per comunicare tra due thread—sarebbero perfetti per questo caso d'uso. Useremo un canale per funzionare come la coda di lavori, e `execute` invierà un lavoro dal `ThreadPool` alle istanze `Worker`, che invieranno il lavoro al loro thread. Ecco il piano:

1. Il `ThreadPool` creerà un canale e manterrà il mittente.
2. Ogni `Worker` manterrà il ricevitore.
3. Creeremo una nuova struct `Job` che conterrà le closure che vogliamo inviare giù per il canale.
4. Il metodo `execute` invierà il lavoro che vuole eseguire attraverso il mittente.
5. Nel suo thread, il `Worker` farà un loop sul suo ricevitore ed eseguirà le closure di qualsiasi lavoro che riceve.

Iniziamo creando un canale in `ThreadPool::new` e mantenendo il mittente nell'istanza `ThreadPool`, come mostrato nella Listing 21-16. La struct `Job` non contiene nulla per ora ma sarà il tipo di elemento che inviamo giù per il canale.

<Listing number="21-16" file-name="src/lib.rs" caption="Modificare `ThreadPool` per memorizzare il mittente di un canale che trasmette istanze `Job`">

```rust,noplayground
{{#rustdoc_include ../listings/ch21-web-server/listing-21-16/src/lib.rs:here}}
```

</Listing>

In `ThreadPool::new`, creiamo il nostro nuovo canale e facciamo sì che il pool mantenga il mittente. Questo compilerà con successo.

Proviamo a passare un ricevitore del canale a ogni `Worker` mentre il thread pool crea il canale. Sappiamo che vogliamo usare il ricevitore nel thread che le istanze `Worker` generano, quindi faremo riferimento al parametro `receiver` nella closure. Il codice nella Listing 21-17 non compilerà ancora del tutto.

<Listing number="21-17" file-name="src/lib.rs" caption="Passare il ricevitore a ogni `Worker`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch21-web-server/listing-21-17/src/lib.rs:here}}
```

</Listing>

Abbiamo apportato alcune piccole e semplici modifiche: passiamo il ricevitore a `Worker::new`, e poi lo usiamo all'interno della closure.

Quando proviamo a controllare questo codice, otteniamo questo errore:

```console
{{#include ../listings/ch21-web-server/listing-21-17/output.txt}}
```

Il codice sta cercando di passare `receiver` a più istanze `Worker`. Questo non funzionerà, come ricorderai dal Capitolo 16: l'implementazione del canale fornita da Rust è multi _produttore_, singolo _consumatore_. Questo significa che non possiamo semplicemente clonare l'estremità consumatrice del canale per correggere questo codice. Non vogliamo nemmeno inviare un messaggio più volte a più consumatori; vogliamo una lista di messaggi con più istanze `Worker` in modo che ogni messaggio venga elaborato una sola volta.

Inoltre, prelevare un lavoro dalla coda del canale implica mutare il `receiver`, quindi i thread hanno bisogno di un modo sicuro per condividere e modificare `receiver`; altrimenti, potremmo ottenere condizioni di race (come trattato nel Capitolo 16).

Ricorda i puntatori intelligenti thread-safe discussi nel Capitolo 16: per condividere l'ownership tra più thread e permettere ai thread di mutare il valore, dobbiamo usare `Arc<Mutex<T>>`. Il tipo `Arc` permetterà a più istanze `Worker` di possedere il ricevitore, e `Mutex` assicurerà che solo un `Worker` ottenga un lavoro dal ricevitore alla volta. La Listing 21-18 mostra le modifiche che dobbiamo apportare.

<Listing number="21-18" file-name="src/lib.rs" caption="Condividere il ricevitore tra le istanze `Worker` usando `Arc` e `Mutex`">

```rust,noplayground
{{#rustdoc_include ../listings/ch21-web-server/listing-21-18/src/lib.rs:here}}
```

</Listing>

In `ThreadPool::new`, mettiamo il ricevitore in un `Arc` e un `Mutex`. Per ogni nuovo `Worker`, cloniamo l'`Arc` per incrementare il conteggio dei riferimenti così che le istanze `Worker` possano condividere l'ownership del ricevitore.

Con queste modifiche, il codice compila! Ci stiamo arrivando!

#### Implementare il metodo `execute` {#implementing-the-execute-method}

Implementiamo finalmente il metodo `execute` su `ThreadPool`. Cambieremo anche `Job` da una struct a un alias di tipo per un trait object che contiene il tipo di closure che `execute` riceve. Come discusso nella sezione ["Sinonimi di tipo e alias di tipo"][type-aliases]<!-- ignore --> nel Capitolo 20, gli alias di tipo ci permettono di rendere i tipi lunghi più corti per facilità d'uso. Guarda la Listing 21-19.

<Listing number="21-19" file-name="src/lib.rs" caption="Creare un alias di tipo `Job` per un `Box` che contiene ogni closure e poi inviare il lavoro giù per il canale">

```rust,noplayground
{{#rustdoc_include ../listings/ch21-web-server/listing-21-19/src/lib.rs:here}}
```

</Listing>

Dopo aver creato una nuova istanza `Job` usando la closure che otteniamo in `execute`, inviamo quel lavoro giù per l'estremità di invio del canale. Chiamiamo `unwrap` su `send` per il caso in cui l'invio fallisca. Questo potrebbe accadere se, ad esempio, fermiamo tutti i nostri thread dall'eseguire, il che significa che l'estremità ricevente ha smesso di ricevere nuovi messaggi. Al momento, non possiamo fermare i nostri thread dall'eseguire: i nostri thread continuano a eseguire finché il pool esiste. La ragione per cui usiamo `unwrap` è che sappiamo che il caso di fallimento non accadrà, ma il compilatore non lo sa.

Ma non abbiamo ancora finito! Nel `Worker`, la nostra closure passata a `thread::spawn` ancora solo _fa riferimento_ all'estremità ricevente del canale. Invece, abbiamo bisogno che la closure faccia un loop per sempre, chiedendo all'estremità ricevente del canale un lavoro ed eseguendo il lavoro quando ne ottiene uno. Facciamo la modifica mostrata nella Listing 21-20 a `Worker::new`.

<Listing number="21-20" file-name="src/lib.rs" caption="Ricevere ed eseguire i lavori nel thread dell'istanza `Worker`">

```rust,noplayground
{{#rustdoc_include ../listings/ch21-web-server/listing-21-20/src/lib.rs:here}}
```

</Listing>

Qui, chiamiamo prima `lock` sul `receiver` per acquisire il mutex, e poi chiamiamo `unwrap` per andare in panic su eventuali errori. L'acquisizione di un lock potrebbe fallire se il mutex è in uno stato _poisoned_, il che può accadere se un altro thread è andato in panic mentre teneva il lock invece di rilasciarlo. In questa situazione, chiamare `unwrap` per far andare in panic questo thread è l'azione corretta da intraprendere. Sentiti libero di cambiare questo `unwrap` in un `expect` con un messaggio di errore che sia significativo per te.

Se otteniamo il lock sul mutex, chiamiamo `recv` per ricevere un `Job` dal canale. Un ultimo `unwrap` supera anche eventuali errori qui, che potrebbero verificarsi se il thread che tiene il mittente si è spento, simile a come il metodo `send` restituisce `Err` se il ricevitore si spegne.

La chiamata a `recv` blocca, quindi se non c'è ancora un lavoro, il thread corrente aspetterà finché un lavoro non diventa disponibile. Il `Mutex<T>` assicura che solo un thread `Worker` alla volta stia cercando di richiedere un lavoro.

Il nostro thread pool è ora in uno stato funzionante! Dagli un `cargo run` e fai alcune richieste:

<!-- manual-regeneration
cd listings/ch21-web-server/listing-21-20
cargo run
make some requests to 127.0.0.1:7878
Can't automate because the output depends on making requests
-->

```console
$ cargo run
   Compiling hello v0.1.0 (file:///projects/hello)
warning: field `workers` is never read
 --> src/lib.rs:7:5
  |
6 | pub struct ThreadPool {
  |            ---------- field in this struct
7 |     workers: Vec<Worker>,
  |     ^^^^^^^
  |
  = note: `#[warn(dead_code)]` on by default

warning: fields `id` and `thread` are never read
  --> src/lib.rs:48:5
   |
47 | struct Worker {
   |        ------ fields in this struct
48 |     id: usize,
   |     ^^
49 |     thread: thread::JoinHandle<()>,
   |     ^^^^^^

warning: `hello` (lib) generated 2 warnings
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 4.91s
     Running `target/debug/hello`
Worker 0 got a job; executing.
Worker 2 got a job; executing.
Worker 1 got a job; executing.
Worker 3 got a job; executing.
Worker 0 got a job; executing.
Worker 2 got a job; executing.
Worker 1 got a job; executing.
Worker 3 got a job; executing.
Worker 0 got a job; executing.
Worker 2 got a job; executing.
```

Successo! Ora abbiamo un thread pool che esegue le connessioni in modo asincrono. Non vengono mai creati più di quattro thread, quindi il nostro sistema non verrà sovraccaricato se il server riceve molte richieste. Se facciamo una richiesta a _/sleep_, il server sarà in grado di servire altre richieste avendo un altro thread che le esegue.

> Nota: Se apri _/sleep_ in più finestre del browser contemporaneamente, potrebbero caricarsi una alla volta a intervalli di cinque secondi. Alcuni browser web eseguono più istanze della stessa richiesta in sequenza per motivi di caching. Questa limitazione non è causata dal nostro web server.

Questo è un buon momento per fare una pausa e considerare come il codice nelle Listing 21-18, 21-19 e 21-20 sarebbe diverso se stessimo usando futures invece di una closure per il lavoro da fare. Quali tipi cambierebbero? Come sarebbero diverse le firme dei metodi, se lo fossero? Quali parti del codice rimarrebbero le stesse?

Dopo aver imparato il ciclo `while let` nel Capitolo 17 e nel Capitolo 19, potresti chiederti perché non abbiamo scritto il codice del thread `Worker` come mostrato nella Listing 21-21.

<Listing number="21-21" file-name="src/lib.rs" caption="Un'implementazione alternativa di `Worker::new` usando `while let`">

```rust,ignore,not_desired_behavior
{{#rustdoc_include ../listings/ch21-web-server/listing-21-21/src/lib.rs:here}}
```

</Listing>

Questo codice compila ed esegue ma non risulta nel comportamento di threading desiderato: una richiesta lenta causerà ancora alle altre richieste di aspettare per essere elaborate. La ragione è alquanto sottile: la struct `Mutex` non ha un metodo pubblico `unlock` perché l'ownership del lock è basata sul lifetime del `MutexGuard<T>` all'interno del `LockResult<MutexGuard<T>>` che il metodo `lock` restituisce. Al momento della compilazione, il borrow checker può quindi imporre la regola che una risorsa protetta da un `Mutex` non può essere acceduta a meno che non teniamo il lock. Tuttavia, questa implementazione può anche risultare nel lock tenuto più a lungo del previsto se non siamo attenti al lifetime del `MutexGuard<T>`.

Il codice nella Listing 21-20 che usa `let job = receiver.lock().unwrap().recv().unwrap();` funziona perché con `let`, qualsiasi valore temporaneo usato nell'espressione a destra del segno di uguale viene immediatamente scartato quando l'istruzione `let` finisce. Tuttavia, `while let` (e `if let` e `match`) non scarta i valori temporanei fino alla fine del blocco associato. Nella Listing 21-21, il lock rimane tenuto per la durata della chiamata a `job()`, il che significa che altre istanze `Worker` non possono ricevere lavori.

[type-aliases]: ch20-03-advanced-types.html#type-synonyms-and-type-aliases
[integer-types]: ch03-02-data-types.html#integer-types
[moving-out-of-closures]: ch13-01-closures.html#moving-captured-values-out-of-closures
[builder]: https://doc.rust-lang.org/std/thread/struct.Builder.html
[builder-spawn]: https://doc.rust-lang.org/std/thread/struct.Builder.html#method.spawn
