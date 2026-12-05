# Programmare un gioco per indovinare un numero {#programming-a-guessing-game}

Tuffiamoci in Rust lavorando insieme su un progetto pratico! Questo capitolo ti introduce ad alcuni concetti comuni di Rust mostrandoti come usarli in un programma reale. Imparerai a conoscere `let`, `match`, metodi, funzioni associate, crate esterne e altro ancora! Nei capitoli successivi, esploreremo queste idee in modo più dettagliato. In questo capitolo, ti eserciterai solo sulle basi.

Implementeremo un classico problema di programmazione per principianti: un gioco per indovinare un numero. Ecco come funziona: il programma genererà un intero casuale tra 1 e 100. Quindi chiederà al giocatore di inserire un tentativo. Dopo l'inserimento di un tentativo, il programma indicherà se il tentativo è troppo basso o troppo alto. Se il tentativo è corretto, il gioco stamperà un messaggio di congratulazioni e uscirà.

> **Nota:** non ci sono quiz in questo capitolo, poiché è destinato solo a darti un'idea del linguaggio.

## Configurare un nuovo progetto {#setting-up-a-new-project}

Per configurare un nuovo progetto, vai nella directory _projects_ che hai creato nel Capitolo 1 e crea un nuovo progetto usando Cargo, così:

```console
$ cargo new guessing_game
$ cd guessing_game
```

Il primo comando, `cargo new`, accetta il nome del progetto (`guessing_game`) come primo argomento. Il secondo comando cambia nella directory del nuovo progetto.

Dai un'occhiata al file _Cargo.toml_ generato:

<!-- manual-regeneration
cd listings/ch02-guessing-game-tutorial
rm -rf no-listing-01-cargo-new
cargo new no-listing-01-cargo-new --name guessing_game
cd no-listing-01-cargo-new
cargo run > output.txt 2>&1
cd ../../..
-->

<span class="filename">Nome file: Cargo.toml</span>

```toml
{{#include ../listings/ch02-guessing-game-tutorial/no-listing-01-cargo-new/Cargo.toml}}
```

Come hai visto nel Capitolo 1, `cargo new` genera un programma "Hello, world!" per te. Dai un'occhiata al file _src/main.rs_:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/no-listing-01-cargo-new/src/main.rs}}
```

Ora compiliamo questo programma "Hello, world!" ed eseguiamolo nello stesso passaggio usando il comando `cargo run`:

```console
{{#include ../listings/ch02-guessing-game-tutorial/no-listing-01-cargo-new/output.txt}}
```

Il comando `run` è utile quando devi iterare rapidamente su un progetto, come faremo in questo gioco, testando rapidamente ogni iterazione prima di passare alla successiva.

Riapri il file _src/main.rs_. Scriverai tutto il codice in questo file.

## Elaborare un tentativo {#processing-a-guess}

La prima parte del programma del gioco per indovinare il numero richiederà l'input dell'utente, elaborerà quell'input e verificherà che l'input sia nella forma prevista. Per iniziare, consentiremo al giocatore di inserire un tentativo. Inserisci il codice nell'Elenco 2-1 in _src/main.rs_.

<Listing number="2-1" file-name="src/main.rs" caption="Codice che ottiene un tentativo dall'utente e lo stampa">

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-01/src/main.rs:all}}
```

</Listing>

Questo codice contiene molte informazioni, quindi esaminiamolo riga per riga. Per ottenere l'input dell'utente e poi stampare il risultato come output, dobbiamo portare la libreria di input/output `io` nell'ambito (scope). La libreria `io` proviene dalla libreria standard, nota come `std`:

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-01/src/main.rs:io}}
```

Per impostazione predefinita, Rust ha un insieme di elementi definiti nella libreria standard che porta nell'ambito di ogni programma. Questo insieme è chiamato _prelude_, e puoi vedere tutto ciò che contiene [nella documentazione della libreria standard][prelude].

Se un tipo che vuoi usare non è nel prelude, devi portare quel tipo nell'ambito esplicitamente con un'istruzione `use`. L'utilizzo della libreria `std::io` ti fornisce una serie di funzionalità utili, inclusa la capacità di accettare l'input dell'utente.

Come hai visto nel Capitolo 1, la funzione `main` è il punto di ingresso nel programma:

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-01/src/main.rs:main}}
```

La sintassi `fn` dichiara una nuova funzione; le parentesi, `()`, indicano che non ci sono parametri; e la graffa aperta, `{`, inizia il corpo della funzione.

Come hai anche imparato nel Capitolo 1, `println!` è una macro che stampa una stringa sullo schermo:

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-01/src/main.rs:print}}
```

Questo codice sta stampando un prompt che indica qual è il gioco e richiede l'input dell'utente.

### Memorizzare valori con le variabili {#storing-values-with-variables}

Successivamente, creeremo una _variabile_ per memorizzare l'input dell'utente, così:

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-01/src/main.rs:string}}
```

Ora il programma sta diventando interessante! C'è molto in questa piccola riga. Usiamo l'istruzione `let` per creare la variabile. Ecco un altro esempio:

```rust,ignore
let apples = 5;
```

Questa riga crea una nuova variabile chiamata `apples` e la associa al valore `5`. In Rust, le variabili sono immutabili per impostazione predefinita, il che significa che una volta dato un valore alla variabile, il valore non cambierà. Discuteremo questo concetto in dettaglio nella sezione ["Variabili e mutabilità"][variables-and-mutability]<!-- ignore --> nel Capitolo 3. Per rendere una variabile mutabile, aggiungiamo `mut` prima del nome della variabile:

