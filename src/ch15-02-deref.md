<!-- Old headings. Do not remove or links may break. -->

<a id="treating-smart-pointers-like-regular-references-with-the-deref-trait"></a>
<a id="treating-smart-pointers-like-regular-references-with-deref"></a>

## Trattare gli smart pointer come riferimenti regolari {#treating-smart-pointers-like-regular-references}

Implementare il trait `Deref` ti permette di personalizzare il comportamento dell'_operatore di dereferenziazione_ `*` (da non confondere con l'operatore di moltiplicazione o glob). Implementando `Deref` in modo che uno smart pointer possa essere trattato come un riferimento regolare, puoi scrivere codice che opera sui riferimenti e usare quel codice anche con gli smart pointer.

Diamo prima un'occhiata a come funziona l'operatore di dereferenziazione con i riferimenti regolari. Poi, proveremo a definire un tipo personalizzato che si comporta come `Box<T>` e vedremo perché l'operatore di dereferenziazione non funziona come un riferimento sul nostro nuovo tipo. Esploreremo come l'implementazione del trait `Deref` rende possibile agli smart pointer di funzionare in modo simile ai riferimenti. Infine, esamineremo la funzione di deref coercion di Rust e come ci permette di lavorare sia con i riferimenti che con gli smart pointer.

<!-- Old headings. Do not remove or links may break. -->

<a id="following-the-pointer-to-the-value-with-the-dereference-operator"></a>
<a id="following-the-pointer-to-the-value"></a>

### Seguire il riferimento fino al valore {#following-the-reference-to-the-value}

Un riferimento regolare è un tipo di puntatore, e un modo per pensare a un puntatore è come una freccia verso un valore memorizzato altrove. Nella Listing 15-6, creiamo un riferimento a un valore `i32` e poi usiamo l'operatore di dereferenziazione per seguire il riferimento fino al valore.

<Listing number="15-6" file-name="src/main.rs" caption="Usare l'operatore di dereferenziazione per seguire un riferimento a un valore `i32`">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-06/src/main.rs}}
```

</Listing>

La variabile `x` contiene un valore `i32` pari a `5`. Impostiamo `y` uguale a un riferimento a `x`. Possiamo affermare che `x` è uguale a `5`. Tuttavia, se vogliamo fare un'affermazione sul valore in `y`, dobbiamo usare `*y` per seguire il riferimento fino al valore a cui punta (da cui, _dereferenziazione_) così che il compilatore possa confrontare il valore effettivo. Una volta dereferenziato `y`, abbiamo accesso al valore intero a cui `y` punta, che possiamo confrontare con `5`.

Se avessimo provato a scrivere `assert_eq!(5, y);` invece, avremmo ottenuto questo errore di compilazione:

```console
{{#include ../listings/ch15-smart-pointers/output-only-01-comparing-to-reference/output.txt}}
```

Confrontare un numero e un riferimento a un numero non è consentito perché sono tipi diversi. Dobbiamo usare l'operatore di dereferenziazione per seguire il riferimento fino al valore a cui punta.

### Usare `Box<T>` come un riferimento {#using-boxt-like-a-reference}

Possiamo riscrivere il codice nella Listing 15-6 per usare un `Box<T>` invece di un riferimento; l'operatore di dereferenziazione usato sul `Box<T>` nella Listing 15-7 funziona nello stesso modo dell'operatore di dereferenziazione usato sul riferimento nella Listing 15-6.

<Listing number="15-7" file-name="src/main.rs" caption="Using the dereference operator on a `Box<i32>`">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-07/src/main.rs}}
```

</Listing>

La differenza principale tra la Listing 15-7 e la Listing 15-6 è che qui impostiamo `y` come un'istanza di un box che punta a una copia del valore di `x` piuttosto che a un riferimento che punta al valore di `x`. Nell'ultima affermazione, possiamo usare l'operatore di dereferenziazione per seguire il puntatore del box nello stesso modo in cui abbiamo fatto quando `y` era un riferimento. Successivamente, esploreremo cosa c'è di speciale in `Box<T>` che ci permette di usare l'operatore di dereferenziazione definendo il nostro tipo di box.

### Definire il nostro smart pointer {#defining-our-own-smart-pointer}

Costruiamo un tipo wrapper simile al tipo `Box<T>` fornito dalla libreria standard per sperimentare come i tipi di smart pointer si comportano diversamente dai riferimenti per impostazione predefinita. Poi, vedremo come aggiungere la capacità di usare l'operatore di dereferenziazione.

> Nota: C'è una grande differenza tra il tipo `MyBox<T>` che stiamo per costruire e il vero `Box<T>`: la nostra versione non memorizzerà i suoi dati sull'heap. Ci stiamo concentrando su `Deref` in questo esempio, quindi dove i dati sono effettivamente memorizzati è meno importante del comportamento simile a un puntatore.

Il tipo `Box<T>` è infine definito come una tuple struct con un elemento, quindi la Listing 15-8 definisce un tipo `MyBox<T>` nello stesso modo. Definiremo anche una funzione `new` per corrispondere alla funzione `new` definita su `Box<T>`.

<Listing number="15-8" file-name="src/main.rs" caption="Defining a `MyBox<T>`">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-08/src/main.rs:here}}
```

</Listing>

Definiamo una struct chiamata `MyBox` e dichiariamo un parametro generico `T` perché vogliamo che il nostro tipo possa contenere valori di qualsiasi tipo. Il tipo `MyBox` è una tuple struct con un elemento di tipo `T`. La funzione `MyBox::new` accetta un parametro di tipo `T` e restituisce un'istanza di `MyBox` che contiene il valore passato.

Proviamo ad aggiungere la funzione `main` della Listing 15-7 alla Listing 15-8 e a modificarla per usare il tipo `MyBox<T>` che abbiamo definito invece di `Box<T>`. Il codice nella Listing 15-9 non verrà compilato, perché Rust non sa come dereferenziare `MyBox`.

<Listing number="15-9" file-name="src/main.rs" caption="Attempting to use `MyBox<T>` nello stesso modo in cui abbiamo usato i riferimenti e `Box<T>`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-09/src/main.rs:here}}
```

