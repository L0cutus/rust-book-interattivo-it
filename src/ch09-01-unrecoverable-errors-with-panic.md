## Errori irrecuperabili con `panic!` {#unrecoverable-errors-with-panic}

A volte le cose vanno storte nel tuo codice e non c'è nulla che tu possa fare al riguardo. In questi casi, Rust mette a disposizione la macro `panic!`. Ci sono due modi per causare un panic in pratica: eseguendo un'azione che provoca un panic nel nostro codice (come accedere a un array oltre il suo limite) oppure chiamando esplicitamente la macro `panic!`. In entrambi i casi, causiamo un panic nel nostro programma. Per impostazione predefinita, questi panic stampano un messaggio di errore, eseguono l'unwinding, puliscono lo stack e terminano. Tramite una variabile d'ambiente, puoi anche fare in modo che Rust visualizzi lo stack trace quando si verifica un panic, per rendere più facile rintracciare la fonte del panic.

> ### Unwinding dello Stack o Abort in Risposta a un Panic {#unwinding-the-stack-or-aborting-in-response-to-a-panic}
>
> Per impostazione predefinita, quando si verifica un panic, il programma inizia l'_unwinding_, il che significa che Rust risale lo stack e pulisce i dati da ogni funzione che incontra. Tuttavia, risalire e pulire è un lavoro oneroso. Rust quindi ti permette di scegliere l'alternativa dell'_abort_ immediato, che termina il programma senza pulizia.
>
> La memoria che il programma stava utilizzando dovrà quindi essere pulita dal sistema operativo. Se nel tuo progetto hai bisogno di rendere il binario risultante il più piccolo possibile, puoi passare dall'unwinding all'abort in caso di panic aggiungendo `panic = 'abort'` alle sezioni `[profile]` appropriate nel tuo file _Cargo.toml_. Ad esempio, se vuoi abortire in caso di panic in modalità release, aggiungi questo:
>
> ```toml
> [profile.release]
> panic = 'abort'
> ```

Proviamo a chiamare `panic!` in un programma semplice:

<Listing file-name="src/main.rs">

```rust,should_panic,panics
{{#rustdoc_include ../listings/ch09-error-handling/no-listing-01-panic/src/main.rs}}
```

</Listing>

Quando esegui il programma, vedrai qualcosa di simile a questo:

```console
{{#include ../listings/ch09-error-handling/no-listing-01-panic/output.txt}}
```

La chiamata a `panic!` causa il messaggio di errore contenuto nelle ultime due righe. La prima riga mostra il nostro messaggio di panic e il punto nel nostro codice sorgente dove il panic si è verificato: _src/main.rs:2:5_ indica che è la seconda riga, quinto carattere del nostro file _src/main.rs_.

In questo caso, la riga indicata fa parte del nostro codice e, se andiamo a quella riga, vediamo la chiamata alla macro `panic!`. In altri casi, la chiamata a `panic!` potrebbe trovarsi in codice che il nostro codice chiama, e il nome del file e il numero di riga riportati dal messaggio di errore saranno quelli del codice di qualcun altro dove la macro `panic!` viene chiamata, non la riga del nostro codice che ha portato alla chiamata di `panic!`.

<!-- Old headings. Do not remove or links may break. -->

<a id="using-a-panic-backtrace"></a>

Possiamo usare il backtrace delle funzioni da cui proviene la chiamata a `panic!` per capire quale parte del nostro codice sta causando il problema. Per capire come usare un backtrace di `panic!`, diamo un'occhiata a un altro esempio e vediamo com'è quando una chiamata a `panic!` proviene da una libreria a causa di un bug nel nostro codice, invece che dal nostro codice che chiama direttamente la macro. La Listing 9-1 contiene del codice che tenta di accedere a un indice in un vector oltre l'intervallo degli indici validi.

<Listing number="9-1" file-name="src/main.rs" caption="Tentativo di accedere a un elemento oltre la fine di un vector, che causerà una chiamata a `panic!`">

```rust,should_panic,panics
{{#rustdoc_include ../listings/ch09-error-handling/listing-09-01/src/main.rs}}
```

</Listing>

Qui, stiamo tentando di accedere al 100° elemento del nostro vector (che si trova all'indice 99 perché l'indicizzazione parte da zero), ma il vector ha solo tre elementi. In questa situazione, Rust andrà in panic. L'uso di `[]` dovrebbe restituire un elemento, ma se passi un indice non valido, non c'è alcun elemento che Rust potrebbe restituire qui che sarebbe corretto.

In C, tentare di leggere oltre la fine di una struttura dati è un comportamento indefinito. Potresti ottenere ciò che si trova nella posizione di memoria che corrisponderebbe a quell'elemento nella struttura dati, anche se la memoria non appartiene a quella struttura. Questo è chiamato _buffer overread_ e può portare a vulnerabilità di sicurezza se un attaccante è in grado di manipolare l'indice in modo tale da leggere dati che non dovrebbe essere autorizzato a leggere, che sono memorizzati dopo la struttura dati.

