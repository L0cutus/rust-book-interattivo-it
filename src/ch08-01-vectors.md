## Memorizzare liste di valori con i vettori {#storing-lists-of-values-with-vectors}

La prima raccolta che esamineremo è `Vec<T>`, nota anche come vettore.
I vettori ti permettono di memorizzare più di un valore in una singola struttura dati
che posiziona tutti i valori uno accanto all'altro in memoria. I vettori possono memorizzare solo valori
dello stesso tipo. Sono utili quando hai una lista di elementi, come le
righe di testo in un file o i prezzi degli articoli in un carrello della spesa.

### Creare un nuovo vettore {#creating-a-new-vector}

Per creare un nuovo vettore vuoto, chiamiamo la funzione `Vec::new`, come mostrato
nella Lista 8-1.

<Listing number="8-1" caption="Creare un nuovo vettore vuoto per memorizzare valori di tipo `i32`">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-01/src/main.rs:here}}
```

</Listing>

Nota che abbiamo aggiunto un'annotazione di tipo qui. Poiché non stiamo inserendo alcun
valore in questo vettore, Rust non sa che tipo di elementi intendiamo
memorizzare. Questo è un punto importante. I vettori sono implementati usando i generici;
tratteremo come usare i generici con i tuoi tipi nel Capitolo 10. Per ora,
sappi che il tipo `Vec<T>` fornito dalla libreria standard può contenere qualsiasi tipo.
Quando creiamo un vettore per memorizzare un tipo specifico, possiamo specificare il tipo
tra parentesi angolari. Nella Lista 8-1, abbiamo detto a Rust che il `Vec<T>` in `v`
conterrà elementi di tipo `i32`.

Più spesso, creerai un `Vec<T>` con valori iniziali, e Rust dedurrà
il tipo di valore che vuoi memorizzare, quindi raramente avrai bisogno di fare questa
annotazione di tipo. Rust fornisce comodamente la macro `vec!`, che creerà un
nuovo vettore contenente i valori che gli fornisci. La Lista 8-2 crea un nuovo
`Vec<i32>` che contiene i valori `1`, `2` e `3`. Il tipo intero è `i32`
perché è il tipo intero predefinito, come discusso nella sezione ["Tipi di
dati"][data-types]<!-- ignore --> del Capitolo 3.

<Listing number="8-2" caption="Creare un nuovo vettore contenente valori">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-02/src/main.rs:here}}
```

</Listing>

Poiché abbiamo fornito valori `i32` iniziali, Rust può dedurre che il tipo di `v`
è `Vec<i32>`, e l'annotazione di tipo non è necessaria. Successivamente, vedremo come
modificare un vettore.

### Aggiornare un vettore {#updating-a-vector}

Per creare un vettore e poi aggiungere elementi ad esso, possiamo usare il metodo `push`,
come mostrato nella Lista 8-3.

<Listing number="8-3" caption="Usare il metodo `push` per aggiungere valori a un vettore">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-03/src/main.rs:here}}
```

</Listing>

Come per qualsiasi variabile, se vogliamo poter cambiare il suo valore, dobbiamo
renderla mutabile usando la parola chiave `mut`, come discusso nel Capitolo 3. I numeri
che inseriamo sono tutti di tipo `i32`, e Rust lo deduce dai dati, quindi
non abbiamo bisogno dell'annotazione `Vec<i32>`.

### Leggere gli elementi di un vettore {#reading-elements-of-vectors}

Ci sono due modi per fare riferimento a un valore memorizzato in un vettore: tramite l'indicizzazione o
usando il metodo `get`. Negli esempi seguenti, abbiamo annotato i tipi dei
valori restituiti da queste funzioni per maggiore chiarezza.

La Lista 8-4 mostra entrambi i metodi per accedere a un valore in un vettore, con la
sintassi di indicizzazione e il metodo `get`.

<Listing number="8-4" caption="Usare la sintassi di indicizzazione e il metodo `get` per accedere a un elemento in un vettore">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-04/src/main.rs:here}}
```

</Listing>