</Listing>

Ecco l'errore di compilazione risultante:

```console
{{#include ../listings/ch15-smart-pointers/listing-15-09/output.txt}}
```

Il nostro tipo `MyBox<T>` non può essere dereferenziato perché non abbiamo implementato questa capacità sul nostro tipo. Per abilitare la dereferenziazione con l'operatore `*`, implementiamo il trait `Deref`.

<!-- Old headings. Do not remove or links may break. -->

<a id="treating-a-type-like-a-reference-by-implementing-the-deref-trait"></a>

### Implementare il trait `Deref` {#implementing-the-deref-trait}

Come discusso in ["Implementare un trait su un tipo"][impl-trait]<!-- ignore --> nel Capitolo 10, per implementare un trait dobbiamo fornire le implementazioni per i metodi richiesti dal trait. Il trait `Deref`, fornito dalla libreria standard, richiede di implementare un metodo chiamato `deref` che prende in prestito `self` e restituisce un riferimento ai dati interni. La Listing 15-10 contiene un'implementazione di `Deref` da aggiungere alla definizione di `MyBox<T>`.

<Listing number="15-10" file-name="src/main.rs" caption="Implementing `Deref` on `MyBox<T>`">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-10/src/main.rs:here}}
```

</Listing>

La sintassi `type Target = T;` definisce un tipo associato per l'uso del trait `Deref`. I tipi associati sono un modo leggermente diverso di dichiarare un parametro generico, ma non devi preoccupartene per ora; li tratteremo più in dettaglio nel Capitolo 20.

Riempiamo il corpo del metodo `deref` con `&self.0` in modo che `deref` restituisca un riferimento al valore che vogliamo accedere con l'operatore `*`; ricorda da ["Creare tipi diversi con le tuple struct"][tuple-structs]<!-- ignore --> nel Capitolo 5 che `.0` accede al primo valore in una tuple struct. La funzione `main` nella Listing 15-9 che chiama `*` sul valore `MyBox<T>` ora compila, e le affermazioni passano!

Senza il trait `Deref`, il compilatore può dereferenziare solo i riferimenti `&`. Il metodo `deref` dà al compilatore la capacità di prendere un valore di qualsiasi tipo che implementa `Deref` e chiamare il metodo `deref` per ottenere un riferimento che sa come dereferenziare.

Quando abbiamo inserito `*y` nella Listing 15-9, dietro le quinte Rust ha effettivamente eseguito questo codice:

```rust,ignore
*(y.deref())
```

Rust sostituisce l'operatore `*` con una chiamata al metodo `deref` e poi una dereferenziazione semplice così che non dobbiamo pensare se dobbiamo o meno chiamare il metodo `deref`. Questa funzionalità di Rust ci permette di scrivere codice che funziona identicamente sia che abbiamo un riferimento regolare sia che abbiamo un tipo che implementa `Deref`.

La ragione per cui il metodo `deref` restituisce un riferimento a un valore, e che la dereferenziazione semplice fuori dalle parentesi in `*(y.deref())` è ancora necessaria, ha a che fare con il sistema di ownership. Se il metodo `deref` restituisse il valore direttamente invece di un riferimento al valore, il valore sarebbe spostato fuori da `self`. Non vogliamo prendere l'ownership del valore interno dentro `MyBox<T>` in questo caso o nella maggior parte dei casi in cui usiamo l'operatore di dereferenziazione.

Nota che l'operatore `*` è sostituito con una chiamata al metodo `deref` e poi una chiamata all'operatore `*` solo una volta, ogni volta che usiamo un `*` nel nostro codice. Poiché la sostituzione dell'operatore `*` non ricorre all'infinito, finiamo con dati di tipo `i32`, che corrisponde al `5` in `assert_eq!` nella Listing 15-9.

<!-- Old headings. Do not remove or links may break. -->

<a id="implicit-deref-coercions-with-functions-and-methods"></a>
<a id="using-deref-coercions-in-functions-and-methods"></a>

### Usare la deref coercion nelle funzioni e nei metodi {#using-deref-coercion-in-functions-and-methods}

La _deref coercion_ converte un riferimento a un tipo che implementa il trait `Deref` in un riferimento a un altro tipo. Ad esempio, la deref coercion può convertire `&String` in `&str` perché `String` implementa il trait `Deref` in modo tale da restituire `&str`. La deref coercion è una comodità che Rust esegue sugli argomenti delle funzioni e dei metodi, e funziona solo sui tipi che implementano il trait `Deref`. Avviene automaticamente quando passiamo un riferimento a un valore di un particolare tipo come argomento a una funzione o a un metodo che non corrisponde al tipo del parametro nella definizione della funzione o del metodo. Una sequenza di chiamate al metodo `deref` converte il tipo che abbiamo fornito nel tipo di cui il parametro ha bisogno.

La deref coercion è stata aggiunta a Rust affinché i programmatori che scrivono chiamate a funzioni e metodi non debbano aggiungere tante riferimenti e dereferenziazioni esplicite con `&` e `*`. La funzionalità di deref coercion ci permette anche di scrivere più codice che può funzionare sia per i riferimenti che per gli smart pointer.

Per vedere la deref coercion in azione, usiamo il tipo `MyBox<T>` che abbiamo definito nella Listing 15-8 così come l'implementazione di `Deref` che abbiamo aggiunto nella Listing 15-10. La Listing 15-11 mostra la definizione di una funzione che ha un parametro di tipo string slice.

<Listing number="15-11" file-name="src/main.rs" caption="Una funzione `hello` che ha il parametro `name` di tipo `&str`">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-11/src/main.rs:here}}
```

