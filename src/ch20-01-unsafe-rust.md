## Unsafe Rust {#unsafe-rust}

Tutto il codice che abbiamo discusso finora ha fatto rispettare le garanzie di sicurezza della memoria di Rust in fase di compilazione. Tuttavia, Rust contiene un secondo linguaggio nascosto al suo interno che non impone queste garanzie di sicurezza della memoria: si chiama _unsafe Rust_ e funziona proprio come il Rust regolare, ma ci conferisce superpoteri aggiuntivi.

L'unsafe Rust esiste perché, per sua natura, l'analisi statica è conservativa. Quando il compilatore cerca di determinare se il codice rispetta le garanzie, è meglio che rifiuti alcuni programmi validi piuttosto che accettarne alcuni non validi. Sebbene il codice _potrebbe_ essere corretto, se il compilatore Rust non ha informazioni sufficienti per esserne sicuro, rifiuterà il codice. In questi casi, puoi usare il codice unsafe per dire al compilatore: "Fidati, so cosa sto facendo". Tuttavia, fai attenzione: usi l'unsafe Rust a tuo rischio e pericolo. Se usi il codice unsafe in modo errato, possono verificarsi problemi dovuti all'insicurezza della memoria, come la dereferenziazione di un puntatore nullo.

Un altro motivo per cui Rust ha un alter ego unsafe è che l'hardware informatico sottostante è intrinsecamente unsafe. Se Rust non ti permettesse di eseguire operazioni unsafe, non potresti svolgere determinati compiti. Rust deve consentirti di fare programmazione di sistema a basso livello, come interagire direttamente con il sistema operativo o persino scrivere il tuo sistema operativo. Lavorare con la programmazione di sistema a basso livello è uno degli obiettivi del linguaggio. Esploriamo cosa possiamo fare con l'unsafe Rust e come farlo.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="unsafe-superpowers"></a>

### Esercitare i Superpoteri Unsafe {#performing-unsafe-superpowers}

Per passare all'unsafe Rust, usa la parola chiave `unsafe` e poi inizia un nuovo blocco che contiene il codice unsafe. Puoi compiere cinque azioni nell'unsafe Rust che non puoi fare nel Rust sicuro, che chiamiamo _superpoteri unsafe_. Questi superpoteri includono la capacità di:

1. Dereferenziare un puntatore raw.
1. Chiamare una funzione o un metodo unsafe.
1. Accedere o modificare una variabile statica mutabile.
1. Implementare un trait unsafe.
1. Accedere ai campi di `union`.

È importante capire che `unsafe` non disattiva il borrow checker né disabilita alcun altro controllo di sicurezza di Rust: se usi un riferimento nel codice unsafe, verrà comunque controllato. La parola chiave `unsafe` ti dà accesso solo a queste cinque funzionalità che non vengono poi controllate dal compilatore per la sicurezza della memoria. Otterrai comunque un certo grado di sicurezza all'interno di un blocco unsafe.

Inoltre, `unsafe` non significa che il codice all'interno del blocco sia necessariamente pericoloso o che avrà sicuramente problemi di sicurezza della memoria: l'intento è che, in qualità di programmatore, ti assicurerai che il codice all'interno di un blocco `unsafe` acceda alla memoria in modo valido.

Le persone sono fallibili e gli errori accadranno, ma richiedendo che queste cinque operazioni unsafe siano all'interno di blocchi annotati con `unsafe`, saprai che eventuali errori relativi alla sicurezza della memoria devono trovarsi all'interno di un blocco `unsafe`. Mantieni i blocchi `unsafe` piccoli; ti ringrazierai in seguito quando indagherai sui bug di memoria.

Per isolare il codice unsafe il più possibile, è meglio racchiudere tale codice all'interno di un'astrazione sicura e fornire un'API sicura, di cui parleremo più avanti nel capitolo quando esamineremo le funzioni e i metodi unsafe. Parti della libreria standard sono implementate come astrazioni sicure sopra codice unsafe che è stato sottoposto ad audit. Avvolgere il codice unsafe in un'astrazione sicura impedisce che gli usi di `unsafe` trapelino in tutti i posti in cui tu o i tuoi utenti potreste voler usare la funzionalità implementata con codice `unsafe`, perché usare un'astrazione sicura è sicuro.