Nota alcuni dettagli qui. Usiamo il valore di indice `2` per ottenere il terzo elemento
perché i vettori sono indicizzati per numero, partendo da zero. Usare `&` e `[]`
ci dà un riferimento all'elemento al valore di indice. Quando usiamo il metodo `get`
con l'indice passato come argomento, otteniamo un `Option<&T>` che possiamo
usare con `match`.

Rust fornisce questi due modi per fare riferimento a un elemento in modo che tu possa scegliere come
il programma si comporta quando provi a usare un valore di indice al di fuori dell'intervallo
degli elementi esistenti. Come esempio, vediamo cosa succede quando abbiamo un vettore
di cinque elementi e poi proviamo ad accedere a un elemento all'indice 100 con ciascuna
tecnica, come mostrato nella Lista 8-5.

<Listing number="8-5" caption="Tentare di accedere all'elemento all'indice 100 in un vettore contenente cinque elementi">

```rust,should_panic,panics
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-05/src/main.rs:here}}
```

</Listing>

Quando eseguiamo questo codice, il primo metodo `[]` causerà un panic del programma
perché fa riferimento a un elemento inesistente. Questo metodo è migliore da usare quando
vuoi che il tuo programma vada in crash se c'è un tentativo di accedere a un elemento oltre la
fine del vettore.

Quando il metodo `get` riceve un indice che è al di fuori del vettore, restituisce
`None` senza andare in panic. Useresti questo metodo se l'accesso a un elemento
oltre l'intervallo del vettore potesse accadere occasionalmente in circostanze
normali. Il tuo codice avrà quindi una logica per gestire sia
`Some(&element)` che `None`, come discusso nel Capitolo 6. Ad esempio, l'indice
potrebbe provenire da una persona che inserisce un numero. Se inseriscono accidentalmente un
numero troppo grande e il programma ottiene un valore `None`, potresti dire all'utente
quanti elementi ci sono nel vettore attuale e dare loro un'altra possibilità di
inserire un valore valido. Sarebbe più user-friendly che far crashare il programma
a causa di un errore di battitura!

Quando il programma ha un riferimento valido, il borrow checker applica le
regole di ownership e prestito (trattate nel Capitolo 4) per garantire che questo
riferimento e qualsiasi altro riferimento ai contenuti del vettore rimangano validi.
Ricorda la regola che afferma che non puoi avere riferimenti mutabili e immutabili nello stesso
ambito (scope). Quella regola si applica nella Lista 8-6, dove manteniamo un riferimento
immutabile al primo elemento di un vettore e proviamo ad aggiungere un elemento alla
fine. Questo programma non funzionerà se proviamo anche a fare riferimento a quell'elemento più tardi
nella funzione.