```rust,ignore
let apples = 5; // immutable
let mut bananas = 5; // mutable
```

> Nota: La sintassi `//` inizia un commento che continua fino alla fine della riga. Rust ignora tutto ciò che è nei commenti. Discuteremo i commenti in modo più dettagliato nel [Capitolo 3][comments]<!-- ignore -->.

Tornando al programma del gioco per indovinare il numero, ora sai che `let mut guess` introdurrà una variabile mutabile chiamata `guess`. Il segno di uguale (`=`) dice a Rust che vogliamo associare qualcosa alla variabile ora. Alla destra del segno di uguale c'è il valore a cui `guess` è associato, che è il risultato della chiamata a `String::new`, una funzione che restituisce una nuova istanza di una `String`. [`String`][string]<!-- ignore --> è un tipo di stringa fornito dalla libreria standard che è un testo UTF-8 codificabile e espandibile.

La sintassi `::` nella riga `::new` indica che `new` è una funzione associata del tipo `String`. Una _funzione associata_ è una funzione implementata su un tipo, in questo caso `String`. Questa funzione `new` crea una nuova stringa vuota. Troverai una funzione `new` su molti tipi perché è un nome comune per una funzione che crea un nuovo valore di qualche tipo.

Nel complesso, la riga `let mut guess = String::new();` ha creato una variabile mutabile che è attualmente associata a una nuova istanza vuota di una `String`. Uff!

### Ricevere l'input dell'utente {#receiving-user-input}

Ricorda che abbiamo incluso la funzionalità di input/output dalla libreria standard con `use std::io;` nella prima riga del programma. Ora chiameremo la funzione `stdin` dal modulo `io`, che ci permetterà di gestire l'input dell'utente:

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-01/src/main.rs:read}}
```

Se non avessimo importato il modulo `io` con `use std::io;` all'inizio del programma, potremmo comunque usare la funzione scrivendo questa chiamata di funzione come `std::io::stdin`. La funzione `stdin` restituisce un'istanza di [`std::io::Stdin`][iostdin]<!-- ignore -->, che è un tipo che rappresenta un handle per l'input standard del tuo terminale.

Successivamente, la riga `.read_line(&mut guess)` chiama il metodo [`read_line`][read_line]<!-- ignore --> sull'handle dell'input standard per ottenere l'input dall'utente. Passiamo anche `&mut guess` come argomento a `read_line` per dirgli in quale stringa memorizzare l'input dell'utente. Il compito completo di `read_line` è prendere tutto ciò che l'utente digita nell'input standard e aggiungerlo a una stringa (senza sovrascriverne il contenuto), quindi passiamo quella stringa come argomento. L'argomento stringa deve essere mutabile affinché il metodo possa modificare il contenuto della stringa.

Il `&` indica che questo argomento è un _riferimento_, che ti dà un modo per far accedere più parti del tuo codice a un pezzo di dati senza dover copiare quei dati in memoria più volte. I riferimenti sono una funzionalità complessa, e uno dei principali vantaggi di Rust è quanto sia sicuro e facile usare i riferimenti. Non hai bisogno di conoscere molti di quei dettagli per finire questo programma. Per ora, tutto ciò che devi sapere è che, come le variabili, i riferimenti sono immutabili per impostazione predefinita. Pertanto, devi scrivere `&mut guess` invece di `&guess` per renderlo mutabile. (Il Capitolo 4 spiegherà i riferimenti più approfonditamente.)

<!-- Vecchie intestazioni. Non rimuovere o i link potrebbero rompersi. -->

<a id="handling-potential-failure-with-the-result-type"></a>

### Gestire i potenziali fallimenti con `Result` {#handling-potential-failure-with-result}

Stiamo ancora lavorando su questa riga di codice. Stiamo ora discutendo una terza riga di testo, ma nota che fa ancora parte di una singola riga logica di codice. La parte successiva è questo metodo:

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-01/src/main.rs:expect}}
```

Avremmo potuto scrivere questo codice così:

```rust,ignore
io::stdin().read_line(&mut guess).expect("Failed to read line");
```

Tuttavia, una riga lunga è difficile da leggere, quindi è meglio dividerla. È spesso saggio introdurre un a capo e altro spazio bianco per aiutare a spezzare le righe lunghe quando si chiama un metodo con la sintassi `.method_name()`. Ora discutiamo cosa fa questa riga.

Come menzionato in precedenza, `read_line` mette tutto ciò che l'utente inserisce nella stringa che gli passiamo, ma restituisce anche un valore `Result`. [`Result`][result]<!-- ignore --> è un'_enumerazione_ [enums]<!-- ignore -->, spesso chiamata _enum_, che è un tipo che può essere in uno di più stati possibili. Chiamiamo ogni stato possibile una _variante_.

Il [Capitolo 6][enums]<!-- ignore --> tratterà le enum in modo più dettagliato. Lo scopo di questi tipi `Result` è codificare le informazioni sulla gestione degli errori.

Le varianti di `Result` sono `Ok` e `Err`. La variante `Ok` indica che l'operazione ha avuto successo e contiene il valore generato con successo. La variante `Err` significa che l'operazione è fallita e contiene informazioni su come o perché l'operazione è fallita.

