## Memorizzare testo codificato in UTF-8 con le stringhe {#storing-utf-8-encoded-text-with-strings}

Abbiamo parlato delle stringhe nel Capitolo 4, ma ora le esamineremo più in profondità. I nuovi Rustacean spesso si bloccano sulle stringhe per una combinazione di tre motivi: la propensione di Rust a esporre gli errori possibili, il fatto che le stringhe siano una struttura dati più complicata di quanto molti programmatori credano, e UTF-8. Questi fattori si combinano in un modo che può sembrare difficile quando si proviene da altri linguaggi di programmazione.

Discutiamo delle stringhe nel contesto delle collezioni perché le stringhe sono implementate come una collezione di byte, più alcuni metodi per fornire funzionalità utili quando quei byte vengono interpretati come testo. In questa sezione, parleremo delle operazioni su `String` che ogni tipo di collezione possiede, come la creazione, l'aggiornamento e la lettura. Discuteremo anche i modi in cui `String` è diverso dalle altre collezioni, ovvero come l'indicizzazione in una `String` sia complicata dalle differenze tra come le persone e i computer interpretano i dati `String`.

<!-- Old headings. Do not remove or links may break. -->

<a id="what-is-a-string"></a>

### Definire le stringhe {#defining-strings}

Definiremo prima cosa intendiamo con il termine _stringa_. Rust ha solo un tipo di stringa nel linguaggio principale, che è la slice di stringa `str`, che di solito si vede nella sua forma presa in prestito, `&str`. Nel Capitolo 4, abbiamo parlato delle slice di stringa, che sono riferimenti a dati di stringa codificati in UTF-8 memorizzati altrove. Le stringhe letterali, ad esempio, sono memorizzate nel binario del programma e sono quindi slice di stringa.

Il tipo `String`, fornito dalla libreria standard di Rust piuttosto che codificato nel linguaggio principale, è un tipo di stringa codificata in UTF-8, espandibile, mutabile e di proprietà. Quando i Rustacean si riferiscono alle "stringhe" in Rust, potrebbero riferirsi sia al tipo `String` che al tipo slice di stringa `&str`, non solo a uno di questi tipi. Sebbene questa sezione riguardi principalmente `String`, entrambi i tipi sono ampiamente utilizzati nella libreria standard di Rust, e sia `String` che le slice di stringa sono codificate in UTF-8.

### Creare una nuova Stringa {#creating-a-new-string}

Molte delle stesse operazioni disponibili con `Vec<T>` sono disponibili anche con `String`, perché `String` è effettivamente implementato come un wrapper attorno a un vettore di byte con alcune garanzie, restrizioni e capacità aggiuntive. Un esempio di una funzione che funziona allo stesso modo con `Vec<T>` e `String` è la funzione `new` per creare un'istanza, mostrata nella Lista 8-11.

<Listing number="8-11" caption="Creazione di una nuova `String` vuota">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-11/src/main.rs:here}}
```

</Listing>

Questa riga crea una nuova stringa vuota chiamata `s`, in cui possiamo poi caricare dati. Spesso, avremo alcuni dati iniziali con cui vogliamo iniziare la stringa. Per questo, usiamo il metodo `to_string`, disponibile su qualsiasi tipo che implementa il trait `Display`, come fanno le stringhe letterali. La Lista 8-12 mostra due esempi.

<Listing number="8-12" caption="Uso del metodo `to_string` per creare una `String` da una stringa letterale">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-12/src/main.rs:here}}
```

</Listing>

Questo codice crea una stringa contenente `initial contents`.

Possiamo anche usare la funzione `String::from` per creare una `String` da una stringa letterale. Il codice nella Lista 8-13 è equivalente al codice nella Lista 8-12 che usa `to_string`.

