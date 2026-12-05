## Portare i percorsi nell'ambito (scope) con la parola chiave `use` {#bringing-paths-into-scope-with-the-use-keyword}

Scrivere per esteso i percorsi per chiamare le funzioni può risultare scomodo e ripetitivo. Nella Lista 7-7, indipendentemente dal fatto che avessimo scelto il percorso assoluto o relativo alla funzione `add_to_waitlist`, ogni volta che volevamo chiamare `add_to_waitlist` dovevamo specificare anche `front_of_house` e `hosting`. Fortunatamente, esiste un modo per semplificare questo processo: possiamo creare un'abbreviazione per un percorso con la parola chiave `use` una sola volta e poi usare il nome più breve ovunque nell'ambito.

Nella Lista 7-11, portiamo il modulo `crate::front_of_house::hosting` nell'ambito della funzione `eat_at_restaurant` in modo da dover specificare solo `hosting::add_to_waitlist` per chiamare la funzione `add_to_waitlist` in `eat_at_restaurant`.

<Listing number="7-11" file-name="src/lib.rs" caption="Portare un modulo nell'ambito con `use`">

```rust,noplayground,test_harness
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-11/src/lib.rs}}
```

</Listing>

Aggiungere `use` e un percorso in un ambito è simile alla creazione di un collegamento simbolico nel file system. Aggiungendo `use crate::front_of_house::hosting` nella radice della crate, `hosting` diventa ora un nome valido in quell'ambito, proprio come se il modulo `hosting` fosse stato definito nella radice della crate. Anche i percorsi portati nell'ambito con `use` rispettano le regole di privacy, come qualsiasi altro percorso.

Nota che `use` crea l'abbreviazione solo per l'ambito specifico in cui si trova la dichiarazione `use`. La Lista 7-12 sposta la funzione `eat_at_restaurant` in un nuovo modulo figlio chiamato `customer`, che si trova in un ambito diverso rispetto alla dichiarazione `use`, quindi il corpo della funzione non verrà compilato.

<Listing number="7-12" file-name="src/lib.rs" caption="Una dichiarazione `use` si applica solo all'ambito in cui si trova.">

```rust,noplayground,test_harness,does_not_compile,ignore
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-12/src/lib.rs}}
```

</Listing>

L'errore del compilatore mostra che l'abbreviazione non è più valida all'interno del modulo `customer`:

```console
{{#include ../listings/ch07-managing-growing-projects/listing-07-12/output.txt}}
```

Nota che c'è anche un avvertimento che indica che l'istruzione `use` non è più utilizzata nel suo ambito! Per risolvere questo problema, sposta l'istruzione `use` anche all'interno del modulo `customer`, oppure fai riferimento all'abbreviazione nel modulo genitore usando `super::hosting` all'interno del modulo figlio `customer`.

### Creare percorsi `use` idiomatici {#creating-idiomatic-use-paths}

Nella Lista 7-11, potresti esserti chiesto perché abbiamo specificato `use crate::front_of_house::hosting` e poi chiamato `hosting::add_to_waitlist` in `eat_at_restaurant`, invece di specificare il percorso `use` fino alla funzione `add_to_waitlist` per ottenere lo stesso risultato, come nella Lista 7-13.

<Listing number="7-13" file-name="src/lib.rs" caption="Portare la funzione `add_to_waitlist` nell'ambito con `use`, il che non è idiomatico">

```rust,noplayground,test_harness
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-13/src/lib.rs}}
```

</Listing>

Sebbene sia la Lista 7-11 che la Lista 7-13 svolgano lo stesso compito, la Lista 7-11 è il modo idiomatico per portare una funzione nell'ambito con `use`. Portare il modulo genitore della funzione nell'ambito con `use` significa che dobbiamo specificare il modulo genitore quando chiamiamo la funzione. Specificare il modulo genitore quando si chiama la funzione rende chiaro che la funzione non è definita localmente, minimizzando al contempo la ripetizione del percorso completo. Il codice nella Lista 7-13 non è chiaro su dove sia definito `add_to_waitlist`.

D'altra parte, quando si portano in ambito struct, enum e altri elementi con `use`, è idiomatico specificare il percorso completo. La Lista 7-14 mostra il modo idiomatico per portare la struct `HashMap` della libreria standard nell'ambito di una crate binaria.

<Listing number="7-14" file-name="src/main.rs" caption="Portare `HashMap` nell'ambito in modo idiomatico">

```rust
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-14/src/main.rs}}
```

</Listing>

Non c'è una ragione forte dietro questa idiomia: è semplicemente la convenzione che è emersa, e le persone si sono abituate a leggere e scrivere codice Rust in questo modo.

L'eccezione a questa idiomia è se stiamo portando in ambito due elementi con lo stesso nome tramite dichiarazioni `use`, perché Rust non lo consente. La Lista 7-15 mostra come portare in ambito due tipi `Result` che hanno lo stesso nome ma moduli genitori diversi, e come riferirsi a loro.

<Listing number="7-15" file-name="src/lib.rs" caption="Portare in ambito due tipi con lo stesso nome richiede l'uso dei loro moduli genitori.">