</Listing>

Possiamo chiamare la funzione `hello` con una string slice come argomento, ad esempio `hello("Rust");`. La deref coercion rende possibile chiamare `hello` con un riferimento a un valore di tipo `MyBox<String>`, come mostrato nella Listing 15-12.

<Listing number="15-12" file-name="src/main.rs" caption="Calling `hello` with a reference to a `MyBox<String>`, che funziona grazie alla deref coercion">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-12/src/main.rs:here}}
```

</Listing>

Qui stiamo chiamando la funzione `hello` con l'argomento `&m`, che è un riferimento a un valore `MyBox<String>`. Poiché abbiamo implementato il trait `Deref` su `MyBox<T>` nella Listing 15-10, Rust può trasformare `&MyBox<String>` in `&String` chiamando `deref`. La libreria standard fornisce un'implementazione di `Deref` su `String` che restituisce una string slice, e questo è nella documentazione API di `Deref`. Rust chiama `deref` di nuovo per trasformare `&String` in `&str`, che corrisponde alla definizione della funzione `hello`.

Se Rust non avesse implementato la deref coercion, dovremmo scrivere il codice nella Listing 15-13 invece del codice nella Listing 15-12 per chiamare `hello` con un valore di tipo `&MyBox<String>`.

<Listing number="15-13" file-name="src/main.rs" caption="Il codice che dovremmo scrivere se Rust non avesse la deref coercion">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-13/src/main.rs:here}}
```