<Listing number="8-13" caption="Uso della funzione `String::from` per creare una `String` da una stringa letterale">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-13/src/main.rs:here}}
```

</Listing>

Poiché le stringhe sono usate per così tante cose, possiamo usare molte diverse API generiche per le stringhe, offrendoci molte opzioni. Alcune possono sembrare ridondanti, ma hanno tutte il loro posto! In questo caso, `String::from` e `to_string` fanno la stessa cosa, quindi quale scegliere è una questione di stile e leggibilità.

Ricorda che le stringhe sono codificate in UTF-8, quindi possiamo includere qualsiasi dato correttamente codificato in esse, come mostrato nella Lista 8-14.

<Listing number="8-14" caption="Memorizzazione di saluti in diverse lingue nelle stringhe">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-14/src/main.rs:here}}
```

</Listing>

Tutti questi sono valori `String` validi.

### Aggiornare una Stringa {#updating-a-string}

Una `String` può crescere in dimensione e il suo contenuto può cambiare, proprio come il contenuto di un `Vec<T>`, se si aggiungono più dati. Inoltre, puoi comodamente usare l'operatore `+` o la macro `format!` per concatenare valori `String`.

<!-- Old headings. Do not remove or links may break. -->

<a id="appending-to-a-string-with-push_str-and-push"></a>

#### Aggiungere con `push_str` o `push` {#appending-with-push_str-or-push}

Possiamo far crescere una `String` usando il metodo `push_str` per aggiungere una slice di stringa, come mostrato nella Lista 8-15.

<Listing number="8-15" caption="Aggiunta di una slice di stringa a una `String` usando il metodo `push_str`">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-15/src/main.rs:here}}
```

</Listing>

Dopo queste due righe, `s` conterrà `foobar`. Il metodo `push_str` accetta una slice di stringa perché non necessariamente vogliamo prendere la proprietà del parametro. Ad esempio, nel codice della Lista 8-16, vogliamo poter usare `s2` dopo aver aggiunto il suo contenuto a `s1`.

<Listing number="8-16" caption="Uso di una slice di stringa dopo aver aggiunto il suo contenuto a una `String`">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-16/src/main.rs:here}}
```

</Listing>

Se il metodo `push_str` prendesse la proprietà di `s2`, non potremmo stampare il suo valore nell'ultima riga. Tuttavia, questo codice funziona come ci si aspetta!

Il metodo `push` accetta un singolo carattere come parametro e lo aggiunge alla `String`. La Lista 8-17 aggiunge la lettera _l_ a una `String` usando il metodo `push`.

<Listing number="8-17" caption="Aggiunta di un carattere a un valore `String` usando `push`">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-17/src/main.rs:here}}
```

</Listing>

Di conseguenza, `s` conterrà `lol`.

<!-- Old headings. Do not remove or links may break. -->

<a id="concatenation-with-the--operator-or-the-format-macro"></a>

#### Concatenare con `+` o `format!` {#concatenating-with--or-format}

Spesso, vorrai combinare due stringhe esistenti. Un modo per farlo è usare l'operatore `+`, come mostrato nella Lista 8-18.

<Listing number="8-18" caption="Uso dell'operatore `+` per combinare due valori `String` in un nuovo valore `String`">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-18/src/main.rs:here}}
```

</Listing>

La stringa `s3` conterrà `Hello, world!`. La ragione per cui `s1` non è più valido dopo l'addizione, e la ragione per cui abbiamo usato un riferimento a `s2`, ha a che fare con la firma del metodo che viene chiamato quando usiamo l'operatore `+`. L'operatore `+` usa il metodo `add`, la cui firma assomiglia a questa:

```rust,ignore
fn add(self, s: &str) -> String {
```

Nella libreria standard, vedrai `add` definito usando i generici e i tipi associati. Qui, abbiamo sostituito con tipi concreti, che è ciò che accade quando chiamiamo questo metodo con valori `String`. Discuteremo dei generici nel Capitolo 10. Questa firma ci dà gli indizi di cui abbiamo bisogno per capire gli aspetti complicati dell'operatore `+`.

