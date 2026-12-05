## Tipi di dati {#data-types}

Ogni valore in Rust è di un certo _tipo di dati_, che indica a Rust quale tipo di dati viene specificato, in modo che sappia come lavorarci. Esamineremo due sottoinsiemi di tipi di dati: scalari e composti.

Tieni presente che Rust è un linguaggio a _tipizzazione statica_, il che significa che deve conoscere i tipi di tutte le variabili al momento della compilazione. Il compilatore di solito può dedurre quale tipo vogliamo usare in base al valore e a come lo utilizziamo. Nei casi in cui sono possibili molti tipi, come quando abbiamo convertito una `String` in un tipo numerico usando `parse` nella sezione [“Confrontare il tentativo con il numero segreto”][comparing-the-guess-to-the-secret-number]<!-- ignore --> del Capitolo 2, dobbiamo aggiungere un'annotazione di tipo, come questa:

```rust
let guess: u32 = "42".parse().expect("Not a number!");
```

Se non aggiungiamo l'annotazione di tipo `: u32` mostrata nel codice precedente, Rust visualizzerà il seguente errore, il che significa che il compilatore ha bisogno di più informazioni da noi per sapere quale tipo vogliamo usare:

```console
{{#include ../listings/ch03-common-programming-concepts/output-only-01-no-type-annotations/output.txt}}
```

Vedrai diverse annotazioni di tipo per altri tipi di dati.

### Tipi scalari {#scalar-types}

Un tipo _scalare_ rappresenta un singolo valore. Rust ha quattro tipi scalari primari: interi, numeri in virgola mobile, booleani e caratteri. Potresti riconoscerli da altri linguaggi di programmazione. Vediamo come funzionano in Rust.

#### Tipi interi {#integer-types}

Un _intero_ è un numero senza componente frazionaria. Abbiamo usato un tipo intero nel Capitolo 2, il tipo `u32`. Questa dichiarazione di tipo indica che il valore associato dovrebbe essere un intero senza segno (i tipi di interi con segno iniziano con `i` invece di `u`) che occupa 32 bit di spazio. La Tabella 3-1 mostra i tipi interi integrati in Rust. Possiamo usare una qualsiasi di queste varianti per dichiarare il tipo di un valore intero.

<span class="caption">Tabella 3-1: Tipi interi in Rust</span>

| Lunghezza | Con segno | Senza segno |
| --------- | --------- | ----------- |
| 8 bit     | `i8`      | `u8`        |
| 16 bit    | `i16`     | `u16`       |
| 32 bit    | `i32`     | `u32`       |
| 64 bit    | `i64`     | `u64`       |
| 128 bit   | `i128`    | `u128`      |
| Dipendente dall'architettura | `isize` | `usize` |

Ogni variante può essere con segno o senza segno e ha una dimensione esplicita. _Con segno_ e _senza segno_ si riferiscono alla possibilità che il numero sia negativo—in altre parole, se il numero deve avere un segno (con segno) o se sarà sempre positivo e può quindi essere rappresentato senza segno (senza segno). È come scrivere numeri su carta: quando il segno conta, un numero viene mostrato con un segno più o meno; tuttavia, quando è sicuro assumere che il numero sia positivo, viene mostrato senza segno. I numeri con segno sono memorizzati utilizzando la rappresentazione in [complemento a due][twos-complement]<!-- ignore -->.

Ogni variante con segno può memorizzare numeri da −(2<sup>n − 1</sup>) a 2<sup>n − 1</sup> − 1 inclusi, dove _n_ è il numero di bit utilizzati dalla variante. Quindi, un `i8` può memorizzare numeri da −(2<sup>7</sup>) a 2<sup>7</sup> − 1, che equivale a −128 a 127. Le varianti senza segno possono memorizzare numeri da 0 a 2<sup>n</sup> − 1, quindi un `u8` può memorizzare numeri da 0 a 2<sup>8</sup> − 1, che equivale a 0 a 255.

Inoltre, i tipi `isize` e `usize` dipendono dall'architettura del computer su cui è in esecuzione il tuo programma: 64 bit se sei su un'architettura a 64 bit e 32 bit se sei su un'architettura a 32 bit.

Puoi scrivere letterali interi in uno qualsiasi dei formati mostrati nella Tabella 3-2. Nota che i letterali numerici che possono essere di più tipi numerici consentono un suffisso di tipo, come `57u8`, per designare il tipo. I letterali numerici possono anche usare `_` come separatore visivo per rendere il numero più leggibile, come `1_000`, che avrà lo stesso valore di se avessi specificato `1000`.

<span class="caption">Tabella 3-2: Letterali interi in Rust</span>

