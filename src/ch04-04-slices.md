## Il tipo Slice {#the-slice-type}

Gli *slice* ti permettono di fare riferimento a una sequenza contigua di elementi in una [raccolta](ch08-00-common-collections.md) anziché all'intera raccolta. Uno slice è una specie di riferimento, quindi è un puntatore non proprietario.

Per motivare l'utilità degli slice, risolviamo un piccolo problema di programmazione: scrivere una funzione che prenda una stringa di parole separate da spazi e restituisca la prima parola trovata in quella stringa. Se la funzione non trova uno spazio nella stringa, l'intera stringa deve essere una sola parola, quindi dovrebbe essere restituita tutta la stringa. Senza gli slice, potremmo scrivere la firma della funzione così:

```rust,ignore
fn first_word(s: &String) -> ?
```

La funzione `first_word` ha un `&String` come parametro. Non vogliamo l'ownership della stringa, quindi va bene. Ma cosa dovremmo restituire? Non abbiamo davvero un modo per parlare di una *parte* di una stringa. Tuttavia, potremmo restituire l'indice della fine della parola, indicato da uno spazio. Proviamo, come mostrato nella Listing 4-7.

<span class="filename">Filename: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch04-understanding-ownership/listing-04-07/src/main.rs:here}}
```

<span class="caption">Listing 4-7: La funzione `first_word` che restituisce un valore di indice di byte nel parametro `String`</span>

Poiché dobbiamo scorrere l'elemento `String` elemento per elemento e verificare se un valore è uno spazio, convertiamo la nostra `String` in un array di byte usando il metodo `as_bytes`:

```rust,ignore
{{#rustdoc_include ../listings/ch04-understanding-ownership/listing-04-07/src/main.rs:as_bytes}}
```

Successivamente, creiamo un iteratore sull'array di byte usando il metodo `iter`:

```rust,ignore
{{#rustdoc_include ../listings/ch04-understanding-ownership/listing-04-07/src/main.rs:iter}}
```

Discuteremo gli iteratori in modo più dettagliato nel [Capitolo 13][ch13]<!-- ignore -->. Per ora, sappi che `iter` è un metodo che restituisce ogni elemento in una raccolta e che `enumerate` avvolge il risultato di `iter` e restituisce ogni elemento come parte di una tupla invece. Il primo elemento della tupla restituita da `enumerate` è l'indice, e il secondo elemento è un riferimento all'elemento. Questo è un po' più conveniente che calcolare l'indice da soli.

Poiché il metodo `enumerate` restituisce una tupla, possiamo usare i pattern per destrutturare quella tupla. Discuteremo i pattern più nel dettaglio nel [Capitolo 6][ch6]<!-- ignore -->. Nel ciclo `for`, specifichiamo un pattern che ha `i` per l'indice nella tupla e `&item` per il singolo byte nella tupla. Poiché otteniamo un riferimento all'elemento da `.iter().enumerate()`, usiamo `&` nel pattern.

All'interno del ciclo `for`, cerchiamo il byte che rappresenta lo spazio usando la sintassi letterale dei byte. Se troviamo uno spazio, restituiamo la posizione. Altrimenti, restituiamo la lunghezza della stringa usando `s.len()`:

```rust,ignore
{{#rustdoc_include ../listings/ch04-understanding-ownership/listing-04-07/src/main.rs:inside_for}}
```

Ora abbiamo un modo per scoprire l'indice della fine della prima parola nella stringa, ma c'è un problema. Stiamo restituendo un `usize` da solo, ma è un numero significativo solo nel contesto del `&String`. In altre parole, poiché è un valore separato dalla `String`, non c'è garanzia che sarà ancora valido in futuro. Considera il programma nella Listing 4-8 che usa la funzione `first_word` della Listing 4-7.

<span class="filename">Filename: src/main.rs</span>

```aquascope,interpreter+permissions,boundaries,stepper,horizontal
fn first_word(s: &String) -> usize {
    let bytes = s.as_bytes();

    for (i, &item) in bytes.iter().enumerate() {
        if item == b' ' {
            return i;
        }
    }

    s.len()
}

fn main() {
    let mut s = String::from("hello world");`(focus)`
    let word = first_word(&s);`[]`
    s.clear();`[]``{}`    
}
``` 

<span class="caption">Listing 4-8: Memorizzare il risultato della chiamata alla funzione `first_word` e poi modificare il contenuto della `String`</span>

Questo programma compila senza errori, poiché `s` mantiene i permessi di scrittura dopo la chiamata a `first_word`. Poiché `word` non è collegato allo stato di `s` in alcun modo, `word` contiene ancora il valore `5`. Potremmo usare quel valore `5` con la variabile `s` per provare a estrarre la prima parola, ma sarebbe un bug perché il contenuto di `s` è cambiato da quando abbiamo salvato `5` in `word`.

Avere a che fare con l'indice in `word` che esce di sincronia con i dati in `s` è noioso e soggetto a errori! Gestire questi indici è ancora più fragile se scriviamo una funzione `second_word`. La sua firma dovrebbe assomigliare a questa:

```rust,ignore
fn second_word(s: &String) -> (usize, usize) {
```

Ora stiamo tracciando un indice di *inizio* e uno di *fine*, e abbiamo ancora più valori che sono stati calcolati da dati in uno stato particolare ma non sono legati a quello stato. Abbiamo tre variabili non correlate che fluttuano e che devono essere mantenute in sincronia.

Fortunatamente, Rust ha una soluzione a questo problema: gli slice di stringa.

### Slice di stringa {#string-slices}

Uno *slice di stringa* è un riferimento a una parte di una `String`, e assomiglia a questo:

```aquascope,interpreter
#fn main() {
let s = String::from("hello world");

let hello: &str = &s[0..5];
let world: &str = &s[6..11];
let s2: &String = &s; `[]`
#}
```

Invece di un riferimento all'intera `String` (come `s2`), `hello` è un riferimento a una porzione della `String`, specificato nel bit extra `[0..5]`. Creiamo gli slice usando un intervallo tra parentesi quadre specificando `[starting_index..ending_index]`, dove `starting_index` è la prima posizione nello slice e `ending_index` è una posizione oltre l'ultima posizione nello slice.

Gli slice sono tipi speciali di riferimenti perché sono puntatori "grassi", o puntatori con metadati. Qui, i metadati sono la lunghezza dello slice. Possiamo vedere questi metadati cambiando la nostra visualizzazione per sbirciare all'interno delle strutture dati di Rust:

```aquascope,interpreter,concreteTypes,hideCode
fn main() {
    let s = String::from("hello world");

    let hello: &str = &s[0..5];
    let world: &str = &s[6..11];
    let s2: &String = &s; // not a slice, for comparison
    `[]`
}
```

Osserva che le variabili `hello` e `world` hanno entrambe un campo `ptr` e un campo `len`, che insieme definiscono le regioni sottolineate della stringa sull'heap. Puoi anche vedere qui come appare effettivamente una `String`: una stringa è un vettore di byte (`Vec<u8>`), che contiene una lunghezza `len` e un buffer `buf` che ha un puntatore `ptr` e una capacità `cap`.

Poiché gli slice sono riferimenti, modificano anche i permessi sui dati referenziati. Ad esempio, osserva qui sotto che quando `hello` viene creato come slice di `s`, allora `s` perde i permessi di scrittura e di proprietà:

```aquascope,permissions,stepper,boundaries
fn main() {
    let mut s = String::from("hello");
    let hello: &str = &s[0..5];
    println!("{hello}");
    s.push_str(" world");
}
```

#### Sintassi degli intervalli {#range-syntax}

Con la sintassi degli intervalli `..` di Rust, se vuoi iniziare dall'indice zero, puoi omettere il valore prima dei due punti. In altre parole, questi sono uguali:

```rust
let s = String::from("hello");

let slice = &s[0..2];
let slice = &s[..2];
```

Allo stesso modo, se il tuo slice include l'ultimo byte della `String`, puoi omettere il numero finale. Ciò significa che questi sono uguali:

```rust
let s = String::from("hello");

let len = s.len();

let slice = &s[3..len];
let slice = &s[3..];
```

Puoi anche omettere entrambi i valori per prendere uno slice dell'intera stringa. Quindi questi sono uguali:

```rust
let s = String::from("hello");

let len = s.len();

let slice = &s[0..len];
let slice = &s[..];
```

> Nota: gli indici degli intervalli degli slice di stringa devono trovarsi su confini validi dei caratteri UTF-8. Se tenti di creare uno slice di stringa nel mezzo di un carattere multibyte, il tuo programma uscirà con un errore. Per gli scopi di introdurre gli slice di stringa, stiamo assumendo solo ASCII in questa sezione; una discussione più approfondita sulla gestione UTF-8 è nella sezione ["Memorizzare testo codificato UTF-8 con le Stringhe"][strings]<!-- ignore --> del Capitolo 8.

#### Riscrivere `first_word` con gli slice di stringa {#rewriting-first_word-with-string-slices}

Con tutte queste informazioni in mente, riscriviamo `first_word` per restituire uno slice. Il tipo che significa "slice di stringa" è scritto come `&str`:

<span class="filename">Filename: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch04-understanding-ownership/no-listing-18-first-word-slice/src/main.rs:here}}
```

Otteniamo l'indice per la fine della parola nello stesso modo in cui abbiamo fatto nella Listing 4-7, cercando la prima occorrenza di uno spazio. Quando troviamo uno spazio, restituiamo uno slice di stringa usando l'inizio della stringa e l'indice dello spazio come indici di inizio e fine.

Ora quando chiamiamo `first_word`, otteniamo un singolo valore che è legato ai dati sottostanti. Il valore è composto da un riferimento al punto di inizio dello slice e dal numero di elementi nello slice.

Restituire uno slice funzionerebbe anche per una funzione `second_word`:

```rust,ignore
fn second_word(s: &String) -> &str {
```

Ora abbiamo un'API semplice che è molto più difficile da sbagliare, perché il compiler assicurerà che i riferimenti nella `String` rimangano validi. Ricorda il bug nel programma della Listing 4-8, quando abbiamo ottenuto l'indice alla fine della prima parola ma poi abbiamo cancellato la stringa rendendo il nostro indice non valido? Quel codice era logicamente errato ma non mostrava errori immediati. I problemi si sarebbero presentati più tardi se avessimo continuato a provare a usare l'indice della prima parola con una stringa svuotata. Gli slice rendono questo bug impossibile e ci fanno sapere che abbiamo un problema con il nostro codice molto prima. Ad esempio:

<span class="filename">Filename: src/main.rs</span>

```aquascope,permissions,boundaries,stepper,shouldFail
#fn first_word(s: &String) -> &str {
#    let bytes = s.as_bytes();
#
#    for (i, &item) in bytes.iter().enumerate() {
#        if item == b' ' {
#            return &s[0..i];
#        }
#    }
#
#    &s[..]
#}
fn main() {
    let mut s = String::from("hello world");
    let word = first_word(&s);`(focus,paths:s)`
    s.clear();`{}`
    println!("the first word is: {}", word);
}
```

Puoi vedere che chiamare `first_word` ora rimuove il permesso di scrittura da `s`, il che ci impedisce di chiamare `s.clear()`. Ecco l'errore del compiler:

```console
{{#include ../listings/ch04-understanding-ownership/no-listing-19-slice-error/output.txt}}
```

Ricorda dalle regole del prestito (borrowing) che se abbiamo un riferimento immutabile a qualcosa, non possiamo anche prendere un riferimento mutabile. Poiché `clear` deve troncare la `String`, ha bisogno di ottenere un riferimento mutabile. La `println!` dopo la chiamata a `clear` usa il riferimento in `word`, quindi il riferimento immutabile deve ancora essere attivo a quel punto. Rust non consente al riferimento mutabile in `clear` e al riferimento immutabile in `word` di esistere contemporaneamente, e la compilazione fallisce. Non solo Rust ha reso la nostra API più facile da usare, ma ha anche eliminato un'intera classe di errori al momento della compilazione!

#### I letterali di stringa sono slice {#string-literals-are-slices}

Ricorda che abbiamo parlato di come i letterali di stringa siano memorizzati all'interno del binario. Ora che sappiamo degli slice, possiamo capire correttamente i letterali di stringa:

```rust
let s = "Hello, world!";
```

Il tipo di `s` qui è `&str`: è uno slice che punta a quel punto specifico del binario. Questo è anche il motivo per cui i letterali di stringa sono immutabili; `&str` è un riferimento immutabile.

#### Gli slice di stringa come parametri {#string-slices-as-parameters}

Sapere che puoi prendere slice di letterali e valori `String` ci porta a un ulteriore miglioramento di `first_word`, e cioè la sua firma:

```rust,ignore
fn first_word(s: &String) -> &str {
```

Un Rustacean più esperto scriverebbe la firma mostrata nella Listing 4-9 invece perché ci permette di usare la stessa funzione sia su valori `&String` che su valori `&str`.

```rust,ignore
{{#rustdoc_include ../listings/ch04-understanding-ownership/listing-04-09/src/main.rs:here}}
```

<span class="caption">Listing 4-9: Migliorare la funzione `first_word` usando uno slice di stringa per il tipo del parametro `s`</span>

Se abbiamo uno slice di stringa, possiamo passarlo direttamente. Se abbiamo una `String`, possiamo passare uno slice della `String` o un riferimento alla `String`. Questa flessibilità sfrutta le *coercizioni di dereferenziazione*, una caratteristica che tratteremo nella sezione ["Coercizioni implicite di dereferenziazione con funzioni e metodi"][deref-coercions]<!--ignore--> del Capitolo 15.

Definire una funzione che prenda uno slice di stringa invece di un riferimento a una `String` rende la nostra API più generale e utile senza perdere alcuna funzionalità:

<span class="filename">Filename: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch04-understanding-ownership/listing-04-09/src/main.rs:usage}}
```

### Altri slice {#other-slices}

Gli slice di stringa, come puoi immaginare, sono specifici per le stringhe. Ma c'è anche un tipo di slice più generale. Considera questo array:

```rust
let a = [1, 2, 3, 4, 5];
```

Proprio come potremmo voler fare riferimento a una parte di una stringa, potremmo voler fare riferimento a una parte di un array. Lo faremmo così:

```rust
let a = [1, 2, 3, 4, 5];

let slice = &a[1..3];

assert_eq!(slice, &[2, 3]);
```

Questo slice ha il tipo `&[i32]`. Funziona allo stesso modo degli slice di stringa, memorizzando un riferimento al primo elemento e una lunghezza. Userai questo tipo di slice per tutti i tipi di altre raccolte. Discuteremo queste raccolte in dettaglio quando parleremo dei vettori nel Capitolo 8.

{{#quiz ../quizzes/ch04-04-slices.toml}}

## Riepilogo {#summary}

Gli slice sono un tipo speciale di riferimento che si riferiscono a sotto-intervalli di una sequenza, come una stringa o un vettore. Al momento dell'esecuzione, uno slice è rappresentato come un "puntatore grasso" che contiene un puntatore all'inizio dell'intervallo e una lunghezza dell'intervallo. Un vantaggio degli slice rispetto agli intervalli basati su indici è che lo slice non può essere invalidato mentre viene utilizzato.

[ch13]: ch13-02-iterators.html
[ch6]: ch06-02-match.html#patterns-that-bind-to-values
[strings]: ch08-02-strings.html#storing-utf-8-encoded-text-with-strings
[deref-coercions]: ch15-02-deref.html#implicit-deref-coercions-with-functions-and-methods
