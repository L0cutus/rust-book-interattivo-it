## Tipi di dati generici {#generic-data-types}

Usiamo i generici per creare definizioni per elementi come le firme delle funzioni o gli struct, che possiamo poi usare con molti diversi tipi di dati concreti. Diamo prima un'occhiata a come definire funzioni, struct, enum e metodi usando i generici. Poi, discuteremo come i generici influenzano le prestazioni del codice.

### Nelle definizioni di funzioni {#in-function-definitions}

Quando definiamo una funzione che usa i generici, inseriamo i generici nella firma della funzione dove di solito specifichiamo i tipi di dati dei parametri e del valore di ritorno. Facendo così, rendiamo il nostro codice più flessibile e forniamo più funzionalità a chi chiama la nostra funzione, evitando al contempo la duplicazione del codice.

Continuando con la nostra funzione `largest`, la Lista 10-4 mostra due funzioni che trovano entrambe il valore più grande in una slice. Le combineremo poi in una singola funzione che usa i generici.

<Listing number="10-4" file-name="src/main.rs" caption="Due funzioni che differiscono solo per il nome e per i tipi nelle loro firme">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-04/src/main.rs:here}}
```

</Listing>

La funzione `largest_i32` è quella che abbiamo estratto nella Lista 10-3 che trova il valore `i32` più grande in una slice. La funzione `largest_char` trova il valore `char` più grande in una slice. I corpi delle funzioni hanno lo stesso codice, quindi eliminiamo la duplicazione introducendo un parametro di tipo generico in una singola funzione.

Per parametrizzare i tipi in una nuova singola funzione, dobbiamo dare un nome al parametro di tipo, proprio come facciamo per i parametri di valore di una funzione. Puoi usare qualsiasi identificatore come nome per un parametro di tipo. Ma useremo `T` perché, per convenzione, i nomi dei parametri di tipo in Rust sono brevi, spesso solo una lettera, e la convenzione di denominazione dei tipi di Rust è UpperCamelCase. Abbreviazione di _type_, `T` è la scelta predefinita della maggior parte dei programmatori Rust.

Quando usiamo un parametro nel corpo della funzione, dobbiamo dichiarare il nome del parametro nella firma affinché il compilatore sappia cosa significa quel nome. Allo stesso modo, quando usiamo un nome di parametro di tipo nella firma di una funzione, dobbiamo dichiarare il nome del parametro di tipo prima di usarlo. Per definire la funzione generica `largest`, inseriamo le dichiarazioni dei nomi dei tipi tra parentesi angolari, `<>`, tra il nome della funzione e la lista dei parametri, così:

```rust,ignore
fn largest<T>(list: &[T]) -> &T {
```

Leggiamo questa definizione come "La funzione `largest` è generica rispetto a un certo tipo `T`". Questa funzione ha un parametro chiamato `list`, che è una slice di valori di tipo `T`. La funzione `largest` restituirà un riferimento a un valore dello stesso tipo `T`.

La Lista 10-5 mostra la definizione combinata della funzione `largest` che usa il tipo di dati generico nella sua firma. La lista mostra anche come possiamo chiamare la funzione con una slice di valori `i32` o di valori `char`. Nota che questo codice non compila ancora.

<Listing number="10-5" file-name="src/main.rs" caption="La funzione `largest` che usa parametri di tipo generici; questo non compila ancora">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-05/src/main.rs}}
```

</Listing>

Se compiliamo questo codice adesso, otterremo questo errore:

```console
{{#include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-05/output.txt}}
```

<!-- BEGIN INTERVENTION: 0aad53ff-89d7-4d14-8e3d-c17809220252 -->
Il problema sopra è che quando `largest` accetta una slice `&[T]` come input, la funzione non può assumere *nulla* sul tipo `T`. Potrebbe essere `i32`, potrebbe essere `String`, potrebbe essere [`File`](https://doc.rust-lang.org/std/fs/struct.File.html). Tuttavia, `largest` richiede che `T` sia qualcosa con cui puoi confrontare con `>` (cioè che `T` implementi `PartialOrd`, un trait di cui parleremo nella prossima sezione). Alcuni tipi come `i32` e `String` sono confrontabili, ma altri tipi come `File` non lo sono.

In un linguaggio come C++ con i [template](https://en.cppreference.com/w/cpp/language/templates), il compilatore non si lamenterebbe dell'implementazione di `largest`, ma invece si lamenterebbe del tentativo di chiamare `largest` su, ad esempio, una slice di file `&[File]`. Rust invece richiede che tu dichiari in anticipo le capacità previste dei tipi generici. Se `T` deve essere confrontabile, allora `largest` deve dichiararlo. Pertanto, questo errore del compilatore dice che `largest` non compilerà finché `T` non sarà limitato.

Inoltre, a differenza di linguaggi come Java dove tutti gli oggetti hanno un insieme di metodi core come [`Object.toString()`](https://docs.oracle.com/javase/7/docs/api/java/lang/Object.html#toString()), non ci sono metodi core in Rust. Senza limitazioni, un tipo generico `T` non ha capacità: non può essere stampato, clonato o mutato (anche se può essere rilasciato).
<!-- END INTERVENTION -->

### Nelle definizioni di struct {#in-struct-definitions}

Possiamo anche definire struct che usano un parametro di tipo generico in uno o più campi usando la sintassi `<>`. La Lista 10-6 definisce uno struct `Point<T>` per contenere i valori delle coordinate `x` e `y` di qualsiasi tipo.

<Listing number="10-6" file-name="src/main.rs" caption="A `Point<T>` che contiene valori `x` e `y` di tipo `T`">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-06/src/main.rs}}
```

</Listing>

La sintassi per usare i generici nelle definizioni di struct è simile a quella usata nelle definizioni di funzioni. Prima, dichiariamo il nome del parametro di tipo tra parentesi angolari subito dopo il nome dello struct. Poi, usiamo il tipo generico nella definizione dello struct dove altrimenti specificheremmo tipi di dati concreti.

Nota che poiché abbiamo usato solo un tipo generico per definire `Point<T>`, questa definizione dice che lo struct `Point<T>` è generico rispetto a un certo tipo `T`, e i campi `x` e `y` sono _entrambi_ quel stesso tipo, qualunque esso sia. Se creiamo un'istanza di un `Point<T>` che ha valori di tipi diversi, come nella Lista 10-7, il nostro codice non compila.

<Listing number="10-7" file-name="src/main.rs" caption="I campi `x` e `y` devono essere dello stesso tipo perché entrambi hanno lo stesso tipo di dati generico `T`.">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-07/src/main.rs}}
```

</Listing>

In questo esempio, quando assegniamo il valore intero `5` a `x`, facciamo sapere al compilatore che il tipo generico `T` sarà un intero per questa istanza di `Point<T>`. Poi, quando specifichiamo `4.0` per `y`, che abbiamo definito avere lo stesso tipo di `x`, otterremo un errore di tipo non corrispondente come questo:

```console
{{#include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-07/output.txt}}
```

Per definire uno struct `Point` dove `x` e `y` sono entrambi generici ma potrebbero avere tipi diversi, possiamo usare più parametri di tipo generico. Per esempio, nella Lista 10-8, cambiamo la definizione di `Point` per essere generica rispetto ai tipi `T` e `U` dove `x` è di tipo `T` e `y` è di tipo `U`.

<Listing number="10-8" file-name="src/main.rs" caption="A `Point<T, U>` generico rispetto a due tipi in modo che `x` e `y` possano essere valori di tipi diversi">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-08/src/main.rs}}
```

</Listing>

Ora tutte le istanze di `Point` mostrate sono consentite! Puoi usare quanti parametri di tipo generico vuoi in una definizione, ma usarne più di pochi rende il tuo codice difficile da leggere. Se ti accorgi di aver bisogno di molti tipi generici nel tuo codice, potrebbe indicare che il tuo codice ha bisogno di essere ristrutturato in parti più piccole.

### Nelle definizioni di enum {#in-enum-definitions}

Come abbiamo fatto con gli struct, possiamo definire enum per contenere tipi di dati generici nelle loro varianti. Diamo un'altra occhiata all'enum `Option<T>` che la libreria standard fornisce, che abbiamo usato nel Capitolo 6:

```rust
enum Option<T> {
    Some(T),
    None,
}
```

Questa definizione dovrebbe ora avere più senso per te. Come puoi vedere, l'enum `Option<T>` è generico rispetto al tipo `T` e ha due varianti: `Some`, che contiene un valore di tipo `T`, e una variante `None` che non contiene alcun valore. Usando l'enum `Option<T>`, possiamo esprimere il concetto astratto di un valore opzionale, e poiché `Option<T>` è generico, possiamo usare questa astrazione indipendentemente dal tipo del valore opzionale.

Gli enum possono usare anche più tipi generici. La definizione dell'enum `Result` che abbiamo usato nel Capitolo 9 è un esempio:

```rust
enum Result<T, E> {
    Ok(T),
    Err(E),
}
```

L'enum `Result` è generico rispetto a due tipi, `T` e `E`, e ha due varianti: `Ok`, che contiene un valore di tipo `T`, e `Err`, che contiene un valore di tipo `E`. Questa definizione rende comodo usare l'enum `Result` ovunque abbiamo un'operazione che potrebbe avere successo (restituire un valore di un certo tipo `T`) o fallire (restituire un errore di un certo tipo `E`). In effetti, questo è ciò che abbiamo usato per aprire un file nella Lista 9-3, dove `T` è stato riempito con il tipo `std::fs::File` quando il file è stato aperto con successo e `E` è stato riempito con il tipo `std::io::Error` quando c'erano problemi nell'apertura del file.

Quando riconosci situazioni nel tuo codice con multiple definizioni di struct o enum che differiscono solo nei tipi dei valori che contengono, puoi evitare la duplicazione usando tipi generici invece.

### Nelle definizioni di metodi {#in-method-definitions}

Possiamo implementare metodi su struct ed enum (come abbiamo fatto nel Capitolo 5) e usare tipi generici nelle loro definizioni anche. La Lista 10-9 mostra lo struct `Point<T>` che abbiamo definito nella Lista 10-6 con un metodo chiamato `x` implementato su di esso.

<Listing number="10-9" file-name="src/main.rs" caption="Implementing a method named `x` on the `Point<T>` che restituirà un riferimento al campo `x` di tipo `T`">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-09/src/main.rs}}
```