```rust,noplayground
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-15/src/lib.rs:here}}
```

</Listing>

Come puoi vedere, usare i moduli genitori distingue i due tipi `Result`. Se invece avessimo specificato `use std::fmt::Result` e `use std::io::Result`, avremmo due tipi `Result` nello stesso ambito, e Rust non saprebbe a quale dei due ci riferiamo quando usiamo `Result`.

### Fornire nuovi nomi con la parola chiave `as` {#providing-new-names-with-the-as-keyword}

C'è un'altra soluzione al problema di portare in ambito due tipi con lo stesso nome con `use`: dopo il percorso, possiamo specificare `as` e un nuovo nome locale, o _alias_, per il tipo. La Lista 7-16 mostra un altro modo per scrivere il codice della Lista 7-15 rinominando uno dei due tipi `Result` usando `as`.

<Listing number="7-16" file-name="src/lib.rs" caption="Rinominare un tipo quando viene portato in ambito con la parola chiave `as`">

```rust,noplayground
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-16/src/lib.rs:here}}
```

</Listing>

Nella seconda istruzione `use`, abbiamo scelto il nuovo nome `IoResult` per il tipo `std::io::Result`, che non entrerà in conflitto con il `Result` di `std::fmt` che abbiamo anche portato in ambito. La Lista 7-15 e la Lista 7-16 sono considerate idiomatiche, quindi la scelta spetta a te!

### Riesportare nomi con `pub use` {#re-exporting-names-with-pub-use}

Quando portiamo un nome in ambito con la parola chiave `use`, il nome è privato per l'ambito in cui l'abbiamo importato. Per consentire al codice esterno a quell'ambito di riferirsi a quel nome come se fosse stato definito in quell'ambito, possiamo combinare `pub` e `use`. Questa tecnica è chiamata _riesportazione_ perché portiamo un elemento in ambito ma rendiamo anche quell'elemento disponibile affinché altri possano portarlo nei loro ambiti.

La Lista 7-17 mostra il codice della Lista 7-11 con `use` nel modulo radice cambiato in `pub use`.

<Listing number="7-17" file-name="src/lib.rs" caption="Rendere un nome disponibile per qualsiasi codice da un nuovo ambito con `pub use`">

```rust,noplayground,test_harness
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-17/src/lib.rs}}
```

</Listing>

Prima di questa modifica, il codice esterno avrebbe dovuto chiamare la funzione `add_to_waitlist` usando il percorso `restaurant::front_of_house::hosting::add_to_waitlist()`, il che avrebbe anche richiesto che il modulo `front_of_house` fosse marcato come `pub`. Ora che questa `pub use` ha riesportato il modulo `hosting` dal modulo radice, il codice esterno può usare il percorso `restaurant::hosting::add_to_waitlist()` invece.

La riesportazione è utile quando la struttura interna del tuo codice è diversa da come i programmatori che chiamano il tuo codice penserebbero al dominio. Ad esempio, in questa metafora del ristorante, le persone che gestiscono il ristorante pensano in termini di "sala" e "cucina". Ma i clienti che visitano un ristorante probabilmente non penseranno alle parti del ristorante in questi termini. Con `pub use`, possiamo scrivere il nostro codice con una struttura ma esporne una diversa. Facendo ciò, rendiamo la nostra libreria ben organizzata sia per i programmatori che lavorano sulla libreria sia per i programmatori che la chiamano. Esamineremo un altro esempio di `pub use` e di come influisce sulla documentazione della tua crate in ["Esportare un'API pubblica conveniente"][ch14-pub-use]<!-- ignore --> nel Capitolo 14.

### Utilizzare pacchetti esterni {#using-external-packages}

Nel Capitolo 2, abbiamo programmato il gioco per indovinare il numero che usava un pacchetto esterno chiamato `rand` per ottenere numeri casuali. Per usare `rand` nel nostro progetto, abbiamo aggiunto questa riga a _Cargo.toml_:

<!-- When updating the version of `rand` used, also update the version of
`rand` used in these files so they all match:
* ch02-00-guessing-game-tutorial.md
* ch14-03-cargo-workspaces.md
-->

<Listing file-name="Cargo.toml">

```toml
{{#include ../listings/ch02-guessing-game-tutorial/listing-02-02/Cargo.toml:9:}}
```

</Listing>