I valori del tipo `Result`, come i valori di qualsiasi tipo, hanno metodi definiti su di essi. Un'istanza di `Result` ha un [metodo `expect`][expect]<!-- ignore --> che puoi chiamare. Se questa istanza di `Result` è un valore `Err`, `expect` causerà il crash del programma e visualizzerà il messaggio che hai passato come argomento a `expect`. Se il metodo `read_line` restituisce un `Err`, sarebbe probabilmente il risultato di un errore proveniente dal sistema operativo sottostante. Se questa istanza di `Result` è un valore `Ok`, `expect` prenderà il valore restituito che `Ok` sta tenendo e restituirà solo quel valore a te in modo che tu possa usarlo. In questo caso, quel valore è il numero di byte nell'input dell'utente.

Se non chiami `expect`, il programma verrà compilato, ma riceverai un avvertimento:

```console
{{#include ../listings/ch02-guessing-game-tutorial/no-listing-02-without-expect/output.txt}}
```

Rust avverte che non hai usato il valore `Result` restituito da `read_line`, indicando che il programma non ha gestito un possibile errore.

Il modo giusto per sopprimere l'avvertimento è scrivere effettivamente codice di gestione degli errori, ma nel nostro caso vogliamo solo far crashare questo programma quando si verifica un problema, quindi possiamo usare `expect`. Imparerai a recuperare dagli errori nel [Capitolo 9][recover]<!-- ignore -->.

### Stampare valori con i segnaposto di `println!` {#printing-values-with-println-placeholders}

A parte la graffa di chiusura, c'è solo un'altra riga da discutere nel codice finora:

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-01/src/main.rs:print_guess}}
```

Questa riga stampa la stringa che ora contiene l'input dell'utente. L'insieme di graffe `{}` è un segnaposto: pensa a `{}` come a piccole chele di granchio che tengono un valore in posizione. Quando si stampa il valore di una variabile, il nome della variabile può andare dentro le graffe. Quando si stampa il risultato della valutazione di un'espressione, metti graffe vuote nella stringa di formato, poi segui la stringa di formato con un elenco separato da virgole di espressioni da stampare in ogni segnaposto di graffa vuota nello stesso ordine. Stampare una variabile e il risultato di un'espressione in una singola chiamata a `println!` apparirebbe così:

```rust
let x = 5;
let y = 10;

println!("x = {x} and y + 2 = {}", y + 2);
```

Questo codice stamperebbe `x = 5 and y + 2 = 12`.

### Testare la prima parte {#testing-the-first-part}

Testiamo la prima parte del gioco per indovinare il numero. Eseguiamolo usando `cargo run`:

<!-- manual-regeneration
cd listings/ch02-guessing-game-tutorial/listing-02-01/
cargo clean
cargo run
input 6 -->

```console
$ cargo run
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 6.44s
     Running `target/debug/guessing_game`