| Letterali numerici | Esempio       |
| ------------------ | ------------- |
| Decimale           | `98_222`      |
| Esadecimale        | `0xff`        |
| Ottale             | `0o77`        |
| Binario            | `0b1111_0000` |
| Byte (solo `u8`)   | `b'A'`        |

Quindi, come fai a sapere quale tipo di intero usare? Se non sei sicuro, i default di Rust sono generalmente un buon punto di partenza: i tipi interi sono impostati su `i32` per default. La situazione principale in cui useresti `isize` o `usize` è quando si indicizza una qualche raccolta.

> ##### Overflow degli interi {#integer-overflow}
>
> Supponiamo di avere una variabile di tipo `u8` che può contenere valori tra 0 e 255. Se provi a cambiare la variabile in un valore al di fuori di quell'intervallo, come 256, si verificherà un _overflow degli interi_, che può portare a uno di due comportamenti. Quando compili in modalità debug, Rust include controlli per l'overflow degli interi che causano il _panic_ del tuo programma a runtime se questo comportamento si verifica. Rust usa il termine _panicking_ quando un programma esce con un errore; discuteremo i panic più approfonditamente nella sezione [“Errori irrecuperabili con `panic!`”][unrecoverable-errors-with-panic]<!-- ignore --> del Capitolo 9.
>
> Quando compili in modalità release con il flag `--release`, Rust _non_ include controlli per l'overflow degli interi che causano panic. Invece, se si verifica un overflow, Rust esegue un _wrapping in complemento a due_. In breve, i valori maggiori del valore massimo che il tipo può contenere “fanno il giro” fino al minimo dei valori che il tipo può contenere. Nel caso di un `u8`, il valore 256 diventa 0, il valore 257 diventa 1, e così via. Il programma non andrà in panic, ma la variabile avrà un valore che probabilmente non è quello che ti aspettavi. Affidarsi al comportamento di wrapping dell'overflow degli interi è considerato un errore.
>
> Per gestire esplicitamente la possibilità di overflow, puoi usare queste famiglie di metodi forniti dalla libreria standard per i tipi numerici primitivi:
>
> - Wrapping in tutte le modalità con i metodi `wrapping_*`, come `wrapping_add`.
> - Restituire il valore `None` se c'è overflow con i metodi `checked_*`.
> - Restituire il valore e un booleano che indica se c'è stato overflow con i metodi `overflowing_*`.
> - Saturare al valore minimo o massimo con i metodi `saturating_*`.

#### Tipi in virgola mobile {#floating-point-types}

Rust ha anche due tipi primitivi per i _numeri in virgola mobile_, che sono numeri con punti decimali. I tipi in virgola mobile di Rust sono `f32` e `f64`, che sono rispettivamente di 32 bit e 64 bit. Il tipo predefinito è `f64` perché sulle CPU moderne è approssimativamente veloce quanto `f32` ma è capace di maggiore precisione. Tutti i tipi in virgola mobile sono con segno.

Ecco un esempio che mostra i numeri in virgola mobile in azione:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-06-floating-point/src/main.rs}}
```

I numeri in virgola mobile sono rappresentati secondo lo standard IEEE-754.

#### Operazioni numeriche {#numeric-operations}

Rust supporta le operazioni matematiche di base che ti aspetteresti per tutti i tipi numerici: addizione, sottrazione, moltiplicazione, divisione e resto. La divisione intera tronca verso zero all'intero più vicino. Il codice seguente mostra come useresti ogni operazione numerica in un'istruzione `let`:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-07-numeric-operations/src/main.rs}}
```

Ogni espressione in queste istruzioni usa un operatore matematico e viene valutata in un singolo valore, che viene poi associato a una variabile. L'[Appendice B][appendix_b]<!-- ignore --> contiene un elenco di tutti gli operatori forniti da Rust.

#### Il tipo Booleano {#the-boolean-type}

Come nella maggior parte degli altri linguaggi di programmazione, un tipo booleano in Rust ha due possibili valori: `true` e `false`. I booleani sono di un byte. Il tipo booleano in Rust è specificato usando `bool`. Per esempio:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-08-boolean/src/main.rs}}
```

Il modo principale per usare i valori booleani è attraverso le condizioni, come un'espressione `if`. Tratteremo come funzionano le espressioni `if` in Rust nella sezione [“Flusso di controllo”][control-flow]<!-- ignore -->.

#### Il tipo Carattere {#the-character-type}

Il tipo `char` di Rust è il tipo alfabetico più primitivo del linguaggio. Ecco alcuni esempi di dichiarazione di valori `char`:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-09-char/src/main.rs}}
```