Diamo un'occhiata a ciascuno dei cinque superpoteri unsafe uno per uno. Esamineremo anche alcune astrazioni che forniscono un'interfaccia sicura al codice unsafe.

### Dereferenziare un Puntatore Raw {#dereferencing-a-raw-pointer}

In ["Il Borrow Checker Trova Violazioni di Permesso"][permission-violations]<!-- ignore --> nel Capitolo 4, abbiamo descritto come il compilatore assicura che i riferimenti siano sempre validi. L'unsafe Rust ha due nuovi tipi chiamati _puntatori raw_ che sono simili ai riferimenti. Come per i riferimenti, i puntatori raw possono essere immutabili o mutabili e sono scritti rispettivamente come `*const T` e `*mut T`. L'asterisco non è l'operatore di dereferenziazione; è parte del nome del tipo. Nel contesto dei puntatori raw, _immutabile_ significa che il puntatore non può essere assegnato direttamente dopo essere stato dereferenziato.

A differenza dei riferimenti e dei puntatori smart, i puntatori raw:

- Possono ignorare le regole del borrowing avendo sia puntatori immutabili che mutabili o più puntatori mutabili alla stessa posizione
- Non sono garantiti per puntare a memoria valida
- Possono essere nulli
- Non implementano alcuna pulizia automatica

Optando per non far rispettare a Rust queste garanzie, puoi rinunciare alla sicurezza garantita in cambio di prestazioni migliori o della capacità di interfacciarti con un altro linguaggio o hardware dove le garanzie di Rust non si applicano.

La Lista 20-1 mostra come creare un puntatore raw immutabile e uno mutabile.

<Listing number="20-1" caption="Creare puntatori raw con gli operatori di borrow raw">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-01/src/main.rs:here}}
```

</Listing>

Nota che non includiamo la parola chiave `unsafe` in questo codice. Possiamo creare puntatori raw nel codice sicuro; semplicemente non possiamo dereferenziare i puntatori raw al di fuori di un blocco unsafe, come vedrai tra poco.

Abbiamo creato i puntatori raw usando gli operatori di borrow raw: `&raw const num` crea un puntatore raw immutabile `*const i32`, e `&raw mut num` crea un puntatore raw mutabile `*mut i32`. Poiché li abbiamo creati direttamente da una variabile locale, sappiamo che questi particolari puntatori raw sono validi, ma non possiamo fare questa assunzione su qualsiasi puntatore raw.

Per dimostrarlo, successivamente creeremo un puntatore raw la cui validità non possiamo essere così certi, usando la parola chiave `as` per eseguire un cast di un valore invece di usare l'operatore di borrow raw. La Lista 20-2 mostra come creare un puntatore raw a una posizione arbitraria nella memoria. Tentare di usare memoria arbitraria è un comportamento indefinito: potrebbe esserci dati a quell'indirizzo o potrebbe non esserci, il compilatore potrebbe ottimizzare il codice in modo che non ci sia accesso alla memoria, o il programma potrebbe terminare con un errore di segmentazione. Di solito, non c'è una buona ragione per scrivere codice come questo, specialmente nei casi in cui puoi usare un operatore di borrow raw, ma è possibile.

<Listing number="20-2" caption="Creare un puntatore raw a un indirizzo di memoria arbitrario">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-02/src/main.rs:here}}
```

</Listing>

Ricorda che possiamo creare puntatori raw nel codice sicuro, ma non possiamo dereferenziare i puntatori raw e leggere i dati a cui puntano. Nella Lista 20-3, usiamo l'operatore di dereferenziazione `*` su un puntatore raw che richiede un blocco `unsafe`.

