## Funzioni e closure avanzate {#advanced-functions-and-closures}

Questa sezione esplora alcune funzionalità avanzate relative a funzioni e closure, inclusi i puntatori a funzione e la restituzione di closure.

### Puntatori a funzione {#function-pointers}

Abbiamo parlato di come passare le closure alle funzioni; puoi anche passare funzioni regolari alle funzioni! Questa tecnica è utile quando si desidera passare una funzione già definita invece di definirne una nuova. Le funzioni vengono convertite nel tipo `fn` (con la _f_ minuscola), da non confondere con il trait di closure `Fn`. Il tipo `fn` è chiamato _puntatore a funzione_. Passare funzioni tramite puntatori a funzione ti permetterà di usare le funzioni come argomenti per altre funzioni.

La sintassi per specificare che un parametro è un puntatore a funzione è simile a quella delle closure, come mostrato nella Lista 20-28, dove abbiamo definito una funzione `add_one` che aggiunge 1 al suo parametro. La funzione `do_twice` accetta due parametri: un puntatore a funzione a qualsiasi funzione che accetta un parametro `i32` e restituisce un `i32`, e un valore `i32`. La funzione `do_twice` chiama la funzione `f` due volte, passandole il valore `arg`, quindi somma i risultati delle due chiamate alla funzione. La funzione `main` chiama `do_twice` con gli argomenti `add_one` e `5`.

<Listing number="20-28" file-name="src/main.rs" caption="Utilizzo del tipo `fn` per accettare un puntatore a funzione come argomento">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-28/src/main.rs}}
```

</Listing>

Questo codice stampa `The answer is: 12`. Specifichiamo che il parametro `f` in `do_twice` è un `fn` che accetta un parametro di tipo `i32` e restituisce un `i32`. Possiamo quindi chiamare `f` nel corpo di `do_twice`. In `main`, possiamo passare il nome della funzione `add_one` come primo argomento a `do_twice`.

A differenza delle closure, `fn` è un tipo piuttosto che un trait, quindi specifichiamo `fn` come tipo del parametro direttamente, invece di dichiarare un parametro di tipo generico con uno dei trait `Fn` come vincolo di trait.

I puntatori a funzione implementano tutti e tre i trait di closure (`Fn`, `FnMut` e `FnOnce`), il che significa che puoi sempre passare un puntatore a funzione come argomento per una funzione che si aspetta una closure. È meglio scrivere funzioni utilizzando un tipo generico e uno dei trait di closure in modo che le tue funzioni possano accettare sia funzioni che closure.

Detto ciò, un esempio di dove vorresti accettare solo `fn` e non le closure è quando si interagisce con codice esterno che non ha closure: le funzioni C possono accettare funzioni come argomenti, ma C non ha closure.

Come esempio di dove potresti usare sia una closure definita in linea che una funzione con nome, diamo un'occhiata a un uso del metodo `map` fornito dal trait `Iterator` nella libreria standard. Per usare il metodo `map` per trasformare un vettore di numeri in un vettore di stringhe, potremmo usare una closure, come nella Lista 20-29.

<Listing number="20-29" caption="Utilizzo di una closure con il metodo `map` per convertire numeri in stringhe">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-29/src/main.rs:here}}
```

</Listing>

Oppure potremmo usare una funzione con nome come argomento per `map` invece della closure. La Lista 20-30 mostra come apparirebbe.

<Listing number="20-30" caption="Utilizzo della funzione `String::to_string` con il metodo `map` per convertire numeri in stringhe">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-30/src/main.rs:here}}
```

</Listing>

Nota che dobbiamo usare la sintassi completamente qualificata di cui abbiamo parlato nella sezione [“Trait avanzati”][advanced-traits]<!-- ignore --> perché ci sono più funzioni disponibili chiamate `to_string`.

Qui stiamo usando la funzione `to_string` definita nel trait `ToString`, che la libreria standard ha implementato per qualsiasi tipo che implementa `Display`.

Ricorda dalla sezione [“Valori enum”][enum-values]<!-- ignore --> nel Capitolo 6 che il nome di ogni variante enum che definiamo diventa anche una funzione di inizializzazione. Possiamo usare queste funzioni di inizializzazione come puntatori a funzione che implementano i trait di closure, il che significa che possiamo specificare le funzioni di inizializzazione come argomenti per metodi che accettano closure, come visto nella Lista 20-31.

<Listing number="20-31" caption="Utilizzo di un inizializzatore enum con il metodo `map` per creare un'istanza `Status` da numeri">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-31/src/main.rs:here}}
```