</Listing>

Il `(*m)` dereferenzia il `MyBox<String>` in un `String`. Poi, il `&` e il `[..]` prendono una string slice del `String` che è uguale all'intera stringa per corrispondere alla firma di `hello`. Questo codice senza deref coercion è più difficile da leggere, scrivere e capire con tutti questi simboli coinvolti. La deref coercion permette a Rust di gestire queste conversioni per noi automaticamente.

Quando il trait `Deref` è definito per i tipi coinvolti, Rust analizzerà i tipi e userà `Deref::deref` tante volte quante necessario per ottenere un riferimento che corrisponda al tipo del parametro. Il numero di volte in cui `Deref::deref` deve essere inserito è risolto in fase di compilazione, quindi non c'è penalità in fase di esecuzione per sfruttare la deref coercion!

<!-- Old headings. Do not remove or links may break. -->

<a id="how-deref-coercion-interacts-with-mutability"></a>

### Gestire la deref coercion con riferimenti mutabili {#handling-deref-coercion-with-mutable-references}

Simile a come usi il trait `Deref` per sovrascrivere l'operatore `*` sui riferimenti immutabili, puoi usare il trait `DerefMut` per sovrascrivere l'operatore `*` sui riferimenti mutabili.

Rust esegue la deref coercion quando trova tipi e implementazioni di trait in tre casi:

1. Da `&T` a `&U` quando `T: Deref<Target=U>`
2. Da `&mut T` a `&mut U` quando `T: DerefMut<Target=U>`
3. Da `&mut T` a `&U` quando `T: Deref<Target=U>`

I primi due casi sono gli stessi tranne per il fatto che il secondo implementa la mutabilità. Il primo caso afferma che se hai un `&T`, e `T` implementa `Deref` per qualche tipo `U`, puoi ottenere un `&U` in modo trasparente. Il secondo caso afferma che la stessa deref coercion avviene per i riferimenti mutabili.

Il terzo caso è più complicato: Rust coercerà anche un riferimento mutabile in uno immutabile. Ma il contrario _non_ è possibile: i riferimenti immutabili non coeriranno mai in riferimenti mutabili. A causa delle regole di borrowing, se hai un riferimento mutabile, quel riferimento mutabile deve essere l'unico riferimento a quei dati (altrimenti, il programma non verrebbe compilato). Convertire un riferimento mutabile in un riferimento immutabile non infrangerà mai le regole di borrowing. Convertire un riferimento immutabile in un riferimento mutabile richiederebbe che il riferimento immutabile iniziale sia l'unico riferimento immutabile a quei dati, ma le regole di borrowing non lo garantiscono. Pertanto, Rust non può fare l'assunzione che convertire un riferimento immutabile in un riferimento mutabile sia possibile.

{{#quiz ../quizzes/ch15-02-deref.toml}}

[impl-trait]: ch10-02-traits.html#implementing-a-trait-on-a-type
[tuple-structs]: ch05-01-defining-structs.html#creating-different-types-with-tuple-structs