</Listing>

Qui, abbiamo definito un metodo chiamato `x` su `Point<T>` che restituisce un riferimento ai dati nel campo `x`.

Nota che dobbiamo dichiarare `T` subito dopo `impl` così che possiamo usare `T` per specificare che stiamo implementando metodi sul tipo `Point<T>`. Dichiarando `T` come tipo generico dopo `impl`, Rust può identificare che il tipo tra parentesi angolari in `Point` è un tipo generico piuttosto che un tipo concreto. Avremmo potuto scegliere un nome diverso per questo parametro generico rispetto al parametro generico dichiarato nella definizione dello struct, ma usare lo stesso nome è convenzionale. Se scrivi un metodo all'interno di un `impl` che dichiara un tipo generico, quel metodo sarà definito su qualsiasi istanza del tipo, indipendentemente dal tipo concreto che alla fine sostituisce il tipo generico.

Possiamo anche specificare vincoli sui tipi generici quando definiamo metodi sul tipo. Potremmo, per esempio, implementare metodi solo su istanze `Point<f32>` piuttosto che su istanze `Point<T>` con qualsiasi tipo generico. Nella Lista 10-10, usiamo il tipo concreto `f32`, il che significa che non dichiariamo alcun tipo dopo `impl`.

<Listing number="10-10" file-name="src/main.rs" caption="Un blocco `impl` che si applica solo a uno struct con un particolare tipo concreto per il parametro di tipo generico `T`">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-10/src/main.rs:here}}
```

</Listing>

Questo codice significa che il tipo `Point<f32>` avrà un metodo `distance_from_origin`; altre istanze di `Point<T>` dove `T` non è di tipo `f32` non avranno questo metodo definito. Il metodo misura quanto è lontano il nostro punto dal punto alle coordinate (0.0, 0.0) e usa operazioni matematiche disponibili solo per i tipi in virgola mobile.

<!-- BEGIN INTERVENTION: 694bb2d0-f2e6-4b0b-a3e7-2d9f9e8b3d09 -->
Non puoi implementare simultaneamente metodi specifici *e* generici con lo stesso nome in questo modo. Per esempio, se implementassi un `distance_from_origin` generale per tutti i tipi `T` e un `distance_from_origin` specifico per `f32`, il compilatore rifiuterà il tuo programma: Rust non sa quale implementazione usare quando chiami `Point<f32>::distance_from_origin`. Più in generale, Rust non ha meccanismi simili all'ereditarietà per specializzare i metodi come potresti trovare in un linguaggio orientato agli oggetti, con un'eccezione (metodi trait predefiniti) discussa nella prossima sezione.
<!-- END INTERVENTION -->

I parametri di tipo generico in una definizione di struct non sono sempre gli stessi di quelli che usi nelle firme dei metodi dello stesso struct. La Lista 10-11 usa i tipi generici `X1` e `Y1` per lo struct `Point` e `X2` e `Y2` per la firma del metodo `mixup` per rendere l'esempio più chiaro. Il metodo crea una nuova istanza di `Point` con il valore `x` dal `Point` `self` (di tipo `X1`) e il valore `y` dal `Point` passato come argomento (di tipo `Y2`).

<Listing number="10-11" file-name="src/main.rs" caption="Un metodo che usa tipi generici diversi dalla definizione del suo struct">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-11/src/main.rs}}
```

