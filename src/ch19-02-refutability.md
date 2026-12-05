## Refutabilità: se un pattern potrebbe non corrispondere {#refutability-whether-a-pattern-might-fail-to-match}

I pattern si dividono in due forme: refutabili e irrefutabili. I pattern che corrispondono a qualsiasi valore possibile sono _irrefutabili_. Un esempio è `x` nell'istruzione `let x = 5;`, perché `x` corrisponde a qualsiasi cosa e quindi non può fallire la corrispondenza. I pattern che possono fallire la corrispondenza per alcuni valori possibili sono _refutabili_. Ecco alcuni esempi:

<!-- BEGIN INTERVENTION: 3c29eb2d-cbe9-4a2c-99b8-aa5c6467c8b4 -->
* Nell'espressione `if let Some(x) = a_value`, `Some(x)` è refutabile. Se il valore nella variabile `a_value` è `None` invece di `Some`, il pattern `Some(x)` non corrisponderà.
* Nell'espressione `if let &[x, ..] = a_slice`, `&[x, ..]` è refutabile. Se il valore nella variabile `a_slice` ha zero elementi, il pattern `&[x, ..]` non corrisponderà.
<!-- END INTERVENTION: 3c29eb2d-cbe9-4a2c-99b8-aa5c6467c8b4 -->

I parametri delle funzioni, le istruzioni `let` e i cicli `for` accettano solo pattern irrefutabili, perché il programma non può fare nulla di significativo quando i valori non corrispondono. Le espressioni `if let` e `while let` e l'istruzione `let...else` accettano sia pattern refutabili che irrefutabili, ma il compilatore avverte contro i pattern irrefutabili perché, per definizione, sono destinati a gestire possibili fallimenti: la funzionalità di una condizione risiede nella sua capacità di comportarsi diversamente a seconda del successo o del fallimento.

In generale, non dovresti preoccuparti troppo della distinzione tra pattern refutabili e irrefutabili; tuttavia, devi avere familiarità con il concetto di refutabilità per poter reagire quando lo incontri in un messaggio di errore. In quei casi, dovrai modificare o il pattern o la struttura con cui lo stai usando, a seconda del comportamento previsto del codice.

Diamo un'occhiata a un esempio di ciò che accade quando proviamo a usare un pattern refutabile dove Rust richiede un pattern irrefutabile e viceversa. La Listing 19-8 mostra un'istruzione `let`, ma per il pattern abbiamo specificato `Some(x)`, un pattern refutabile. Come potresti aspettarti, questo codice non verrà compilato.

<Listing number="19-8" caption="Tentativo di usare un pattern refutabile con `let`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-08/src/main.rs:here}}
```

</Listing>

Se `some_option_value` fosse un valore `None`, non corrisponderebbe al pattern `Some(x)`, il che significa che il pattern è refutabile. Tuttavia, l'istruzione `let` può accettare solo un pattern irrefutabile perché non c'è nulla di valido che il codice possa fare con un valore `None`. In fase di compilazione, Rust si lamenterà del fatto che abbiamo provato a usare un pattern refutabile dove è richiesto un pattern irrefutabile:

```console
{{#include ../listings/ch19-patterns-and-matching/listing-19-08/output.txt}}
```

Poiché non abbiamo coperto (e non potevamo coprire!) ogni valore valido con il pattern `Some(x)`, Rust produce giustamente un errore del compilatore.

Se abbiamo un pattern refutabile dove è necessario un pattern irrefutabile, possiamo correggerlo modificando il codice che usa il pattern: invece di usare `let`, possiamo usare `let...else`. In questo modo, se il pattern non corrisponde, il codice tra le parentesi graffe gestirà il valore. La Listing 19-9 mostra come correggere il codice della Listing 19-8.

<Listing number="19-9" caption="Uso di `let...else` e di un blocco con pattern refutabili invece di `let`">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-09/src/main.rs:here}}
```

</Listing>

Abbiamo dato al codice una via d'uscita! Questo codice è perfettamente valido, anche se significa che non possiamo usare un pattern irrefutabile senza ricevere un avvertimento. Se diamo a `let...else` un pattern che corrisponderà sempre, come `x`, come mostrato nella Listing 19-10, il compilatore emetterà un avvertimento.

<Listing number="19-10" caption="Tentativo di usare un pattern irrefutabile con `let...else`">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-10/src/main.rs:here}}
```

</Listing>

Rust si lamenta del fatto che non ha senso usare `let...else` con un pattern irrefutabile:

```console
{{#include ../listings/ch19-patterns-and-matching/listing-19-10/output.txt}}
```

Per questo motivo, i rami di `match` devono usare pattern refutabili, tranne per l'ultimo ramo, che dovrebbe corrispondere a tutti i valori rimanenti con un pattern irrefutabile. Rust ci permette di usare un pattern irrefutabile in un `match` con un solo ramo, ma questa sintassi non è particolarmente utile e potrebbe essere sostituita da un'istruzione `let` più semplice.

Ora che sai dove usare i pattern e qual è la differenza tra pattern refutabili e irrefutabili, passiamo a tutta la sintassi che possiamo usare per creare pattern.

{{#quiz ../quizzes/ch18-02-refutability.toml}}