<Listing number="8-6" caption="Tentare di aggiungere un elemento a un vettore mantenendo un riferimento a un elemento">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-06/src/main.rs:here}}
```

</Listing>

Compilare questo codice risulterà in questo errore:

```console
{{#include ../listings/ch08-common-collections/listing-08-06/output.txt}}
```

Il codice nella Lista 8-6 potrebbe sembrare che dovrebbe funzionare: Perché un riferimento
al primo elemento dovrebbe preoccuparsi dei cambiamenti alla fine del vettore? Questo errore è
dovuto al modo in cui funzionano i vettori: poiché i vettori mettono i valori uno accanto all'altro
in memoria, aggiungere un nuovo elemento alla fine del vettore potrebbe richiedere
allocare nuova memoria e copiare i vecchi elementi nel nuovo spazio, se non c'è
abbastanza spazio per mettere tutti gli elementi uno accanto all'altro dove il vettore
è attualmente memorizzato. In quel caso, il riferimento al primo elemento punterebbe
a memoria deallocata. Le regole del prestito impediscono ai programmi di
finire in quella situazione.

> Nota: Per maggiori dettagli sull'implementazione del tipo `Vec<T>`, vedi ["The
> Rustonomicon"][nomicon].

### Iterare sui valori in un vettore {#iterating-over-the-values-in-a-vector}

Per accedere a ogni elemento in un vettore a turno, itereremmo attraverso tutti gli
elementi piuttosto che usare gli indici per accedervi uno alla volta. La Lista 8-7 mostra come
usare un ciclo `for` per ottenere riferimenti immutabili a ogni elemento in un vettore di
valori `i32` e stamparli.

<Listing number="8-7" caption="Stampare ogni elemento in un vettore iterando sugli elementi usando un ciclo `for`">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-07/src/main.rs:here}}
```

</Listing>

Per leggere il numero a cui `i` fa riferimento, dobbiamo usare l'operatore di dereferenziazione `*` per accedere al valore in `i` prima di poter aggiungere 1, come trattato in ["Dereferenziare un puntatore accede ai suoi dati"][deref].

Possiamo anche iterare sui riferimenti mutabili a ogni elemento in un vettore mutabile
per apportare modifiche a tutti gli elementi. Il ciclo `for` nella Lista 8-8
aggiungerà `50` a ogni elemento.

<Listing number="8-8" caption="Iterare sui riferimenti mutabili agli elementi in un vettore">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-08/src/main.rs:here}}
```

</Listing>

Per cambiare il valore a cui il riferimento mutabile fa riferimento, usiamo di nuovo l'operatore di dereferenziazione `*` per accedere al valore in `i` prima di poter usare l'operatore `+=`. 

{{#quiz ../quizzes/ch08-01-vec-sec1.toml}}

### Usare gli iteratori in modo sicuro {#safely-using-iterators}

Discuteremo più dettagliatamente su come funzionano gli iteratori nel Capitolo 13.2 ["Elaborare una serie di elementi con gli iteratori"](ch13-02-iterators.html).
Per ora, un dettaglio importante è che gli iteratori contengono un puntatore ai dati all'interno del vettore. Possiamo vedere come
funzionano gli iteratori desuggerendo un ciclo for nelle chiamate ai metodi corrispondenti [`Vec::iter`] e [`Iterator::next`]:

```aquascope,interpreter,horizontal
#fn main() {
#use std::slice::Iter;  
let mut v: Vec<i32>         = vec![1, 2];
let mut iter: Iter<'_, i32> = v.iter();`[]`
let n1: &i32                = iter.next().unwrap();`[]`
let n2: &i32                = iter.next().unwrap();`[]`
let end: Option<&i32>       = iter.next();`[]`
#}
```

Osserva che l'iteratore `iter` è un puntatore che si muove attraverso ogni elemento del vettore. Il metodo `next` avanza
l'iteratore e restituisce un riferimento opzionale all'elemento precedente, sia `Some` (che spacchettiamo) o `None` alla fine del vettore.

Questo dettaglio è rilevante per l'uso sicuro dei vettori. Ad esempio, supponiamo di voler duplicare un vettore in-place, ad esempio `[1, 2]` che diventa `[1, 2, 1, 2]`.
Un'implementazione ingenua potrebbe sembrare questa, annotata con i permessi dedotti dal compilatore:

```aquascope,permissions,stepper,boundaries,shouldFail
fn dup_in_place(v: &mut Vec<i32>) {
    for n_ref in v.iter() {`(focus,paths:*v)`
        v.push(*n_ref);`{}`
    }
}
```

Nota che `v.iter()` rimuove il permesso @Perm{write} da `*v`. Pertanto, l'operazione `v.push(..)` manca del permesso @Perm{write} previsto. Il compilatore Rust rifiuterà questo programma con un messaggio di errore corrispondente:

```text
error[E0502]: cannot borrow `*v` as mutable because it is also borrowed as immutable
 --> test.rs:3:9
  |