<Listing number="20-3" caption="Dereferenziare puntatori raw all'interno di un blocco `unsafe`">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-03/src/main.rs:here}}
```

</Listing>

Creare un puntatore non causa danni; è solo quando tentiamo di accedere al valore a cui punta che potremmo ritrovarci a gestire un valore non valido.

Nota anche che nelle Liste 20-1 e 20-3, abbiamo creato puntatori raw `*const i32` e `*mut i32` che puntavano entrambi alla stessa posizione di memoria, dove è memorizzato `num`. Se invece avessimo provato a creare un riferimento immutabile e uno mutabile a `num`, il codice non sarebbe stato compilato perché le regole di ownership di Rust non permettono un riferimento mutabile contemporaneamente a qualsiasi riferimento immutabile. Con i puntatori raw, possiamo creare un puntatore mutabile e un puntatore immutabile alla stessa posizione e modificare i dati attraverso il puntatore mutabile, creando potenzialmente una race condition sui dati. Fai attenzione!

Con tutti questi pericoli, perché dovresti mai usare i puntatori raw? Un caso d'uso principale è quando ti interfacci con codice C, come vedrai nella prossima sezione. Un altro caso è quando costruisci astrazioni sicure che il borrow checker non comprende. Introdurremo le funzioni unsafe e poi guarderemo un esempio di un'astrazione sicura che usa codice unsafe.

### Chiamare una Funzione o un Metodo Unsafe {#calling-an-unsafe-function-or-method}

Il secondo tipo di operazione che puoi eseguire in un blocco unsafe è chiamare funzioni unsafe. Le funzioni e i metodi unsafe sembrano esattamente come le funzioni e i metodi regolari, ma hanno una `unsafe` extra prima del resto della definizione. La parola chiave `unsafe` in questo contesto indica che la funzione ha requisiti che dobbiamo rispettare quando chiamiamo questa funzione, perché Rust non può garantire che abbiamo soddisfatto questi requisiti. Chiamando una funzione unsafe all'interno di un blocco `unsafe`, stiamo dicendo che abbiamo letto la documentazione di questa funzione e ci assumiamo la responsabilità di rispettare i contratti della funzione.

Ecco una funzione unsafe chiamata `dangerous` che non fa nulla nel suo corpo:

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-01-unsafe-fn/src/main.rs:here}}
```

Dobbiamo chiamare la funzione `dangerous` all'interno di un blocco `unsafe` separato. Se proviamo a chiamare `dangerous` senza il blocco `unsafe`, otterremo un errore:

```console
{{#include ../listings/ch20-advanced-features/output-only-01-missing-unsafe/output.txt}}
```

Con il blocco `unsafe`, stiamo affermando a Rust che abbiamo letto la documentazione della funzione, che sappiamo come usarla correttamente e che abbiamo verificato di rispettare il contratto della funzione.

Per eseguire operazioni unsafe nel corpo di una funzione `unsafe`, devi comunque usare un blocco `unsafe`, proprio come all'interno di una funzione regolare, e il compilatore ti avviserà se te ne dimentichi. Questo ci aiuta a mantenere i blocchi `unsafe` il più piccoli possibile, poiché le operazioni unsafe potrebbero non essere necessarie in tutto il corpo della funzione.

#### Creare un'Astrazione Sicura sopra Codice Unsafe {#creating-a-safe-abstraction-over-unsafe-code}

Il fatto che una funzione contenga codice unsafe non significa che dobbiamo marcare l'intera funzione come unsafe. In effetti, avvolgere il codice unsafe in una funzione sicura è un'astrazione comune. Come esempio, studiamo la funzione `split_at_mut` della libreria standard, che richiede un po' di codice unsafe. Esploreremo come potremmo implementarla. Questo metodo sicuro è definito su slice mutabili: prende una slice e la trasforma in due dividendo la slice all'indice dato come argomento. La Lista 20-4 mostra come usare `split_at_mut`.