Aggiungere `rand` come dipendenza in _Cargo.toml_ dice a Cargo di scaricare il pacchetto `rand` e le sue dipendenze da [crates.io](https://crates.io/) e rendere `rand` disponibile al nostro progetto.

Poi, per portare le definizioni di `rand` nell'ambito del nostro pacchetto, abbiamo aggiunto una riga `use` che inizia con il nome della crate, `rand`, e abbiamo elencato gli elementi che volevamo portare in ambito. Ricorda che in ["Generare un numero casuale"][rand]<!-- ignore --> nel Capitolo 2, abbiamo portato il trait `Rng` in ambito e chiamato la funzione `rand::thread_rng`:

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-03/src/main.rs:ch07-04}}
```

I membri della comunità Rust hanno reso disponibili molti pacchetti su [crates.io](https://crates.io/), e includerne uno nel tuo pacchetto comporta gli stessi passaggi: elencarli nel file _Cargo.toml_ del tuo pacchetto e usare `use` per portare gli elementi dalle loro crate in ambito.

Nota che anche la libreria standard `std` è una crate esterna al nostro pacchetto. Poiché la libreria standard viene distribuita con il linguaggio Rust, non dobbiamo modificare _Cargo.toml_ per includere `std`. Ma dobbiamo riferirci ad essa con `use` per portare gli elementi da lì nell'ambito del nostro pacchetto. Ad esempio, con `HashMap` useremmo questa riga:

```rust
use std::collections::HashMap;
```

Questo è un percorso assoluto che inizia con `std`, il nome della crate della libreria standard.

<!-- Old headings. Do not remove or links may break. -->

<a id="using-nested-paths-to-clean-up-large-use-lists"></a>

### Utilizzare percorsi annidati per ripulire le liste `use` {#using-nested-paths-to-clean-up-use-lists}

Se stiamo usando più elementi definiti nella stessa crate o nello stesso modulo, elencare ogni elemento su una riga separata può occupare molto spazio verticale nei nostri file. Ad esempio, queste due istruzioni `use` che avevamo nel gioco per indovinare il numero nella Lista 2-4 portano elementi da `std` in ambito:

<Listing file-name="src/main.rs">

```rust,ignore
{{#rustdoc_include ../listings/ch07-managing-growing-projects/no-listing-01-use-std-unnested/src/main.rs:here}}
```

</Listing>

Invece, possiamo usare percorsi annidati per portare gli stessi elementi in ambito in una sola riga. Lo facciamo specificando la parte comune del percorso, seguita da due punti, e poi parentesi graffe attorno a una lista delle parti dei percorsi che differiscono, come mostrato nella Lista 7-18.

<Listing number="7-18" file-name="src/main.rs" caption="Specificare un percorso annidato per portare in ambito più elementi con lo stesso prefisso">

```rust,ignore
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-18/src/main.rs:here}}
```

</Listing>

In programmi più grandi, portare in ambito molti elementi dalla stessa crate o modulo usando percorsi annidati può ridurre notevolmente il numero di separate istruzioni `use` necessarie!

Possiamo usare un percorso annidato a qualsiasi livello di un percorso, il che è utile quando si combinano due istruzioni `use` che condividono un sottopercorso. Ad esempio, la Lista 7-19 mostra due istruzioni `use`: una che porta `std::io` in ambito e una che porta `std::io::Write` in ambito.

<Listing number="7-19" file-name="src/lib.rs" caption="Due istruzioni `use` dove una è un sottopercorso dell'altra">

```rust,noplayground
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-19/src/lib.rs}}
```

</Listing>

La parte comune di questi due percorsi è `std::io`, ed è il primo percorso completo. Per unire questi due percorsi in una singola istruzione `use`, possiamo usare `self` nel percorso annidato, come mostrato nella Lista 7-20.

<Listing number="7-20" file-name="src/lib.rs" caption="Combinare i percorsi della Lista 7-19 in una singola istruzione `use`">

```rust,noplayground
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-20/src/lib.rs}}
```

</Listing>

Questa riga porta `std::io` e `std::io::Write` in ambito.

<!-- Old headings. Do not remove or links may break. -->

<a id="the-glob-operator"></a>

### Importare elementi con l'operatore glob {#importing-items-with-the-glob-operator}

Se vogliamo portare in ambito _tutti_ gli elementi pubblici definiti in un percorso, possiamo specificare quel percorso seguito dall'operatore glob `*`:

```rust
use std::collections::*;
```

Questa istruzione `use` porta tutti gli elementi pubblici definiti in `std::collections` nell'ambito corrente. Fai attenzione quando usi l'operatore glob! Glob può rendere più difficile capire quali nomi sono in ambito e dove è stato definito un nome usato nel tuo programma. Inoltre, se la dipendenza cambia le sue definizioni, anche ciò che hai importato cambia, il che può portare a errori del compilatore quando aggiorni la dipendenza se questa aggiunge una definizione con lo stesso nome di una tua definizione nello stesso ambito, ad esempio.

L'operatore glob è spesso usato durante i test per portare tutto ciò che è sotto test nel modulo `tests`; ne parleremo in ["Come scrivere test"][writing-tests]<!-- ignore --> nel Capitolo 11. L'operatore glob è anche talvolta usato come parte del pattern prelude: consulta la [documentazione della libreria standard](https://doc.rust-lang.org/std/prelude/index.html#other-preludes)<!-- ignore --> per maggiori informazioni su quel pattern.

{{#quiz ../quizzes/ch07-04-use.toml}}

[ch14-pub-use]: ch14-02-publishing-to-crates-io.html#exporting-a-convenient-public-api-with-pub-use
[rand]: ch02-00-guessing-game-tutorial.html#generating-a-random-number
[writing-tests]: ch11-01-writing-tests.html#how-to-write-tests