Nota che specifichiamo i letterali `char` con apici singoli, a differenza dei letterali stringa, che usano apici doppi. Il tipo `char` di Rust è di 4 byte e rappresenta un valore scalare Unicode, il che significa che può rappresentare molto più che solo ASCII. Lettere accentate; caratteri cinesi, giapponesi e coreani; emoji; e spazi a larghezza zero sono tutti valori `char` validi in Rust. I valori scalari Unicode vanno da `U+0000` a `U+D7FF` e da `U+E000` a `U+10FFFF` inclusi. Tuttavia, un “carattere” non è davvero un concetto in Unicode, quindi la tua intuizione umana su cosa sia un “carattere” potrebbe non coincidere con cosa sia un `char` in Rust. Discuteremo questo argomento in dettaglio in [“Memorizzare testo codificato UTF-8 con le stringhe”][strings]<!-- ignore --> nel Capitolo 8.

{{#quiz ../quizzes/ch03-02-data-types-sec1-scalar.toml}}

### Tipi composti {#compound-types}

I _tipi composti_ possono raggruppare più valori in un unico tipo. Rust ha due tipi composti primitivi: tuple e array.

#### Il tipo Tuple {#the-tuple-type}

Una _tuple_ è un modo generale per raggruppare un certo numero di valori di tipi diversi in un unico tipo composto. Le tuple hanno una lunghezza fissa: una volta dichiarate, non possono crescere o ridursi in dimensione.

Creiamo una tuple scrivendo un elenco di valori separati da virgole all'interno di parentesi. Ogni posizione nella tuple ha un tipo, e i tipi dei diversi valori nella tuple non devono essere gli stessi. Abbiamo aggiunto annotazioni di tipo opzionali in questo esempio:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-10-tuples/src/main.rs}}
```

La variabile `tup` è associata all'intera tuple perché una tuple è considerata un singolo elemento composto. Per ottenere i singoli valori da una tuple, possiamo usare il pattern matching per destrutturare un valore tuple, come questo:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-11-destructuring-tuples/src/main.rs}}
```

Questo programma prima crea una tuple e la associa alla variabile `tup`. Poi usa un pattern con `let` per prendere `tup` e trasformarlo in tre variabili separate, `x`, `y` e `z`. Questo è chiamato _destrutturazione_ perché rompe la singola tuple in tre parti. Infine, il programma stampa il valore di `y`, che è `6.4`.

Possiamo anche accedere a un elemento della tuple direttamente usando un punto (`.`) seguito dall'indice del valore che vogliamo accedere. Per esempio:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-12-tuple-indexing/src/main.rs}}
```

Questo programma crea la tuple `x` e poi accede a ogni elemento della tuple usando i loro rispettivi indici. Come nella maggior parte dei linguaggi di programmazione, il primo indice in una tuple è 0.

La tuple senza alcun valore ha un nome speciale, _unit_. Questo valore e il suo tipo corrispondente sono entrambi scritti `()` e rappresentano un valore vuoto o un tipo di ritorno vuoto. Le espressioni restituiscono implicitamente il valore unit se non restituiscono alcun altro valore.

Inoltre, possiamo modificare singoli elementi di una tuple mutabile. Per esempio:

<span class="filename">Nome file: src/main.rs</span>

```rust
fn main() {
    let mut x: (i32, i32) = (1, 2);
    x.0 = 0;
    x.1 += 5;
}
```

Questo programma imposta il primo elemento a zero e aggiunge cinque al secondo elemento. Il valore finale di `x` è `(0, 7)`.

#### Il tipo Array {#the-array-type}

Un altro modo per avere una raccolta di più valori è con un _array_. A differenza di una tuple, ogni elemento di un array deve avere lo stesso tipo. A differenza degli array in alcuni altri linguaggi, gli array in Rust hanno una lunghezza fissa.

Scriviamo i valori in un array come un elenco separato da virgole all'interno di parentesi quadre:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-13-arrays/src/main.rs}}
```

Gli array sono utili quando vuoi che i tuoi dati siano allocati sullo stack, come gli altri tipi che abbiamo visto finora, piuttosto che sull'heap (discuteremo lo stack e l'heap più nel [Capitolo 4][stack-and-heap]<!-- ignore -->) o quando vuoi assicurarti di avere sempre un numero fisso di elementi. Tuttavia, un array non è flessibile come il tipo vector. Un vector è un tipo di raccolta simile fornito dalla libreria standard che _è_ consentito crescere o ridursi in dimensione perché i suoi contenuti vivono sull'heap. Se non sei sicuro se usare un array o un vector, probabilmente dovresti usare un vector. Il [Capitolo 8][vectors]<!-- ignore --> discute i vector più in dettaglio.

Tuttavia, gli array sono più utili quando sai che il numero di elementi non dovrà cambiare. Per esempio, se stessi usando i nomi dei mesi in un programma, probabilmente useresti un array piuttosto che un vector perché sai che conterrà sempre 12 elementi:

```rust
let months = ["January", "February", "March", "April", "May", "June", "July",
              "August", "September", "October", "November", "December"];
```

Scrivi il tipo di un array usando parentesi quadre con il tipo di ogni elemento, un punto e virgola, e poi il numero di elementi nell'array, così:

```rust
let a: [i32; 5] = [1, 2, 3, 4, 5];
```

Qui, `i32` è il tipo di ogni elemento. Dopo il punto e virgola, il numero `5` indica che l'array contiene cinque elementi.

Puoi anche inizializzare un array per contenere lo stesso valore per ogni elemento specificando il valore iniziale, seguito da un punto e virgola, e poi la lunghezza dell'array tra parentesi quadre, come mostrato qui:

```rust
let a = [3; 5];
```

L'array chiamato `a` conterrà `5` elementi che saranno tutti impostati al valore `3` inizialmente. Questo è lo stesso che scrivere `let a = [3, 3, 3, 3, 3];` ma in modo più conciso.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->
<a id="accessing-array-elements"></a>

#### Accesso agli elementi dell'array {#array-element-access}

Un array è un singolo blocco di memoria di dimensione nota e fissa che può essere allocato sullo stack. Puoi accedere agli elementi di un array usando l'indicizzazione, così:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-14-array-indexing/src/main.rs}}
```

In questo esempio, la variabile chiamata `first` otterrà il valore `1` perché questo è il valore all'indice `[0]` nell'array. La variabile chiamata `second` otterrà il valore `2` dall'indice `[1]` nell'array.

#### Accesso non valido agli elementi dell'array {#invalid-array-element-access}

Vediamo cosa succede se provi ad accedere a un elemento di un array che è oltre la fine dell'array. Supponiamo di eseguire questo codice, simile al gioco per indovinare il numero del Capitolo 2, per ottenere un indice dell'array dall'utente:

<span class="filename">Nome file: src/main.rs</span>

```rust,ignore,panics
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-15-invalid-array-access/src/main.rs}}
```

Questo codice compila con successo. Se esegui questo codice usando `cargo run` e inserisci `0`, `1`, `2`, `3` o `4`, il programma stamperà il valore corrispondente a quell'indice nell'array. Se invece inserisci un numero oltre la fine dell'array, come `10`, vedrai un output come questo:

<!-- manual-regeneration
cd listings/ch03-common-programming-concepts/no-listing-15-invalid-array-access
cargo run
10
-->

```console
thread 'main' panicked at src/main.rs:19:19:
index out of bounds: the len is 5 but the index is 10
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Il programma ha generato un errore a runtime nel punto in cui è stato usato un valore non valido nell'operazione di indicizzazione. Il programma è uscito con un messaggio di errore e non ha eseguito l'istruzione `println!` finale. Quando tenti di accedere a un elemento usando l'indicizzazione, Rust controllerà che l'indice specificato sia minore della lunghezza dell'array. Se l'indice è maggiore o uguale alla lunghezza, Rust andrà in panic. Questo controllo deve avvenire a runtime, specialmente in questo caso, perché il compilatore non può assolutamente sapere quale valore l'utente inserirà quando eseguirà il codice in seguito.

