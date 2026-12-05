## Accettare gli argomenti della riga di comando {#accepting-command-line-arguments}

Creiamo un nuovo progetto con, come sempre, `cargo new`. Chiameremo il nostro progetto `minigrep` per distinguerlo dal tool `grep` che potresti già avere sul tuo sistema:

```console
$ cargo new minigrep
     Created binary (application) `minigrep` project
$ cd minigrep
```

Il primo compito è far sì che `minigrep` accetti i suoi due argomenti della riga di comando: il percorso del file e la stringa da cercare. Cioè, vogliamo poter eseguire il nostro programma con `cargo run`, due trattini per indicare che gli argomenti successivi sono destinati al nostro programma e non a `cargo`, una stringa da cercare e un percorso di un file in cui cercare, così:

```console
$ cargo run -- searchstring example-filename.txt
```

Al momento, il programma generato da `cargo new` non può elaborare gli argomenti che gli forniamo. Alcune librerie esistenti su [crates.io](https://crates.io/) possono aiutare a scrivere un programma che accetta argomenti della riga di comando, ma poiché stai appena imparando questo concetto, implementiamo questa funzionalità noi stessi.

### Leggere i valori degli argomenti {#reading-the-argument-values}

Per consentire a `minigrep` di leggere i valori degli argomenti della riga di comando che gli passiamo, avremo bisogno della funzione `std::env::args` fornita dalla libreria standard di Rust. Questa funzione restituisce un iteratore degli argomenti della riga di comando passati a `minigrep`. Tratteremo gli iteratori in dettaglio nel [Capitolo 13][ch13]<!-- ignore -->. Per ora, devi conoscere solo due dettagli sugli iteratori: gli iteratori producono una serie di valori e possiamo chiamare il metodo `collect` su un iteratore per trasformarlo in una collezione, come un vettore, che contiene tutti gli elementi prodotti dall'iteratore.

Il codice nella Lista 12-1 consente al tuo programma `minigrep` di leggere qualsiasi argomento della riga di comando passato ad esso e poi raccogliere i valori in un vettore.

<Listing number="12-1" file-name="src/main.rs" caption="Raccogliere gli argomenti della riga di comando in un vettore e stamparli">

```rust
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-01/src/main.rs}}
```

</Listing>

Per prima cosa, portiamo il modulo `std::env` nell'ambito (scope) con un'istruzione `use` in modo da poter usare la sua funzione `args`. Nota che la funzione `std::env::args` è annidata in due livelli di moduli. Come discusso nel [Capitolo 7][ch7-idiomatic-use]<!-- ignore -->, nei casi in cui la funzione desiderata è annidata in più di un modulo, abbiamo scelto di portare nell'ambito il modulo genitore piuttosto che la funzione. Facendo così, possiamo facilmente usare altre funzioni da `std::env`. È anche meno ambiguo rispetto all'aggiunta di `use std::env::args` e poi chiamare la funzione solo con `args`, perché `args` potrebbe facilmente essere scambiata per una funzione definita nel modulo corrente.

> ### La funzione `args` e Unicode non valido {#the-args-function-and-invalid-unicode}
>
> Nota che `std::env::args` andrà in panic se qualsiasi argomento contiene Unicode non valido. Se il tuo programma deve accettare argomenti contenenti Unicode non valido, usa invece `std::env::args_os`. Quella funzione restituisce un iteratore che produce valori `OsString` invece di valori `String`. Abbiamo scelto di usare `std::env::args` qui per semplicità perché i valori `OsString` differiscono per piattaforma e sono più complessi da gestire rispetto ai valori `String`.

Nella prima riga di `main`, chiamiamo `env::args` e usiamo immediatamente `collect` per trasformare l'iteratore in un vettore contenente tutti i valori prodotti dall'iteratore. Possiamo usare la funzione `collect` per creare molti tipi di collezioni, quindi annotiamo esplicitamente il tipo di `args` per specificare che vogliamo un vettore di stringhe. Sebbene tu abbia molto raramente bisogno di annotare i tipi in Rust, `collect` è una funzione per cui spesso è necessario annotare perché Rust non è in grado di inferire il tipo di collezione che desideri.

Infine, stampiamo il vettore usando la macro di debug. Proviamo prima a eseguire il codice senza argomenti e poi con due argomenti:

```console
{{#include ../listings/ch12-an-io-project/listing-12-01/output.txt}}
```

```console
{{#include ../listings/ch12-an-io-project/output-only-01-with-args/output.txt}}
```

Nota che il primo valore nel vettore è `"target/debug/minigrep"`, che è il nome del nostro binario. Questo corrisponde al comportamento della lista degli argomenti in C, consentendo ai programmi di usare il nome con cui sono stati invocati durante la loro esecuzione. Spesso è comodo avere accesso al nome del programma nel caso tu voglia stamparlo nei messaggi o cambiare il comportamento del programma in base all'alias della riga di comando usato per invocare il programma. Ma ai fini di questo capitolo, lo ignoreremo e salveremo solo i due argomenti di cui abbiamo bisogno.

### Salvare i valori degli argomenti in variabili {#saving-the-argument-values-in-variables}

Il programma è attualmente in grado di accedere ai valori specificati come argomenti della riga di comando. Ora dobbiamo salvare i valori dei due argomenti in variabili in modo da poter usare i valori nel resto del programma. Lo facciamo nella Lista 12-2.

<Listing number="12-2" file-name="src/main.rs" caption="Creare variabili per contenere l'argomento della query e l'argomento del percorso del file">

```rust,should_panic,noplayground
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-02/src/main.rs}}
```

</Listing>

Come abbiamo visto quando abbiamo stampato il vettore, il nome del programma occupa il primo valore nel vettore a `args[0]`, quindi iniziamo gli argomenti dall'indice 1. Il primo argomento che `minigrep` accetta è la stringa che stiamo cercando, quindi mettiamo un riferimento al primo argomento nella variabile `query`. Il secondo argomento sarà il percorso del file, quindi mettiamo un riferimento al secondo argomento nella variabile `file_path`.

Stampiamo temporaneamente i valori di queste variabili per dimostrare che il codice funziona come previsto. Eseguiamo di nuovo questo programma con gli argomenti `test` e `sample.txt`:

```console
{{#include ../listings/ch12-an-io-project/listing-12-02/output.txt}}
```

Ottimo, il programma funziona! I valori degli argomenti di cui abbiamo bisogno vengono salvati nelle variabili giuste. Più avanti aggiungeremo una gestione degli errori per affrontare alcune potenziali situazioni errate, come quando l'utente non fornisce argomenti; per ora, ignoreremo quella situazione e lavoreremo sull'aggiunta delle capacità di lettura dei file.

[ch13]: ch13-00-functional-features.html
[ch7-idiomatic-use]: ch07-04-bringing-paths-into-scope-with-the-use-keyword.html#creating-idiomatic-use-paths