Per proteggere il tuo programma da questo tipo di vulnerabilità, se provi a leggere un elemento a un indice che non esiste, Rust interromperà l'esecuzione e rifiuterà di continuare. Proviamo e vediamo:

```console
{{#include ../listings/ch09-error-handling/listing-09-01/output.txt}}
```

Questo errore punta alla riga 4 del nostro _main.rs_ dove tentiamo di accedere all'indice 99 del vector in `v`.

La riga `note:` ci dice che possiamo impostare la variabile d'ambiente `RUST_BACKTRACE` per ottenere un backtrace di esattamente cosa è successo per causare l'errore. Un _backtrace_ è un elenco di tutte le funzioni che sono state chiamate per arrivare a questo punto. I backtrace in Rust funzionano come in altri linguaggi: la chiave per leggere il backtrace è iniziare dall'alto e leggere finché non vedi i file che hai scritto tu. Quello è il punto dove il problema ha avuto origine. Le righe sopra quel punto sono codice che il tuo codice ha chiamato; le righe sotto sono codice che ha chiamato il tuo codice. Queste righe prima e dopo potrebbero includere codice core di Rust, codice della libreria standard o crate che stai usando. Proviamo a ottenere un backtrace impostando la variabile d'ambiente `RUST_BACKTRACE` a qualsiasi valore diverso da `0`. La Listing 9-2 mostra un output simile a quello che vedrai.

<!-- manual-regeneration
cd listings/ch09-error-handling/listing-09-01
RUST_BACKTRACE=1 cargo run
copy the backtrace output below
check the backtrace number mentioned in the text below the listing
-->

<Listing number="9-2" caption="Il backtrace generato da una chiamata a `panic!` visualizzato quando la variabile d'ambiente `RUST_BACKTRACE` è impostata">

```console
$ RUST_BACKTRACE=1 cargo run
thread 'main' panicked at src/main.rs:4:6:
index out of bounds: the len is 3 but the index is 99
stack backtrace:
   0: rust_begin_unwind
             at /rustc/4d91de4e48198da2e33413efdcd9cd2cc0c46688/library/std/src/panicking.rs:692:5
   1: core::panicking::panic_fmt
             at /rustc/4d91de4e48198da2e33413efdcd9cd2cc0c46688/library/core/src/panicking.rs:75:14
   2: core::panicking::panic_bounds_check
             at /rustc/4d91de4e48198da2e33413efdcd9cd2cc0c46688/library/core/src/panicking.rs:273:5
   3: <usize as core::slice::index::SliceIndex<[T]>>::index
             at file:///home/.rustup/toolchains/1.85/lib/rustlib/src/rust/library/core/src/slice/index.rs:274:10
   4: core::slice::index::<impl core::ops::index::Index<I> for [T]>::index
             at file:///home/.rustup/toolchains/1.85/lib/rustlib/src/rust/library/core/src/slice/index.rs:16:9
   5: <alloc::vec::Vec<T,A> as core::ops::index::Index<I>>::index
             at file:///home/.rustup/toolchains/1.85/lib/rustlib/src/rust/library/alloc/src/vec/mod.rs:3361:9
   6: panic::main
             at ./src/main.rs:4:6
   7: core::ops::function::FnOnce::call_once
             at file:///home/.rustup/toolchains/1.85/lib/rustlib/src/rust/library/core/src/ops/function.rs:250:5
note: Some details are omitted, run with `RUST_BACKTRACE=full` for a verbose backtrace.
```

</Listing>

È un sacco di output! L'output esatto che vedi potrebbe essere diverso a seconda del tuo sistema operativo e della versione di Rust. Per ottenere backtrace con queste informazioni, i simboli di debug devono essere abilitati. I simboli di debug sono abilitati per impostazione predefinita quando si usa `cargo build` o `cargo run` senza il flag `--release`, come abbiamo fatto qui.

Nell'output della Listing 9-2, la riga 6 del backtrace punta alla riga nel nostro progetto che sta causando il problema: la riga 4 di _src/main.rs_. Se non vogliamo che il nostro programma vada in panic, dovremmo iniziare la nostra indagine nella posizione indicata dalla prima riga che menziona un file che abbiamo scritto noi. Nella Listing 9-1, dove abbiamo scritto deliberatamente codice che avrebbe causato un panic, il modo per correggere il panic è non richiedere un elemento oltre l'intervallo degli indici del vector. Quando il tuo codice andrà in panic in futuro, dovrai capire quale azione il codice sta eseguendo con quali valori per causare il panic e cosa il codice dovrebbe fare invece.

Torneremo su `panic!` e su quando dovremmo e non dovremmo usare `panic!` per gestire le condizioni di errore nella sezione [“To `panic!` or Not to
`panic!`”][to-panic-or-not-to-panic]<!-- ignore --> più avanti in questo capitolo. Successivamente, esamineremo come recuperare da un errore usando `Result`.

{{#quiz ../quizzes/ch09-01-panic.toml}}

[to-panic-or-not-to-panic]: ch09-03-to-panic-or-not-to-panic.html#to-panic-or-not-to-panic