Primo, `s2` ha una `&`, il che significa che stiamo aggiungendo un riferimento alla seconda stringa alla prima stringa. Questo è dovuto al parametro `s` nella funzione `add`: possiamo aggiungere solo una slice di stringa a una `String`; non possiamo aggiungere due valori `String` insieme. Ma aspetta: il tipo di `&s2` è `&String`, non `&str`, come specificato nel secondo parametro di `add`. Allora, perché la Lista 8-18 compila?

La ragione per cui possiamo usare `&s2` nella chiamata a `add` è che il compilatore può convertire l'argomento `&String` in un `&str`. Quando chiamiamo il metodo `add`, Rust usa una coercizione di dereferenziazione, che qui trasforma `&s2` in `&s2[..]`. Discuteremo della coercizione di dereferenziazione più in profondità nel Capitolo 15. Poiché `add` non prende la proprietà del parametro `s`, `s2` sarà ancora una `String` valida dopo questa operazione.

<!-- BEGIN INTERVENTION: f1ab2171-96f0-4380-b16d-9055a9a00415 -->
Secondo, possiamo vedere nella firma che `add` prende la proprietà di `self`, perché `self` *non* ha una `&`. Questo significa che `s1` nella Lista 8-18 sarà spostato nella chiamata a `add` e non sarà più valido dopo. Quindi, sebbene `let s3 = s1 + &s2;` sembri copiare entrambe le stringhe e crearne una nuova, questa istruzione invece fa quanto segue:
1. `add` prende la proprietà di `s1`,
2. aggiunge una copia del contenuto di `s2` a `s1`,
3. e poi restituisce la proprietà di `s1`.

Se `s1` ha abbastanza capacità per `s2`, non si verificano allocazioni di memoria. Tuttavia, se `s1` non ha abbastanza capacità per `s2`, allora `s1` farà internamente un'allocazione di memoria più grande per contenere entrambe le stringhe.
<!-- END INTERVENTION -->

Se dobbiamo concatenare più stringhe, il comportamento dell'operatore `+` diventa scomodo:

```rust
{{#rustdoc_include ../listings/ch08-common-collections/no-listing-01-concat-multiple-strings/src/main.rs:here}}
```

A questo punto, `s` sarà `tic-tac-toe`. Con tutti i caratteri `+` e `"`, è difficile capire cosa stia succedendo. Per combinare le stringhe in modi più complicati, possiamo invece usare la macro `format!`:

```rust
{{#rustdoc_include ../listings/ch08-common-collections/no-listing-02-format/src/main.rs:here}}
```

Questo codice imposta anche `s` su `tic-tac-toe`. La macro `format!` funziona come `println!`, ma invece di stampare l'output sullo schermo, restituisce una `String` con il contenuto. La versione del codice che usa `format!` è molto più facile da leggere, e il codice generato dalla macro `format!` usa riferimenti in modo che questa chiamata non prenda la proprietà di nessuno dei suoi parametri.