<Listing number="20-4" caption="Usare la funzione sicura `split_at_mut`">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-04/src/main.rs:here}}
```

</Listing>

Non possiamo implementare questa funzione usando solo Rust sicuro. Un tentativo potrebbe assomigliare alla Lista 20-5, che non compila. Per semplicità, implementeremo `split_at_mut` come una funzione piuttosto che come un metodo e solo per slice di valori `i32` piuttosto che per un tipo generico `T`.

<Listing number="20-5" caption="Un tentativo di implementazione di `split_at_mut` usando solo Rust sicuro">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-05/src/main.rs:here}}
```

</Listing>

Questa funzione prima ottiene la lunghezza totale della slice. Poi, asserisce che l'indice dato come parametro è all'interno della slice controllando se è minore o uguale alla lunghezza. L'asserzione significa che se passiamo un indice maggiore della lunghezza per dividere la slice, la funzione andrà in panic prima di tentare di usare quell'indice.

Poi, restituiamo due slice mutabili in una tupla: una dall'inizio della slice originale all'indice `mid` e un'altra da `mid` alla fine della slice.

Quando proviamo a compilare il codice nella Lista 20-5, otterremo un errore:

```console
{{#include ../listings/ch20-advanced-features/listing-20-05/output.txt}}
```

Il borrow checker di Rust non può capire che stiamo prendendo in prestito parti diverse della slice; sa solo che stiamo prendendo in prestito dalla stessa slice due volte. Prendere in prestito parti diverse di una slice è fondamentalmente okay perché le due slice non si sovrappongono, ma Rust non è abbastanza intelligente da saperlo. Quando sappiamo che il codice è okay, ma Rust non lo sa, è il momento di ricorrere al codice unsafe.

La Lista 20-6 mostra come usare un blocco `unsafe`, un puntatore raw e alcune chiamate a funzioni unsafe per far funzionare l'implementazione di `split_at_mut`.

<Listing number="20-6" caption="Usare codice unsafe nell'implementazione della funzione `split_at_mut`">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-06/src/main.rs:here}}
```

</Listing>

Ricorda dalla sezione ["Il Tipo Slice"][the-slice-type]<!-- ignore --> nel Capitolo 4 che una slice è un puntatore a dei dati e la lunghezza della slice. Usiamo il metodo `len` per ottenere la lunghezza di una slice e il metodo `as_mut_ptr` per accedere al puntatore raw di una slice. In questo caso, poiché abbiamo una slice mutabile di valori `i32`, `as_mut_ptr` restituisce un puntatore raw con il tipo `*mut i32`, che abbiamo memorizzato nella variabile `ptr`.

Manteniamo l'asserzione che l'indice `mid` è all'interno della slice. Poi, arriviamo al codice unsafe: la funzione `slice::from_raw_parts_mut` prende un puntatore raw e una lunghezza, e crea una slice. Usiamo questa funzione per creare una slice che inizia da `ptr` ed è lunga `mid` elementi. Poi, chiamiamo il metodo `add` su `ptr` con `mid` come argomento per ottenere un puntatore raw che inizia a `mid`, e creiamo una slice usando quel puntatore e il numero rimanente di elementi dopo `mid` come lunghezza.

La funzione `slice::from_raw_parts_mut` è unsafe perché prende un puntatore raw e deve fidarsi che questo puntatore sia valido. Anche il metodo `add` sui puntatori raw è unsafe perché deve fidarsi che la posizione dell'offset sia anch'essa un puntatore valido. Pertanto, abbiamo dovuto mettere un blocco `unsafe` attorno alle nostre chiamate a `slice::from_raw_parts_mut` e `add` così da poterle chiamare. Guardando il codice e aggiungendo l'asserzione che `mid` deve essere minore o uguale a `len`, possiamo dire che tutti i puntatori raw usati all'interno del blocco `unsafe` saranno puntatori validi a dati all'interno della slice. Questo è un uso accettabile e appropriato di `unsafe`.

Nota che non dobbiamo marcare la funzione risultante `split_at_mut` come `unsafe`, e possiamo chiamare questa funzione da Rust sicuro. Abbiamo creato un'astrazione sicura al codice unsafe con un'implementazione della funzione che usa codice `unsafe` in modo sicuro, perché crea solo puntatori validi dai dati a cui questa funzione ha accesso.

Al contrario, l'uso di `slice::from_raw_parts_mut` nella Lista 20-7 probabilmente crasherebbe quando la slice viene usata. Questo codice prende una posizione di memoria arbitraria e crea una slice lunga 10.000 elementi.

<Listing number="20-7" caption="Creare una slice da una posizione di memoria arbitraria">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-07/src/main.rs:here}}
```