Guess the number!
Please input your guess.
6
You guessed: 6
```

A questo punto, la prima parte del gioco è fatta: stiamo ottenendo l'input dalla tastiera e poi lo stampiamo.

## Generare un numero segreto {#generating-a-secret-number}

Successivamente, dobbiamo generare un numero segreto che l'utente cercherà di indovinare. Il numero segreto dovrebbe essere diverso ogni volta in modo che il gioco sia divertente da giocare più di una volta. Useremo un numero casuale tra 1 e 100 in modo che il gioco non sia troppo difficile. Rust non include ancora la funzionalità di numeri casuali nella sua libreria standard. Tuttavia, il team di Rust fornisce una [`rand` crate][randcrate] con tale funzionalità.

<!-- Vecchie intestazioni. Non rimuovere o i link potrebbero rompersi. -->
<a id="using-a-crate-to-get-more-functionality"></a>

### Aumentare la funzionalità con una crate {#increasing-functionality-with-a-crate}

Ricorda che una crate è una raccolta di file di codice sorgente Rust. Il progetto che stiamo costruendo è una crate binaria, che è un eseguibile. La crate `rand` è una crate libreria, che contiene codice destinato a essere usato in altri programmi e non può essere eseguito da solo.

Il coordinamento di Cargo delle crate esterne è dove Cargo brilla davvero. Prima di poter scrivere codice che usa `rand`, dobbiamo modificare il file _Cargo.toml_ per includere la crate `rand` come dipendenza. Apri quel file ora e aggiungi la seguente riga in fondo, sotto l'intestazione della sezione `[dependencies]` che Cargo ha creato per te. Assicurati di specificare `rand` esattamente come abbiamo fatto qui, con questo numero di versione, o gli esempi di codice in questo tutorial potrebbero non funzionare:

<!-- Quando aggiorni la versione di `rand` usata, aggiorna anche la versione di
`rand` usata in questi file in modo che corrispondano tutti:
* ch07-04-bringing-paths-into-scope-with-the-use-keyword.md
* ch14-03-cargo-workspaces.md
-->

<span class="filename">Nome file: Cargo.toml</span>

```toml
{{#include ../listings/ch02-guessing-game-tutorial/listing-02-02/Cargo.toml:8:}}
```

Nel file _Cargo.toml_, tutto ciò che segue un'intestazione fa parte di quella sezione che continua fino a quando non inizia un'altra sezione. In `[dependencies]`, dici a Cargo quali crate esterne il tuo progetto richiede e quali versioni di quelle crate richiedi. In questo caso, specifichiamo la crate `rand` con il specificatore di versione semantica `0.8.5`. Cargo comprende il [Versionamento Semantico][semver]<!-- ignore --> (a volte chiamato _SemVer_), che è uno standard per scrivere numeri di versione. Il specificatore `0.8.5` è in realtà una scorciatoia per `^0.8.5`, che significa qualsiasi versione che sia almeno 0.8.5 ma inferiore a 0.9.0.

Cargo considera queste versioni come aventi API pubbliche compatibili con la versione 0.8.5, e questa specifica assicura che otterrai l'ultima release di patch che compilerà ancora con il codice in questo capitolo. Qualsiasi versione 0.9.0 o superiore non è garantita che abbia la stessa API di quella usata negli esempi seguenti.

Ora, senza cambiare nessuno dei codici, compiliamo il progetto, come mostrato nell'Elenco 2-2.

<!-- manual-regeneration
cd listings/ch02-guessing-game-tutorial/listing-02-02/
rm Cargo.lock
cargo clean
cargo build -->

<Listing number="2-2" caption="L'output dell'esecuzione di `cargo build` dopo aver aggiunto la crate `rand` come dipendenza">

```console
$ cargo build
  Updating crates.io index
   Locking 15 packages to latest Rust 1.85.0 compatible versions
    Adding rand v0.8.5 (available: v0.9.0)
 Compiling proc-macro2 v1.0.93
 Compiling unicode-ident v1.0.17
 Compiling libc v0.2.170
 Compiling cfg-if v1.0.0
 Compiling byteorder v1.5.0
 Compiling getrandom v0.2.15
 Compiling rand_core v0.6.4
 Compiling quote v1.0.38
 Compiling syn v2.0.98
 Compiling zerocopy-derive v0.7.35
 Compiling zerocopy v0.7.35
 Compiling ppv-lite86 v0.2.20
 Compiling rand_chacha v0.3.1
 Compiling rand v0.8.5
 Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
  Finished `dev` profile [unoptimized + debuginfo] target(s) in 2.48s
```

</Listing>

Potresti vedere numeri di versione diversi (ma saranno tutti compatibili con il codice, grazie a SemVer!) e righe diverse (a seconda del sistema operativo), e le righe potrebbero essere in un ordine diverso.

Quando includiamo una dipendenza esterna, Cargo recupera le ultime versioni di tutto ciò di cui quella dipendenza ha bisogno dal _registry_, che è una copia dei dati da [Crates.io][cratesio]. Crates.io è dove le persone nell'ecosistema Rust pubblicano i loro progetti Rust open source per l'uso da parte di altri.

Dopo aver aggiornato il registry, Cargo controlla la sezione `[dependencies]` e scarica qualsiasi crate elencata che non è già stata scaricata. In questo caso, sebbene abbiamo elencato solo `rand` come dipendenza, Cargo ha anche scaricato altre crate da cui `rand` dipende per funzionare. Dopo aver scaricato le crate, Rust le compila e poi compila il progetto con le dipendenze disponibili.

Se esegui immediatamente `cargo build` di nuovo senza apportare modifiche, non otterrai alcun output oltre alla riga `Finished`. Cargo sa di aver già scaricato e compilato le dipendenze, e non hai cambiato nulla su di esse nel tuo file _Cargo.toml_. Cargo sa anche che non hai cambiato nulla sul tuo codice, quindi non ricompila nemmeno quello. Non avendo nulla da fare, esce semplicemente.

Se apri il file _src/main.rs_, apporta una modifica banale, poi salvalo e compila di nuovo, vedrai solo due righe di output:

<!-- manual-regeneration
cd listings/ch02-guessing-game-tutorial/listing-02-02/
touch src/main.rs
cargo build -->

```console
$ cargo build
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.13s
```

Queste righe mostrano che Cargo aggiorna la build solo con la tua piccola modifica al file _src/main.rs_. Le tue dipendenze non sono cambiate, quindi Cargo sa di poter riutilizzare ciò che ha già scaricato e compilato per esse.

<!-- Vecchie intestazioni. Non rimuovere o i link potrebbero rompersi. -->
<a id="ensuring-reproducible-builds-with-the-cargo-lock-file"></a>

#### Assicurare build riproducibili {#ensuring-reproducible-builds}

Cargo ha un meccanismo che assicura che tu possa ricostruire lo stesso artefatto ogni volta che tu o chiunque altro compila il tuo codice: Cargo userà solo le versioni delle dipendenze che hai specificato finché non indichi altrimenti. Ad esempio, diciamo che la prossima settimana esce la versione 0.8.6 della crate `rand`, e che quella versione contiene un importante bug fix, ma contiene anche una regressione che romperà il tuo codice. Per gestire questo, Rust crea il file _Cargo.lock_ la prima volta che esegui `cargo build`, quindi ora lo abbiamo nella directory _guessing_game_.

Quando compili un progetto per la prima volta, Cargo individua tutte le versioni delle dipendenze che soddisfano i criteri e poi le scrive nel file _Cargo.lock_. Quando compili il tuo progetto in futuro, Cargo vedrà che il file _Cargo.lock_ esiste e userà le versioni specificate lì invece di fare tutto il lavoro di individuare di nuovo le versioni. Questo ti permette di avere una build riproducibile automaticamente. In altre parole, il tuo progetto rimarrà alla 0.8.5 finché non eseguirai esplicitamente un upgrade, grazie al file _Cargo.lock_. Poiché il file _Cargo.lock_ è importante per le build riproducibili, viene spesso controllato nel controllo di versione insieme al resto del codice nel tuo progetto.

#### Aggiornare una crate per ottenere una nuova versione {#updating-a-crate-to-get-a-new-version}

Quando _vuoi_ aggiornare una crate, Cargo fornisce il comando `update`, che ignorerà il file _Cargo.lock_ e individuerà tutte le ultime versioni che soddisfano le tue specifiche in _Cargo.toml_. Cargo scriverà poi quelle versioni nel file _Cargo.lock_. Altrimenti, per impostazione predefinita, Cargo cercherà solo versioni maggiori di 0.8.5 e inferiori a 0.9.0. Se la crate `rand` ha rilasciato le due nuove versioni 0.8.6 e 0.999.0, vedresti quanto segue se eseguissi `cargo update`:

<!-- manual-regeneration
cd listings/ch02-guessing-game-tutorial/listing-02-02/
cargo update
assumendo che ci sia una nuova versione 0.8.x di rand; altrimenti usa un altro update
come guida per creare l'output ipotetico mostrato qui -->

```console
$ cargo update
    Updating crates.io index
     Locking 1 package to latest Rust 1.85.0 compatible version
    Updating rand v0.8.5 -> v0.8.6 (available: v0.999.0)
```

Cargo ignora la release 0.999.0. A questo punto, noteresti anche un cambiamento nel tuo file _Cargo.lock_ che nota che la versione della crate `rand` che stai ora usando è 0.8.6. Per usare `rand` versione 0.999.0 o qualsiasi versione nella serie 0.999._x_, dovresti aggiornare il file _Cargo.toml_ per farlo apparire così invece (non fare effettivamente questa modifica perché gli esempi seguenti assumono che tu stia usando `rand` 0.8):

```toml
[dependencies]
rand = "0.999.0"
```

La prossima volta che esegui `cargo build`, Cargo aggiornerà il registry delle crate disponibili e rivaluterà i tuoi requisiti `rand` secondo la nuova versione che hai specificato.

C'è molto altro da dire su [Cargo][doccargo]<!-- ignore --> e [il suo ecosistema][doccratesio]<!-- ignore -->, che discuteremo nel Capitolo 14, ma per ora, è tutto ciò che devi sapere. Cargo rende molto facile riutilizzare le librerie, quindi i Rustacean sono in grado di scrivere progetti più piccoli assemblati da un numero di pacchetti.

### Generare un numero casuale {#generating-a-random-number}

Iniziamo a usare `rand` per generare un numero da indovinare. Il passo successivo è aggiornare _src/main.rs_, come mostrato nell'Elenco 2-3.

<Listing number="2-3" file-name="src/main.rs" caption="Aggiunta di codice per generare un numero casuale">

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-03/src/main.rs:all}}
```

</Listing>

Prima, aggiungiamo la riga `use rand::Rng;`. Il trait `Rng` definisce i metodi che i generatori di numeri casuali implementano, e questo trait deve essere nell'ambito affinché possiamo usare quei metodi. Il Capitolo 10 tratterà i trait in dettaglio.

Successivamente, stiamo aggiungendo due righe nel mezzo. Nella prima riga, chiamiamo la funzione `rand::thread_rng` che ci dà il particolare generatore di numeri casuali che useremo: uno che è locale al thread di esecuzione corrente ed è semiato dal sistema operativo. Poi, chiamiamo il metodo `gen_range` sul generatore di numeri casuali. Questo metodo è definito dal trait `Rng` che abbiamo portato nell'ambito con l'istruzione `use rand::Rng;`. Il metodo `gen_range` accetta un'espressione di intervallo come argomento e genera un numero casuale nell'intervallo. Il tipo di espressione di intervallo che stiamo usando qui ha la forma `start..=end` ed è inclusivo sui limiti inferiore e superiore, quindi dobbiamo specificare `1..=100` per richiedere un numero tra 1 e 100.

> Nota: Non saprai semplicemente quali trait usare e quali metodi e funzioni chiamare da una crate, quindi ogni crate ha documentazione con istruzioni per usarla. Un'altra caratteristica interessante di Cargo è che eseguire il comando `cargo doc --open` costruirà la documentazione fornita da tutte le tue dipendenze localmente e la aprirà nel tuo browser. Se sei interessato ad altre funzionalità nella crate `rand`, ad esempio, esegui `cargo doc --open` e clicca su `rand` nella barra laterale a sinistra.

La seconda nuova riga stampa il numero segreto. Questo è utile mentre stiamo sviluppando il programma per poterlo testare, ma lo cancelleremo dalla versione finale. Non è molto un gioco se il programma stampa la risposta appena inizia!

Prova a eseguire il programma alcune volte:

<!-- manual-regeneration
cd listings/ch02-guessing-game-tutorial/listing-02-03/
cargo run
4
cargo run
5
-->

```console
$ cargo run
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running `target/debug/guessing_game`
Guess the number!
The secret number is: 7
Please input your guess.
4
You guessed: 4

$ cargo run
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.02s
     Running `target/debug/guessing_game`
Guess the number!
The secret number is: 83
Please input your guess.
5
You guessed: 5
```

Dovresti ottenere numeri casuali diversi, e dovrebbero tutti essere numeri tra 1 e 100. Ottimo lavoro!

## Confrontare il tentativo con il numero segreto {#comparing-the-guess-to-the-secret-number}

Ora che abbiamo l'input dell'utente e un numero casuale, possiamo confrontarli. Quel passo è mostrato nell'Elenco 2-4. Nota che questo codice non compilerà ancora, come spiegheremo.

<Listing number="2-4" file-name="src/main.rs" caption="Gestire i possibili valori restituiti dal confronto di due numeri">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-04/src/main.rs:here}}
```

</Listing>

Prima, aggiungiamo un'altra istruzione `use`, portando un tipo chiamato `std::cmp::Ordering` nell'ambito dalla libreria standard. Il tipo `Ordering` è un'altra enum e ha le varianti `Less`, `Greater` e `Equal`. Questi sono i tre risultati possibili quando si confrontano due valori.

Poi, aggiungiamo cinque nuove righe in fondo che usano il tipo `Ordering`. Il metodo `cmp` confronta due valori e può essere chiamato su qualsiasi cosa che possa essere confrontata. Prende un riferimento a qualsiasi cosa tu voglia confrontare: qui, sta confrontando `guess` con `secret_number`. Poi, restituisce una variante dell'enum `Ordering` che abbiamo portato nell'ambito con l'istruzione `use`. Usiamo un'espressione [`match`][match]<!-- ignore --> per decidere cosa fare dopo in base a quale variante di `Ordering` è stata restituita dalla chiamata a `cmp` con i valori in `guess` e `secret_number`.

Un'espressione `match` è composta da _bracci_. Un braccio consiste in un _pattern_ da corrispondere, e il codice che dovrebbe essere eseguito se il valore dato a `match` corrisponde al pattern di quel braccio. Rust prende il valore dato a `match` e cerca attraverso il pattern di ogni braccio a turno. I pattern e la costruzione `match` sono potenti funzionalità di Rust: ti permettono di esprimere una varietà di situazioni che il tuo codice potrebbe incontrare, e ti assicurano di gestirle tutte. Queste funzionalità saranno trattate in dettaglio nel Capitolo 6 e nel Capitolo 19, rispettivamente.

Esaminiamo un esempio con l'espressione `match` che usiamo qui. Diciamo che l'utente ha indovinato 50 e il numero segreto generato casualmente questa volta è 38.

Quando il codice confronta 50 con 38, il metodo `cmp` restituirà `Ordering::Greater` perché 50 è maggiore di 38. L'espressione `match` ottiene il valore `Ordering::Greater` e inizia a controllare il pattern di ogni braccio. Guarda il pattern del primo braccio, `Ordering::Less`, e vede che il valore `Ordering::Greater` non corrisponde a `Ordering::Less`, quindi ignora il codice in quel braccio e passa al braccio successivo. Il pattern del braccio successivo è `Ordering::Greater`, che _corrisponde_ a `Ordering::Greater`! Il codice associato in quel braccio verrà eseguito e stamperà `Too big!` sullo schermo. L'espressione `match` termina dopo la prima corrispondenza riuscita, quindi non guarderà l'ultimo braccio in questo scenario.

Tuttavia, il codice nell'Elenco 2-4 non compilerà ancora. Proviamolo:

<!--
I numeri di errore in questo output dovrebbero essere quelli del codice **SENZA**
ancore o commenti snip
-->

```console
{{#include ../listings/ch02-guessing-game-tutorial/listing-02-04/output.txt}}
```

Il nucleo dell'errore afferma che ci sono _tipi non corrispondenti_. Rust ha un sistema di tipi forte e statico. Tuttavia, ha anche l'inferenza dei tipi. Quando abbiamo scritto `let mut guess = String::new()`, Rust è stato in grado di dedurre che `guess` dovrebbe essere una `String` e non ci ha fatto scrivere il tipo. Il `secret_number`, d'altra parte, è un tipo numerico. Alcuni dei tipi numerici di Rust possono avere un valore tra 1 e 100: `i32`, un numero a 32 bit; `u32`, un numero a 32 bit senza segno; `i64`, un numero a 64 bit; così come altri. A meno che non sia specificato altrimenti, Rust usa come predefinito un `i32`, che è il tipo di `secret_number` a meno che tu non aggiunga informazioni sul tipo altrove che causerebbero a Rust di dedurre un diverso tipo numerico. La ragione dell'errore è che Rust non può confrontare una stringa e un tipo numerico.

In definitiva, vogliamo convertire la `String` che il programma legge come input in un tipo numerico in modo da poterla confrontare numericamente con il numero segreto. Lo facciamo aggiungendo questa riga al corpo della funzione `main`:

<span class="filename">Nome file: src/main.rs</span>

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/no-listing-03-convert-string-to-number/src/main.rs:here}}
```

La riga è:

```rust,ignore
let guess: u32 = guess.trim().parse().expect("Please type a number!");
```

Creiamo una variabile chiamata `guess`. Ma aspetta, il programma non ha già una variabile chiamata `guess`? Sì, ma utilmente Rust ci permette di fare shadowing del valore precedente di `guess` con uno nuovo. Lo _shadowing_ ci permette di riutilizzare il nome della variabile `guess` invece di costringerci a creare due variabili uniche, come `guess_str` e `guess`, ad esempio. Tratteremo questo in modo più dettagliato nel [Capitolo 3][shadowing]<!-- ignore -->, ma per ora, sappi che questa funzionalità è spesso usata quando vuoi convertire un valore da un tipo a un altro tipo.

Associamo questa nuova variabile all'espressione `guess.trim().parse()`. Il `guess` nell'espressione si riferisce alla variabile `guess` originale che conteneva l'input come stringa. Il metodo `trim` su un'istanza di `String` eliminerà qualsiasi spazio bianco all'inizio e alla fine, cosa che dobbiamo fare prima di poter convertire la stringa in un `u32`, che può contenere solo dati numerici. L'utente deve premere <kbd>enter</kbd> per soddisfare `read_line` e inserire il suo tentativo, il che aggiunge un carattere di nuova riga alla stringa. Ad esempio, se l'utente digita <kbd>5</kbd> e preme <kbd>enter</kbd>, `guess` appare così: `5\n`. Il `\n` rappresenta "nuova riga". (Su Windows, premere <kbd>enter</kbd> risulta in un ritorno a capo e una nuova riga, `\r\n`.) Il metodo `trim` elimina `\n` o `\r\n`, risultando solo in `5`.

Il [metodo `parse` sulle stringhe][parse]<!-- ignore --> converte una stringa in un altro tipo. Qui, lo usiamo per convertire da una stringa a un numero. Dobbiamo dire a Rust il tipo numerico esatto che vogliamo usando `let guess: u32`. I due punti (`:`) dopo `guess` dicono a Rust che annoteremo il tipo della variabile. Rust ha alcuni tipi numerici integrati; l'`u32` visto qui è un intero a 32 bit senza segno. È una buona scelta predefinita per un piccolo numero positivo. Imparerai altri tipi numerici nel [Capitolo 3][integers]<!-- ignore -->.

Inoltre, l'annotazione `u32` in questo programma di esempio e il confronto con `secret_number` significano che Rust dedurrà che `secret_number` dovrebbe essere anche un `u32`. Quindi, ora il confronto sarà tra due valori dello stesso tipo!

Il metodo `parse` funzionerà solo su caratteri che possono logicamente essere convertiti in numeri e quindi può facilmente causare errori. Se, ad esempio, la stringa contenesse `A👍%`, non ci sarebbe modo di convertirla in un numero. Poiché potrebbe fallire, il metodo `parse` restituisce un tipo `Result`, proprio come fa il metodo `read_line` (discusso in precedenza in ["Gestire i potenziali fallimenti con `Result`"](#handling-potential-failure-with-result)<!-- ignore -->). Tratteremo questo `Result` allo stesso modo usando di nuovo il metodo `expect`. Se `parse` restituisce una variante `Err` di `Result` perché non poteva creare un numero dalla stringa, la chiamata a `expect` farà crashare il gioco e stamperà il messaggio che gli diamo. Se `parse` può convertire con successo la stringa in un numero, restituirà la variante `Ok` di `Result`, e `expect` restituirà il numero che vogliamo dal valore `Ok`.

Eseguiamo il programma ora:

<!-- manual-regeneration
cd listings/ch02-guessing-game-tutorial/no-listing-03-convert-string-to-number/
touch src/main.rs
cargo run
  76
-->

```console
$ cargo run
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.26s
     Running `target/debug/guessing_game`
Guess the number!
The secret number is: 58
Please input your guess.
  76
You guessed: 76
Too big!
```

Bene! Anche se sono stati aggiunti spazi prima del tentativo, il programma ha comunque capito che l'utente ha indovinato 76. Esegui il programma alcune volte per verificare il diverso comportamento con diversi tipi di input: indovina il numero correttamente, indovina un numero troppo alto, e indovina un numero troppo basso.

Abbiamo la maggior parte del gioco funzionante ora, ma l'utente può fare solo un tentativo. Cambiamo questo aggiungendo un ciclo!

## Consentire tentativi multipli con il ciclo {#allowing-multiple-guesses-with-looping}

La parola chiave `loop` crea un ciclo infinito. Aggiungeremo un ciclo per dare agli utenti più possibilità di indovinare il numero:

<span class="filename">Nome file: src/main.rs</span>

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/no-listing-04-looping/src/main.rs:here}}
```

Come puoi vedere, abbiamo spostato tutto dal prompt di input del tentativo in poi in un ciclo. Assicurati di indentare le righe dentro il ciclo di altri quattro spazi ciascuna ed esegui di nuovo il programma. Il programma ora chiederà un altro tentativo per sempre, il che introduce effettivamente un nuovo problema. Non sembra che l'utente possa uscire!

L'utente potrebbe sempre interrompere il programma usando la scorciatoia da tastiera <kbd>ctrl</kbd>-<kbd>C</kbd>. Ma c'è un altro modo per sfuggire a questo mostro insaziabile, come menzionato nella discussione su `parse` in ["Confrontare il tentativo con il numero segreto"](#comparing-the-guess-to-the-secret-number)<!-- ignore -->: Se l'utente inserisce una risposta non-numerica, il programma farà crash. Possiamo sfruttare questo per permettere all'utente di uscire, come mostrato qui:

<!-- manual-regeneration
cd listings/ch02-guessing-game-tutorial/no-listing-04-looping/
touch src/main.rs
cargo run
(tentativo troppo piccolo)
(tentativo troppo grande)
(tentativo corretto)
quit
-->

```console
$ cargo run
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.23s
     Running `target/debug/guessing_game`
Guess the number!
The secret number is: 59
Please input your guess.
45
You guessed: 45
Too small!
Please input your guess.
60
You guessed: 60
Too big!
Please input your guess.
59
You guessed: 59
You win!
Please input your guess.
quit

thread 'main' panicked at src/main.rs:28:47:
Please type a number!: ParseIntError { kind: InvalidDigit }
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
```

Digitare `quit` farà uscire dal gioco, ma come noterai, lo farà anche inserire qualsiasi altro input non-numerico. Questo è subottimale, per usare un eufemismo; vogliamo che il gioco si fermi anche quando il numero corretto viene indovinato.

### Uscire dopo un tentativo corretto {#quitting-after-a-correct-guess}

Programmiamo il gioco per uscire quando l'utente vince aggiungendo un'istruzione `break`:

<span class="filename">Nome file: src/main.rs</span>

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/no-listing-05-quitting/src/main.rs:here}}
```

Aggiungere la riga `break` dopo `You win!` fa uscire il programma dal ciclo quando l'utente indovina correttamente il numero segreto. Uscire dal ciclo significa anche uscire dal programma, perché il ciclo è l'ultima parte di `main`.

### Gestire l'input non valido {#handling-invalid-input}

Per raffinare ulteriormente il comportamento del gioco, invece di far crashare il programma quando l'utente inserisce un non-numero, rendiamo il gioco ignorare un non-numero in modo che l'utente possa continuare a indovinare. Possiamo farlo alterando la riga dove `guess` viene convertito da una `String` a un `u32`, come mostrato nell'Elenco 2-5.

<Listing number="2-5" file-name="src/main.rs" caption="Ignorare un tentativo non-numerico e chiedere un altro tentativo invece di far crashare il programma">

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-05/src/main.rs:here}}
```

</Listing>

Passiamo da una chiamata a `expect` a un'espressione `match` per passare dal crash su un errore alla gestione dell'errore. Ricorda che `parse` restituisce un tipo `Result` e `Result` è un'enum che ha le varianti `Ok` e `Err`. Stiamo usando un'espressione `match` qui, come abbiamo fatto con il risultato `Ordering` del metodo `cmp`.

Se `parse` è in grado di trasformare con successo la stringa in un numero, restituirà un valore `Ok` che contiene il numero risultante. Quel valore `Ok` corrisponderà al pattern del primo braccio, e l'espressione `match` restituirà semplicemente il valore `num` che `parse` ha prodotto e messo dentro il valore `Ok`. Quel numero finirà esattamente dove lo vogliamo nella nuova variabile `guess` che stiamo creando.

Se `parse` _non_ è in grado di trasformare la stringa in un numero, restituirà un valore `Err` che contiene più informazioni sull'errore. Il valore `Err` non corrisponde al pattern `Ok(num)` nel primo braccio `match`, ma corrisponde al pattern `Err(_)` nel secondo braccio. Il trattino basso, `_`, è un valore jolly; in questo esempio, stiamo dicendo che vogliamo corrispondere a tutti i valori `Err`, indipendentemente dalle informazioni che hanno al loro interno. Quindi, il programma eseguirà il codice del secondo braccio, `continue`, che dice al programma di andare alla prossima iterazione del `loop` e chiedere un altro tentativo. Quindi, efficacemente, il programma ignora tutti gli errori che `parse` potrebbe incontrare!

Ora tutto nel programma dovrebbe funzionare come previsto. Proviamolo:

<!-- manual-regeneration
cd listings/ch02-guessing-game-tutorial/listing-02-05/
cargo run
(tentativo troppo piccolo)
(tentativo troppo grande)
foo
(tentativo corretto)
-->

```console
$ cargo run
   Compiling guessing_game v0.1.0 (file:///projects/guessing_game)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.13s
     Running `target/debug/guessing_game`
Guess the number!
The secret number is: 61
Please input your guess.
10
You guessed: 10
Too small!
Please input your guess.
99
You guessed: 99
Too big!
Please input your guess.
foo
Please input your guess.
61
You guessed: 61
You win!
```

Fantastico! Con un piccolo ritocco finale, finiremo il gioco per indovinare il numero. Ricorda che il programma sta ancora stampando il numero segreto. Ha funzionato bene per i test, ma rovina il gioco. Cancelliamo la `println!` che stampa il numero segreto. L'Elenco 2-6 mostra il codice finale.

<Listing number="2-6" file-name="src/main.rs" caption="Codice completo del gioco per indovinare il numero">

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-06/src/main.rs}}
```

</Listing>

A questo punto, hai costruito con successo il gioco per indovinare il numero. Congratulazioni!

## Riepilogo {#summary}

Questo progetto è stato un modo pratico per introdurti a molti nuovi concetti di Rust: `let`, `match`, funzioni, l'uso di crate esterne e altro ancora. Nei prossimi capitoli, imparerai questi concetti in modo più dettagliato. Il Capitolo 3 copre concetti che la maggior parte dei linguaggi di programmazione hanno, come variabili, tipi di dati e funzioni, e mostra come usarli in Rust. Il Capitolo 4 esplora l'ownership, una funzionalità che rende Rust diverso da altri linguaggi. Il Capitolo 5 discute gli struct e la sintassi dei metodi, e il Capitolo 6 spiega come funzionano le enum.

[prelude]: https://doc.rust-lang.org/std/prelude/index.html
[variables-and-mutability]: ch03-01-variables-and-mutability.html#variables-and-mutability
[comments]: ch03-04-comments.html
[string]: https://doc.rust-lang.org/std/string/struct.String.html
[iostdin]: https://doc.rust-lang.org/std/io/struct.Stdin.html
[read_line]: https://doc.rust-lang.org/std/io/struct.Stdin.html#method.read_line
[result]: https://doc.rust-lang.org/std/result/enum.Result.html
[enums]: ch06-00-enums.html
[expect]: https://doc.rust-lang.org/std/result/enum.Result.html#method.expect
[recover]: ch09-02-recoverable-errors-with-result.html
[randcrate]: https://crates.io/crates/rand
[semver]: http://semver.org
[cratesio]: https://crates.io/
[doccargo]: https://doc.rust-lang.org/cargo/
[doccratesio]: https://doc.rust-lang.org/cargo/reference/publishing.html
[match]: ch06-02-match.html
[shadowing]: ch03-01-variables-and-mutability.html#shadowing
[parse]: https://doc.rust-lang.org/std/primitive.str.html#method.parse
[integers]: ch03-02-data-types.html#integer-types