{{#quiz ../quizzes/ch08-02-string-sec1.toml}}

### Indicizzare nelle stringhe {#indexing-into-strings}

In molti altri linguaggi di programmazione, accedere ai singoli caratteri in una stringa referenziandoli per indice è un'operazione valida e comune. Tuttavia, se provi ad accedere a parti di una `String` usando la sintassi di indicizzazione in Rust, otterrai un errore. Considera il codice non valido nella Lista 8-19.

<Listing number="8-19" caption="Tentativo di usare la sintassi di indicizzazione con una `String`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-19/src/main.rs:here}}
```

</Listing>

Questo codice risulterà nel seguente errore:

```console
{{#include ../listings/ch08-common-collections/listing-08-19/output.txt}}
```

L'errore racconta la storia: le stringhe di Rust non supportano l'indicizzazione. Ma perché no? Per rispondere a quella domanda, dobbiamo discutere di come Rust memorizza le stringhe in memoria.

#### Rappresentazione interna {#internal-representation}

Una `String` è un wrapper sopra un `Vec<u8>`. Diamo un'occhiata ad alcuni dei nostri esempi di stringhe correttamente codificate in UTF-8 dalla Lista 8-14. Prima, questa:

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-14/src/main.rs:spanish}}
```

In questo caso, `len` sarà `4`, il che significa che il vettore che memorizza la stringa `"Hola"` è lungo 4 byte. Ognuna di queste lettere occupa 1 byte quando codificata in UTF-8. La riga seguente, tuttavia, potrebbe sorprenderti (nota che questa stringa inizia con la lettera cirillica maiuscola _Ze_, non il numero 3):

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-14/src/main.rs:russian}}
```

Se ti venisse chiesto quanto è lunga la stringa, potresti dire 12. In realtà, la risposta di Rust è 24: è il numero di byte necessari per codificare "Здравствуйте" in UTF-8, perché ogni valore scalare Unicode in quella stringa occupa 2 byte di archiviazione. Pertanto, un indice nei byte della stringa non correlerà sempre a un valore scalare Unicode valido. Per dimostrarlo, considera questo codice Rust non valido:

```rust,ignore,does_not_compile
let hello = "Здравствуйте";
let answer = &hello[0];
```

Sai già che `answer` non sarà `З`, la prima lettera. Quando codificata in UTF-8, il primo byte di `З` è `208` e il secondo è `151`, quindi sembrerebbe che `answer` dovrebbe in realtà essere `208`, ma `208` non è un carattere valido da solo. Restituire `208` probabilmente non è ciò che un utente vorrebbe se chiedesse la prima lettera di questa stringa; tuttavia, sono gli unici dati che Rust ha all'indice di byte 0. Gli utenti generalmente non vogliono che venga restituito il valore del byte, anche se la stringa contiene solo lettere latine: se `&"hi"[0]` fosse codice valido che restituisce il valore del byte, restituirebbe `104`, non `h`.

La risposta, quindi, è che per evitare di restituire un valore inaspettato e causare bug che potrebbero non essere scoperti immediatamente, Rust non compila affatto questo codice e previene i malintesi precocemente nel processo di sviluppo.

<!-- Old headings. Do not remove or links may break. -->

<a id="bytes-and-scalar-values-and-grapheme-clusters-oh-my"></a>

#### Byte, valori scalari e cluster di grafemi {#bytes-scalar-values-and-grapheme-clusters}

Un altro punto riguardo a UTF-8 è che ci sono effettivamente tre modi rilevanti per guardare le stringhe dalla prospettiva di Rust: come byte, valori scalari e cluster di grafemi (la cosa più vicina a ciò che chiameremmo _lettere_).

Se guardiamo la parola hindi "नमस्ते" scritta nello script Devanagari, è memorizzata come un vettore di valori `u8` che assomiglia a questo:

```text
[224, 164, 168, 224, 164, 174, 224, 164, 184, 224, 165, 141, 224, 164, 164,
224, 165, 135]
```

Sono 18 byte ed è così che i computer memorizzano infine questi dati. Se li guardiamo come valori scalari Unicode, che sono ciò che il tipo `char` di Rust è, quei byte assomigliano a questo:

```text
['न', 'म', 'स', '्', 'त', 'े']
```

Ci sono sei valori `char` qui, ma il quarto e il sesto non sono lettere: sono diacritici che non hanno senso da soli. Infine, se li guardiamo come cluster di grafemi, otterremmo ciò che una persona chiamerebbe le quattro lettere che compongono la parola hindi:

```text
["न", "म", "स्", "ते"]
```

Rust fornisce diversi modi per interpretare i dati grezzi delle stringhe che i computer memorizzano, in modo che ogni programma possa scegliere l'interpretazione di cui ha bisogno, indipendentemente dalla lingua umana in cui sono i dati.

Un'ultima ragione per cui Rust non ci permette di indicizzare una `String` per ottenere un carattere è che le operazioni di indicizzazione ci si aspetta che richiedano sempre tempo costante (O(1)). Ma non è possibile garantire quella performance con una `String`, perché Rust dovrebbe attraversare il contenuto dall'inizio all'indice per determinare quanti caratteri validi c'erano.

### Slicing delle stringhe {#slicing-strings}

Indicizzare una stringa è spesso una cattiva idea perché non è chiaro quale dovrebbe essere il tipo di ritorno dell'operazione di indicizzazione della stringa: un valore di byte, un carattere, un cluster di grafemi o una slice di stringa. Se hai davvero bisogno di usare gli indici per creare slice di stringa, quindi, Rust ti chiede di essere più specifico.

Invece di indicizzare usando `[]` con un singolo numero, puoi usare `[]` con un intervallo per creare una slice di stringa contenente byte particolari:

```rust
let hello = "Здравствуйте";

let s = &hello[0..4];
```

Qui, `s` sarà una `&str` che contiene i primi 4 byte della stringa. Prima, abbiamo menzionato che ognuno di questi caratteri era di 2 byte, il che significa che `s` sarà `Зд`.

Se provassimo a fare lo slicing solo di parte dei byte di un carattere con qualcosa come `&hello[0..1]`, Rust andrebbe in panico a runtime nello stesso modo in cui se fosse stato accessibile un indice non valido in un vettore:

```console
{{#include ../listings/ch08-common-collections/output-only-01-not-char-boundary/output.txt}}
```

Dovresti usare cautela quando crei slice di stringa con intervalli, perché farlo può far crashare il tuo programma.

<!-- Old headings. Do not remove or links may break. -->

<a id="methods-for-iterating-over-strings"></a>

### Iterare sulle stringhe {#iterating-over-strings}

Il modo migliore per operare su pezzi di stringhe è essere espliciti sul fatto che si vogliano caratteri o byte. Per singoli valori scalari Unicode, usa il metodo `chars`. Chiamare `chars` su "Зд" separa e restituisce due valori di tipo `char`, e puoi iterare sul risultato per accedere a ogni elemento:

```rust
for c in "Зд".chars() {
    println!("{c}");
}
```

Questo codice stamperà quanto segue:

```text
З
д
```

In alternativa, il metodo `bytes` restituisce ogni byte grezzo, che potrebbe essere appropriato per il tuo dominio:

```rust
for b in "Зд".bytes() {
    println!("{b}");
}
```

Questo codice stamperà i 4 byte che compongono questa stringa:

```text
208
151
208
180
```

Ma assicurati di ricordare che i valori scalari Unicode validi possono essere composti da più di 1 byte.

Ottenere cluster di grafemi dalle stringhe, come con lo script Devanagari, è complesso, quindi questa funzionalità non è fornita dalla libreria standard. Sono disponibili crate su [crates.io](https://crates.io/)<!-- ignore --> se questa è la funzionalità di cui hai bisogno.

<!-- Old headings. Do not remove or links may break. -->

<a id="strings-are-not-so-simple"></a>

### Gestire le complessità delle stringhe {#handling-the-complexities-of-strings}

Per riassumere, le stringhe sono complicate. Diversi linguaggi di programmazione fanno scelte diverse su come presentare questa complessità al programmatore. Rust ha scelto di rendere la gestione corretta dei dati `String` il comportamento predefinito per tutti i programmi Rust, il che significa che i programmatori devono dedicare più pensiero alla gestione dei dati UTF-8 in anticipo. Questo compromesso espone più della complessità delle stringhe di quanto sia apparente in altri linguaggi di programmazione, ma ti impedisce di dover gestire errori che coinvolgono caratteri non-ASCII più tardi nel tuo ciclo di vita di sviluppo.

La buona notizia è che la libreria standard offre molta funzionalità costruita sui tipi `String` e `&str` per aiutare a gestire queste situazioni complesse correttamente. Assicurati di controllare la documentazione per metodi utili come `contains` per la ricerca in una stringa e `replace` per la sostituzione di parti di una stringa con un'altra stringa.

Passiamo a qualcosa di un po' meno complesso: le mappe hash!

{{#quiz ../quizzes/ch08-02-string-sec2.toml}}