</Listing>

Non possediamo la memoria a questa posizione arbitraria, e non c'è garanzia che la slice creata da questo codice contenga valori `i32` validi. Tentare di usare `values` come se fosse una slice valida risulta in un comportamento indefinito.

#### Usare Funzioni `extern` per Chiamare Codice Esterno {#using-extern-functions-to-call-external-code}

A volte il tuo codice Rust potrebbe dover interagire con codice scritto in un altro linguaggio. Per questo, Rust ha la parola chiave `extern` che facilita la creazione e l'uso di una _Foreign Function Interface (FFI)_, che è un modo per un linguaggio di programmazione di definire funzioni e permettere a un diverso linguaggio di programmazione (straniero) di chiamare quelle funzioni.

La Lista 20-8 dimostra come configurare un'integrazione con la funzione `abs` della libreria standard C. Le funzioni dichiarate all'interno dei blocchi `extern` sono generalmente unsafe da chiamare dal codice Rust, quindi i blocchi `extern` devono anche essere marcati `unsafe`. Il motivo è che altri linguaggi non fanno rispettare le regole e le garanzie di Rust, e Rust non può controllarle, quindi la responsabilità ricade sul programmatore per assicurare la sicurezza.

<Listing number="20-8" file-name="src/main.rs" caption="Dichiarare e chiamare una funzione `extern` definita in un altro linguaggio">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-08/src/main.rs}}
```

</Listing>

All'interno del blocco `unsafe extern "C"`, elenchiamo i nomi e le firme delle funzioni esterne da un altro linguaggio che vogliamo chiamare. La parte `"C"` definisce quale _application binary interface (ABI)_ usa la funzione esterna: l'ABI definisce come chiamare la funzione a livello di assembly. L'ABI `"C"` è la più comune e segue l'ABI del linguaggio di programmazione C. Informazioni su tutte le ABI supportate da Rust sono disponibili nella [Rust Reference][ABI].

Ogni elemento dichiarato all'interno di un blocco `unsafe extern` è implicitamente unsafe. Tuttavia, alcune funzioni FFI *sono* sicure da chiamare. Ad esempio, la funzione `abs` della libreria standard C non ha considerazioni sulla sicurezza della memoria, e sappiamo che può essere chiamata con qualsiasi `i32`. In casi come questo, possiamo usare la parola chiave `safe` per dire che questa specifica funzione è sicura da chiamare anche se si trova in un blocco `unsafe extern`. Una volta apportata quella modifica, chiamarla non richiede più un blocco `unsafe`, come mostrato nella Lista 20-9.

<Listing number="20-9" file-name="src/main.rs" caption="Marcare esplicitamente una funzione come `safe` all'interno di un blocco `unsafe extern` e chiamarla in modo sicuro">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-09/src/main.rs}}
```

</Listing>

Marcare una funzione come `safe` non la rende intrinsecamente sicura! Invece, è come una promessa che stai facendo a Rust che è sicura. È ancora tua responsabilità assicurarti che quella promessa venga mantenuta!

#### Chiamare Funzioni Rust da Altri Linguaggi {#calling-rust-functions-from-other-languages}