Questo è un esempio dei principi di sicurezza della memoria di Rust in azione. In molti linguaggi a basso livello, questo tipo di controllo non viene fatto, e quando fornisci un indice errato, può essere acceduta memoria non valida. Rust ti protegge da questo tipo di errore uscendo immediatamente invece di permettere l'accesso alla memoria e continuando. Il Capitolo 9 discute di più sulla gestione degli errori di Rust e su come puoi scrivere codice leggibile e sicuro che non va in panic né permette accessi a memoria non valida.

{{#quiz ../quizzes/ch03-02-data-types-sec2-compound.toml}}

[comparing-the-guess-to-the-secret-number]: ch02-00-guessing-game-tutorial.html#comparing-the-guess-to-the-secret-number
[twos-complement]: https://en.wikipedia.org/wiki/Two%27s_complement
[control-flow]: ch03-05-control-flow.html#control-flow
[strings]: ch08-02-strings.html#storing-utf-8-encoded-text-with-strings
[stack-and-heap]: ch04-01-what-is-ownership.html
[vectors]: ch08-01-vectors.html
[unrecoverable-errors-with-panic]: ch09-01-unrecoverable-errors-with-panic.html
[wrapping]: https://doc.rust-lang.org/std/num/struct.Wrapping.html
[appendix_b]: appendix-02-operators.md