</Listing>

Qui creiamo istanze `Status::Value` usando ogni valore `u32` nell'intervallo su cui viene chiamato `map` utilizzando la funzione di inizializzazione di `Status::Value`. Alcune persone preferiscono questo stile e altre preferiscono usare le closure. Vengono compilati nello stesso codice, quindi usa lo stile che ti risulta più chiaro.

### Restituzione di closure {#returning-closures}

Le closure sono rappresentate da trait, il che significa che non puoi restituire le closure direttamente. Nella maggior parte dei casi in cui potresti voler restituire un trait, puoi invece usare il tipo concreto che implementa il trait come valore di ritorno della funzione. Tuttavia, di solito non puoi farlo con le closure perché non hanno un tipo concreto restituibile; non è consentito usare il puntatore a funzione `fn` come tipo di ritorno se la closure cattura qualsiasi valore dal suo ambito (scope), ad esempio.

Invece, userai normalmente la sintassi `impl Trait` di cui abbiamo parlato nel Capitolo 10. Puoi restituire qualsiasi tipo di funzione, usando `Fn`, `FnOnce` e `FnMut`. Ad esempio, il codice nella Lista 20-32 verrà compilato correttamente.

<Listing number="20-32" caption="Restituzione di una closure da una funzione utilizzando la sintassi `impl Trait`">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-32/src/lib.rs}}
```

</Listing>

Tuttavia, come abbiamo notato nella sezione [“Inferenza e annotazione dei tipi di closure”][closure-types]<!-- ignore --> nel Capitolo 13, ogni closure è anche un proprio tipo distinto. Se devi lavorare con più funzioni che hanno la stessa firma ma implementazioni diverse, dovrai usare un oggetto trait per loro. Considera cosa succede se scrivi codice come quello mostrato nella Lista 20-33.

<Listing file-name="src/main.rs" number="20-33" caption="Creating a `Vec<T>` di closure definite da funzioni che restituiscono tipi `impl Fn`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-33/src/main.rs}}
```

</Listing>

Qui abbiamo due funzioni, `returns_closure` e `returns_initialized_closure`, che restituiscono entrambe `impl Fn(i32) -> i32`. Nota che le closure che restituiscono sono diverse, anche se implementano lo stesso tipo. Se proviamo a compilare questo, Rust ci fa sapere che non funzionerà:

```text
{{#include ../listings/ch20-advanced-features/listing-20-33/output.txt}}
```

Il messaggio di errore ci dice che ogni volta che restituiamo un `impl Trait`, Rust crea un _tipo opaco_ unico, un tipo in cui non possiamo vedere i dettagli di ciò che Rust costruisce per noi, né possiamo indovinare il tipo che Rust genererà per noi da scrivere. Quindi, anche se queste funzioni restituiscono closure che implementano lo stesso trait, `Fn(i32) -> i32`, i tipi opachi che Rust genera per ciascuno sono distinti. (Questo è simile a come Rust produce diversi tipi concreti per blocchi async distinti anche quando hanno lo stesso tipo di output, come abbiamo visto in [“Il tipo `Pin` e il trait `Unpin`”][future-types]<!-- ignore --> nel Capitolo 17.) Abbiamo visto una soluzione a questo problema diverse volte ormai: possiamo usare un oggetto trait, come nella Lista 20-34.

<Listing number="20-34" caption="Creating a `Vec<T>` di closure definite da funzioni che restituiscono `Box<dyn Fn>` in modo che abbiano lo stesso tipo">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-34/src/main.rs:here}}
```

</Listing>

Questo codice verrà compilato correttamente. Per maggiori informazioni sugli oggetti trait, fai riferimento alla sezione [“Utilizzo degli oggetti trait per astrarre il comportamento condiviso”][trait-objects]<!-- ignore --> nel Capitolo 18.

Successivamente, diamo un'occhiata alle macro!

{{#quiz ../quizzes/ch19-05-advanced-functions-and-closures.toml}}

[advanced-traits]: ch20-02-advanced-traits.html#advanced-traits
[enum-values]: ch06-01-defining-an-enum.html#enum-values
[closure-types]: ch13-01-closures.html#closure-type-inference-and-annotation
[future-types]: ch17-03-more-futures.html
[trait-objects]: ch18-02-trait-objects.html