2 |     for n_ref in v.iter() {
  |                  --------
  |                  |
  |                  immutable borrow occurs here
  |                  immutable borrow later used here
3 |         v.push(*n_ref);
  |         ^^^^^^^^^^^^^^ mutable borrow occurs here
```

Come discusso nel Capitolo 4, il problema di sicurezza sottostante a questo errore è la lettura di memoria deallocata. Non appena `v.push(1)` avviene, il vettore riallocherà i suoi contenuti e invaliderà il puntatore dell'iteratore. Quindi, per usare gli iteratori in modo sicuro, Rust non ti permette di aggiungere o rimuovere elementi dal vettore durante l'iterazione.

<!-- TODO: add loop support and make this diagram look reasonable -->
<!-- ```aquascope,interpreter,shouldFail,horizontal
fn dup_in_place(v: &mut Vec<i32>) {`[]`
    for n_ref in v.iter() {
        v.push(*n_ref);
    }`[]`
}
fn main() {
    let mut v = vec![1, 2, 3];
    dup_in_place(&mut v);
}
``` -->

One way to iterate over a vector without using a pointer is with a range, like we used for string slices in [Chapter 4.4](ch04-04-slices.html#range-syntax). For example, the range `0 .. v.len()` is an iterator over all indices of a vector `v`, as seen here:

```aquascope,interpreter,horizontal
#fn main() {
#use std::ops::Range; 
let mut v: Vec<i32>        = vec![1, 2];
let mut iter: Range<usize> = 0 .. v.len();`[]`
let i1: usize              = iter.next().unwrap();
let n1: &i32               = &v[i1];`[]`
#}
```

### Using an Enum to Store Multiple Types {#using-an-enum-to-store-multiple-types}

Vectors can only store values that are of the same type. This can be
inconvenient; there are definitely use cases for needing to store a list of
items of different types. Fortunately, the variants of an enum are defined
under the same enum type, so when we need one type to represent elements of
different types, we can define and use an enum!

For example, say we want to get values from a row in a spreadsheet in which
some of the columns in the row contain integers, some floating-point numbers,
and some strings. We can define an enum whose variants will hold the different
value types, and all the enum variants will be considered the same type: that
of the enum. Then, we can create a vector to hold that enum and so, ultimately,
hold different types. We’ve demonstrated this in Listing 8-9.

<Listing number="8-9" caption="Defining an enum to store values of different types in one vector">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-09/src/main.rs:here}}
```

</Listing>

Rust needs to know what types will be in the vector at compile time so that it
knows exactly how much memory on the heap will be needed to store each element.
We must also be explicit about what types are allowed in this vector. If Rust
allowed a vector to hold any type, there would be a chance that one or more of
the types would cause errors with the operations performed on the elements of
the vector. Using an enum plus a `match` expression means that Rust will ensure
at compile time that every possible case is handled, as discussed in Chapter 6.

If you don’t know the exhaustive set of types a program will get at runtime to
store in a vector, the enum technique won’t work. Instead, you can use a trait
object, which we’ll cover in Chapter 18.

Now that we’ve discussed some of the most common ways to use vectors, be sure
to review [the API documentation][vec-api]<!-- ignore --> for all of the many
useful methods defined on `Vec<T>` by the standard library. For example, in
addition to `push`, a `pop` method removes and returns the last element.

### Dropping a Vector Drops Its Elements {#dropping-a-vector-drops-its-elements}

Like any other `struct`, a vector is freed when it goes out of scope, as
annotated in Listing 8-10.

<Listing number="8-10" caption="Showing where the vector and its elements are dropped">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-10/src/main.rs:here}}
```

</Listing>

Quando il vettore viene scartato, anche tutti i suoi contenuti vengono scartati, il che significa che
gli interi che contiene verranno ripuliti. Il borrow checker garantisce che qualsiasi
riferimento ai contenuti di un vettore venga utilizzato solo mentre il vettore stesso è
valido.

Passiamo al prossimo tipo di raccolta: `String`!

{{#quiz ../quizzes/ch08-01-vec-sec2.toml}}

[data-types]: ch03-02-data-types.html#data-types
[nomicon]: https://doc.rust-lang.org/nomicon/vec/vec.html
[vec-api]: https://doc.rust-lang.org/std/vec/struct.Vec.html
[deref]: ch04-02-references-and-borrowing.html#dereferencing-a-pointer-accesses-its-data
[`Vec::iter`]: https://doc.rust-lang.org/std/vec/struct.Vec.html#method.iter
[`Iterator::next`]: https://doc.rust-lang.org/std/iter/trait.Iterator.html#tymethod.next