Possiamo anche usare `extern` per creare un'interfaccia che permetta ad altri linguaggi di chiamare funzioni Rust. Invece di creare un intero blocco `extern`, aggiungiamo la parola chiave `extern` e specifichiamo l'ABI da usare appena prima della parola chiave `fn` per la funzione rilevante. Dobbiamo anche aggiungere un'annotazione `#[unsafe(no_mangle)]` per dire al compilatore Rust di non mangle il nome di questa funzione. Il _mangling_ è quando un compilatore cambia il nome che abbiamo dato a una funzione in un nome diverso che contiene più informazioni per altre parti del processo di compilazione da consumare, ma è meno leggibile per gli umani. Ogni compilatore di linguaggio di programmazione mangle i nomi leggermente diversamente, quindi affinché una funzione Rust sia nominabile da altri linguaggi, dobbiamo disabilitare il name mangling del compilatore Rust. Questo è unsafe perché potrebbero esserci collisioni di nomi tra librerie senza il mangling integrato, quindi è nostra responsabilità assicurarci che il nome che scegliamo sia sicuro da esportare senza mangling.

Nell'esempio seguente, rendiamo la funzione `call_from_c` accessibile dal codice C, dopo che è stata compilata in una libreria condivisa e collegata da C:

```
#[unsafe(no_mangle)]
pub extern "C" fn call_from_c() {
    println!("Just called a Rust function from C!");
}
```

Questo uso di `extern` richiede `unsafe` solo nell'attributo, non sul blocco `extern`.

### Accedere o Modificare una Variabile Statica Mutabile {#accessing-or-modifying-a-mutable-static-variable}

In questo libro, non abbiamo ancora parlato delle variabili globali, che Rust supporta ma che possono essere problematiche con le regole di ownership di Rust. Se due thread accedono alla stessa variabile globale mutabile, può causare una race condition sui dati.

In Rust, le variabili globali sono chiamate variabili _static_. La Lista 20-10 mostra un esempio di dichiarazione e uso di una variabile statica con una string slice come valore.

<Listing number="20-10" file-name="src/main.rs" caption="Definire e usare una variabile statica immutabile">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-10/src/main.rs}}
```

</Listing>

Le variabili statiche sono simili alle costanti, di cui abbiamo parlato nella sezione ["Dichiarare Costanti"][constants]<!-- ignore --> nel Capitolo 3. I nomi delle variabili statiche sono in `SCREAMING_SNAKE_CASE` per convenzione. Le variabili statiche possono memorizzare solo riferimenti con lifetime `'static`, il che significa che il compilatore Rust può capire il lifetime e non siamo tenuti ad annotarlo esplicitamente. Accedere a una variabile statica immutabile è sicuro.

Una sottile differenza tra costanti e variabili statiche immutabili è che i valori in una variabile statica hanno un indirizzo fisso in memoria. Usare il valore accederà sempre agli stessi dati. Le costanti, d'altra parte, sono autorizzate a duplicare i loro dati ogni volta che vengono usate. Un'altra differenza è che le variabili statiche possono essere mutabili. Accedere e modificare variabili statiche mutabili è _unsafe_. La Lista 20-11 mostra come dichiarare, accedere e modificare una variabile statica mutabile chiamata `COUNTER`.

<Listing number="20-11" file-name="src/main.rs" caption="Leggere da o scrivere su una variabile statica mutabile è unsafe.">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-11/src/main.rs}}
```

</Listing>

Come per le variabili regolari, specifichiamo la mutabilità usando la parola chiave `mut`. Qualsiasi codice che legge o scrive da `COUNTER` deve essere all'interno di un blocco `unsafe`. Il codice nella Lista 20-11 compila e stampa `COUNTER: 3` come ci aspetteremmo perché è single-threaded. Avere più thread che accedono a `COUNTER` risulterebbe probabilmente in race conditions sui dati, quindi è un comportamento indefinito. Pertanto, dobbiamo marcare l'intera funzione come `unsafe` e documentare il limite di sicurezza così che chiunque chiami la funzione sappia cosa è e cosa non è permesso fare in modo sicuro.

Ogni volta che scriviamo una funzione unsafe, è idiomatico scrivere un commento che inizia con `SAFETY` e spiega cosa deve fare il chiamante per chiamare la funzione in modo sicuro. Allo stesso modo, ogni volta che eseguiamo un'operazione unsafe, è idiomatico scrivere un commento che inizia con `SAFETY` per spiegare come vengono rispettate le regole di sicurezza.

Inoltre, il compilatore negherà per default qualsiasi tentativo di creare riferimenti a una variabile statica mutabile tramite un lint del compilatore. Devi o optare esplicitamente per uscire dalle protezioni di quel lint aggiungendo un'annotazione `#[allow(static_mut_refs)]` o accedere alla variabile statica mutabile tramite un puntatore raw creato con uno degli operatori di borrow raw. Ciò include i casi in cui il riferimento viene creato invisibilmente, come quando viene usato in `println!` in questo elenco di codice. Richiedere che i riferimenti alle variabili statiche mutabili siano creati tramite puntatori raw aiuta a rendere più ovvi i requisiti di sicurezza per usarli.