</Listing>

In `main`, abbiamo definito un `Point` che ha un `i32` per `x` (con valore `5`) e un `f64` per `y` (con valore `10.4`). La variabile `p2` è uno struct `Point` che ha una slice di stringa per `x` (con valore `"Hello"`) e un `char` per `y` (con valore `c`). Chiamare `mixup` su `p1` con l'argomento `p2` ci dà `p3`, che avrà un `i32` per `x` perché `x` proveniva da `p1`. La variabile `p3` avrà un `char` per `y` perché `y` proveniva da `p2`. La chiamata alla macro `println!` stamperà `p3.x = 5, p3.y = c`.

Lo scopo di questo esempio è dimostrare una situazione in cui alcuni parametri generici sono dichiarati con `impl` e alcuni sono dichiarati con la definizione del metodo. Qui, i parametri generici `X1` e `Y1` sono dichiarati dopo `impl` perché appartengono alla definizione dello struct. I parametri generici `X2` e `Y2` sono dichiarati dopo `fn mixup` perché sono rilevanti solo per il metodo.

### Prestazioni del codice che usa i generici {#performance-of-code-using-generics}

Potresti chiederti se c'è un costo in fase di esecuzione quando si usano parametri di tipo generico. La buona notizia è che l'uso dei tipi generici non renderà il tuo programma più lento di quanto sarebbe con tipi concreti.

Rust ottiene questo eseguendo la monomorfizzazione del codice che usa i generici in fase di compilazione. La _monomorfizzazione_ è il processo di trasformazione del codice generico in codice specifico riempiendo i tipi concreti che vengono usati quando compilato. In questo processo, il compilatore fa l'opposto dei passaggi che abbiamo usato per creare la funzione generica nella Lista 10-5: il compilatore guarda tutti i posti dove il codice generico è chiamato e genera codice per i tipi concreti con cui il codice generico è chiamato.

Diamo un'occhiata a come funziona questo usando l'enum generico `Option<T>` della libreria standard:

```rust
let integer = Some(5);
let float = Some(5.0);
```

Quando Rust compila questo codice, esegue la monomorfizzazione. Durante quel processo, il compilatore legge i valori che sono stati usati nelle istanze di `Option<T>` e identifica due tipi di `Option<T>`: uno è `i32` e l'altro è `f64`. Come tale, espande la definizione generica di `Option<T>` in due definizioni specializzate per `i32` e `f64`, sostituendo così la definizione generica con quelle specifiche.

La versione monomorfizzata del codice è simile alla seguente (il compilatore usa nomi diversi da quelli che stiamo usando qui per illustrazione):

<Listing file-name="src/main.rs">

```rust
enum Option_i32 {
    Some(i32),
    None,
}

enum Option_f64 {
    Some(f64),
    None,
}

fn main() {
    let integer = Option_i32::Some(5);
    let float = Option_f64::Some(5.0);
}
```

</Listing>

Il `Option<T>` generico è sostituito dalle definizioni specifiche create dal compilatore. Poiché Rust compila il codice generico in codice che specifica il tipo in ogni istanza, non paghiamo alcun costo in fase di esecuzione per l'uso dei generici. Quando il codice viene eseguito, si comporta proprio come avrebbe fatto se avessimo duplicato ogni definizione a mano. Il processo di monomorfizzazione rende i generici di Rust estremamente efficienti in fase di esecuzione.

{{#quiz ../quizzes/ch10-01-generics.toml}}