Con dati mutabili accessibili globalmente, è difficile assicurarsi che non ci siano race conditions sui dati, ed è per questo che Rust considera le variabili statiche mutabili come unsafe. Dove possibile, è preferibile usare le tecniche di concorrenza e i puntatori smart thread-safe di cui abbiamo parlato nel Capitolo 16 così che il compilatore controlli che l'accesso ai dati da thread diversi sia fatto in modo sicuro.

### Implementare un Trait Unsafe {#implementing-an-unsafe-trait}

Possiamo usare `unsafe` per implementare un trait unsafe. Un trait è unsafe quando almeno uno dei suoi metodi ha qualche invariante che il compilatore non può verificare. Dichiariamo che un trait è `unsafe` aggiungendo la parola chiave `unsafe` prima di `trait` e marcando l'implementazione del trait come `unsafe` anch'essa, come mostrato nella Lista 20-12.

<Listing number="20-12" caption="Definire e implementare un trait unsafe">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-12/src/main.rs:here}}
```

</Listing>

Usando `unsafe impl`, stiamo promettendo che rispetteremo gli invarianti che il compilatore non può verificare.

Come esempio, ricorda i trait marker `Send` e `Sync` di cui abbiamo parlato nella sezione ["Concurrency Estensibile con `Send` e `Sync`"][send-and-sync]<!-- ignore --> nel Capitolo 16: il compilatore implementa automaticamente questi trait se i nostri tipi sono composti interamente da altri tipi che implementano `Send` e `Sync`. Se implementiamo un tipo che contiene un tipo che non implementa `Send` o `Sync`, come i puntatori raw, e vogliamo marcare quel tipo come `Send` o `Sync`, dobbiamo usare `unsafe`. Rust non può verificare che il nostro tipo rispetti le garanzie che può essere inviato in sicurezza tra thread o accessibile da più thread; quindi, dobbiamo fare quei controlli manualmente e indicarlo con `unsafe`.

### Accedere ai Campi di una Union {#accessing-fields-of-a-union}

L'ultima azione che funziona solo con `unsafe` è accedere ai campi di una union. Una *union* è simile a una `struct`, ma solo un campo dichiarato è usato in una particolare istanza in un dato momento. Le union sono usate principalmente per interfacciarsi con le union nel codice C. Accedere ai campi di una union è unsafe perché Rust non può garantire il tipo dei dati attualmente memorizzati nell'istanza della union. Puoi imparare di più sulle union nella [Rust Reference][unions].

### Usare Miri per Controllare il Codice Unsafe {#using-miri-to-check-unsafe-code}

Quando scrivi codice unsafe, potresti voler controllare che ciò che hai scritto sia effettivamente sicuro e corretto. Uno dei modi migliori per farlo è usare Miri, uno strumento ufficiale di Rust per rilevare il comportamento indefinito. Mentre il borrow checker è uno strumento _statico_ che funziona in fase di compilazione, Miri è uno strumento _dinamico_ che funziona a runtime. Controlla il tuo codice eseguendo il tuo programma, o la sua suite di test, e rilevando quando violi le regole che comprende su come Rust dovrebbe funzionare.

Usare Miri richiede una build nightly di Rust (di cui parliamo di più nell'[Appendice G: Come è Fatto Rust e "Nightly Rust"][nightly]<!-- ignore -->). Puoi installare sia una versione nightly di Rust che lo strumento Miri digitando `rustup +nightly component add miri`. Questo non cambia quale versione di Rust usa il tuo progetto; aggiunge solo lo strumento al tuo sistema così puoi usarlo quando vuoi. Puoi eseguire Miri su un progetto digitando `cargo +nightly miri run` o `cargo +nightly miri test`.

Per un esempio di quanto questo possa essere utile, considera cosa succede quando lo eseguiamo contro la Lista 20-7.

```console
{{#include ../listings/ch20-advanced-features/listing-20-07/output.txt}}
```

Miri ci avvisa correttamente che stiamo facendo un cast da un intero a un puntatore, il che potrebbe essere un problema, ma Miri non può determinare se esiste un problema perché non sa come il puntatore ha avuto origine. Poi, Miri restituisce un errore dove la Lista 20-7 ha un comportamento indefinito perché abbiamo un puntatore dangling. Grazie a Miri, ora sappiamo che c'è un rischio di comportamento indefinito, e possiamo pensare a come rendere sicuro il codice. In alcuni casi, Miri può persino fare raccomandazioni su come correggere gli errori.

Miri non cattura tutto ciò che potresti sbagliare quando scrivi codice unsafe. Miri è uno strumento di analisi dinamica, quindi cattura solo problemi con il codice che viene effettivamente eseguito. Ciò significa che dovrai usarlo in congiunzione con buone tecniche di test per aumentare la tua fiducia nel codice unsafe che hai scritto. Miri non copre nemmeno ogni possibile modo in cui il tuo codice può essere insicuro.

In altre parole: se Miri _cattura_ un problema, sai che c'è un bug, ma il fatto che Miri _non catturi_ un bug non significa che non ci sia un problema. Può catturarne molti, però. Prova a eseguirlo sugli altri esempi di codice unsafe in questo capitolo e vedi cosa dice!

Puoi imparare di più su Miri nel [suo repository GitHub][miri].

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="when-to-use-unsafe-code"></a>

### Usare il Codice Unsafe Correttamente {#using-unsafe-code-correctly}

Usare `unsafe` per usare uno dei cinque superpoteri appena discussi non è sbagliato o nemmeno malvisto, ma è più difficile ottenere il codice `unsafe` corretto perché il compilatore non può aiutare a mantenere la sicurezza della memoria. Quando hai una ragione per usare il codice `unsafe`, puoi farlo, e avere l'annotazione esplicita `unsafe` rende più facile rintracciare la fonte dei problemi quando si verificano. Ogni volta che scrivi codice unsafe, puoi usare Miri per aiutarti a essere più sicuro che il codice che hai scritto rispetti le regole di Rust.

Per un'esplorazione molto più approfondita di come lavorare efficacemente con l'unsafe Rust, leggi la guida ufficiale di Rust per `unsafe`, [The Rustonomicon][nomicon].

{{#quiz ../quizzes/ch19-01-unsafe-rust.toml}}

[permission-violations]: ch04-02-references-and-borrowing.html#the-borrow-checker-finds-permission-violations
[ABI]: https://doc.rust-lang.org/reference/items/external-blocks.html#abi
[the-slice-type]: ch04-04-slices.html#the-slice-type
[constants]: ch03-01-variables-and-mutability.html#declaring-constants
[send-and-sync]: ch16-04-extensible-concurrency-sync-and-send.html
[the-slice-type]: ch04-03-slices.html#the-slice-type
[unions]: https://doc.rust-lang.org/reference/items/unions.html
[miri]: https://github.com/rust-lang/miri
[editions]: appendix-05-editions.html
[nightly]: appendix-07-nightly-rust.html
[nomicon]: https://doc.rust-lang.org/nomicon/
