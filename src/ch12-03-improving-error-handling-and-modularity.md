## Refactoring per migliorare la modularità e la gestione degli errori {#refactoring-to-improve-modularity-and-error-handling}

Per migliorare il nostro programma, correggeremo quattro problemi relativi alla struttura del programma e al modo in cui gestisce i potenziali errori. In primo luogo, la nostra funzione `main` ora svolge due compiti: analizza gli argomenti e legge i file. Man mano che il nostro programma cresce, aumenterà il numero di compiti separati che la funzione `main` gestisce. Quando una funzione acquisisce più responsabilità, diventa più difficile da ragionare, più difficile da testare e più difficile da modificare senza rompere una delle sue parti. È meglio separare le funzionalità in modo che ogni funzione sia responsabile di un solo compito.

Questo problema si collega anche al secondo problema: sebbene `query` e `file_path` siano variabili di configurazione per il nostro programma, variabili come `contents` vengono utilizzate per eseguire la logica del programma. Più `main` diventa lunga, più variabili dovremo portare nell'ambito (scope); più variabili abbiamo nell'ambito, più sarà difficile tenere traccia dello scopo di ciascuna. È meglio raggruppare le variabili di configurazione in una sola struttura per renderne chiaro lo scopo.

Il terzo problema è che abbiamo usato `expect` per stampare un messaggio di errore quando la lettura del file fallisce, ma il messaggio di errore stampa semplicemente `Should have been able to read the file`. La lettura di un file può fallire in diversi modi: ad esempio, il file potrebbe essere mancante, oppure potremmo non avere il permesso di aprirlo. Attualmente, indipendentemente dalla situazione, stamperemmo lo stesso messaggio di errore per tutto, il che non darebbe all'utente alcuna informazione!

In quarto luogo, usiamo `expect` per gestire un errore, e se l'utente esegue il nostro programma senza specificare abbastanza argomenti, riceverà un errore `index out of bounds` da Rust che non spiega chiaramente il problema. Sarebbe meglio se tutto il codice di gestione degli errori fosse in un unico posto, così che i futuri manutentori avessero un solo punto a cui fare riferimento se la logica di gestione degli errori dovesse cambiare. Avere tutto il codice di gestione degli errori in un unico posto garantirà anche che stiamo stampando messaggi significativi per i nostri utenti finali.

Affrontiamo questi quattro problemi rifattorizzando il nostro progetto.

<!-- Old headings. Do not remove or links may break. -->

<a id="separation-of-concerns-for-binary-projects"></a>

### Separare le preoccupazioni nei progetti binari {#separating-concerns-in-binary-projects}

Il problema organizzativo di assegnare la responsabilità di più compiti alla funzione `main` è comune a molti progetti binari. Di conseguenza, molti programmatori Rust trovano utile dividere le diverse preoccupazioni di un programma binario quando la funzione `main` inizia a diventare grande. Questo processo prevede i seguenti passaggi:

- Dividi il tuo programma in un file _main.rs_ e un file _lib.rs_ e sposta la logica del tuo programma in _lib.rs_.
- Finché la logica di analisi della riga di comando è piccola, può rimanere nella funzione `main`.
- Quando la logica di analisi della riga di comando inizia a diventare complicata, estraila dalla funzione `main` in altre funzioni o tipi.

Le responsabilità che rimangono nella funzione `main` dopo questo processo dovrebbero essere limitate alle seguenti:

- Chiamare la logica di analisi della riga di comando con i valori degli argomenti
- Configurare qualsiasi altra configurazione
- Chiamare una funzione `run` in _lib.rs_
- Gestire l'errore se `run` restituisce un errore

Questo modello riguarda la separazione delle preoccupazioni: _main.rs_ gestisce l'esecuzione del programma e _lib.rs_ gestisce tutta la logica del compito in questione. Poiché non puoi testare direttamente la funzione `main`, questa struttura ti permette di testare tutta la logica del tuo programma spostandola fuori dalla funzione `main`. Il codice che rimane nella funzione `main` sarà abbastanza piccolo da verificarne la correttezza leggendolo. Rielaboriamo il nostro programma seguendo questo processo.

#### Estrarre l'analizzatore di argomenti {#extracting-the-argument-parser}

Estrarremo la funzionalità per l'analisi degli argomenti in una funzione che `main` chiamerà. La Lista 12-5 mostra il nuovo inizio della funzione `main` che chiama una nuova funzione `parse_config`, che definiremo in _src/main.rs_.

<Listing number="12-5" file-name="src/main.rs" caption="Estrazione di una funzione `parse_config` da `main`">

```rust,ignore
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-05/src/main.rs:here}}
```

</Listing>

Stiamo ancora raccogliendo gli argomenti della riga di comando in un vettore, ma invece di assegnare il valore dell'argomento all'indice 1 alla variabile `query` e il valore dell'argomento all'indice 2 alla variabile `file_path` all'interno della funzione `main`, passiamo l'intero vettore alla funzione `parse_config`. La funzione `parse_config` contiene quindi la logica che determina quale argomento va in quale variabile e restituisce i valori a `main`. Creiamo ancora le variabili `query` e `file_path` in `main`, ma `main` non ha più la responsabilità di determinare come gli argomenti della riga di comando e le variabili corrispondono.

Questa rielaborazione potrebbe sembrare eccessiva per il nostro piccolo programma, ma stiamo rifattorizzando in piccoli passi incrementali. Dopo aver apportato questa modifica, esegui di nuovo il programma per verificare che l'analisi degli argomenti funzioni ancora. È bene controllare spesso i progressi, per aiutare a identificare la causa dei problemi quando si verificano.

#### Raggruppare i valori di configurazione {#grouping-configuration-values}

Possiamo fare un altro piccolo passo per migliorare ulteriormente la funzione `parse_config`. Al momento, restituiamo una tupla, ma poi la rompiamo immediatamente di nuovo in parti individuali. Questo è un segno che forse non abbiamo ancora l'astrazione giusta.

Un altro indicatore che mostra che c'è spazio per miglioramenti è la parte `config` di `parse_config`, che implica che i due valori che restituiamo sono correlati e fanno entrambi parte di un singolo valore di configurazione. Attualmente non stiamo trasmettendo questo significato nella struttura dei dati se non raggruppando i due valori in una tupla; invece, metteremo i due valori in una struct e daremo a ciascun campo della struct un nome significativo. Questo renderà più facile per i futuri manutentori di questo codice capire come i diversi valori si relazionano tra loro e qual è il loro scopo.

La Lista 12-6 mostra i miglioramenti alla funzione `parse_config`.

<Listing number="12-6" file-name="src/main.rs" caption="Rifattorizzazione di `parse_config` per restituire un'istanza di una struct `Config`">

```rust,should_panic,noplayground
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-06/src/main.rs:here}}
```

</Listing>

Abbiamo aggiunto una struct chiamata `Config` definita per avere campi chiamati `query` e `file_path`. La firma di `parse_config` ora indica che restituisce un valore `Config`. Nel corpo di `parse_config`, dove prima restituivamo slice di stringhe che facevano riferimento a valori `String` in `args`, ora definiamo `Config` per contenere valori `String` posseduti. La variabile `args` in `main` è il proprietario dei valori degli argomenti e lascia solo che la funzione `parse_config` li prenda in prestito (borrow), il che significa che violeremmo le regole del borrow checker di Rust se `Config` cercasse di assumere la proprietà dei valori in `args`.

Ci sono diversi modi in cui potremmo gestire i dati `String`; la strada più semplice, sebbene alquanto inefficiente, è chiamare il metodo `clone` sui valori. Questo farà una copia completa dei dati per l'istanza `Config` da possedere, il che richiede più tempo e memoria rispetto all'archiviazione di un riferimento ai dati della stringa. Tuttavia, clonare i dati rende anche il nostro codice molto semplice perché non dobbiamo gestire i lifetime dei riferimenti; in questa circostanza, rinunciare a un po' di prestazioni per guadagnare in semplicità è un compromesso valido.

> ### I compromessi dell'uso di `clone` {#the-trade-offs-of-using-clone}
>
> C'è una tendenza tra molti Rustacean a evitare di usare `clone` per risolvere i problemi di ownership a causa del suo costo in fase di esecuzione. Nel [Capitolo 13][ch13]<!-- ignore -->, imparerai come usare metodi più efficienti in questo tipo di situazione. Ma per ora, va bene copiare alcune stringhe per continuare a fare progressi perché farai queste copie solo una volta e il tuo percorso del file e la stringa della query sono molto piccoli. È meglio avere un programma funzionante che è un po' inefficiente piuttosto che cercare di iperoptimizzare il codice al primo tentativo. Man mano che diventi più esperto con Rust, sarà più facile iniziare con la soluzione più efficiente, ma per ora, è perfettamente accettabile chiamare `clone`.

Abbiamo aggiornato `main` in modo che metta l'istanza di `Config` restituita da `parse_config` in una variabile chiamata `config`, e abbiamo aggiornato il codice che precedentemente usava le variabili separate `query` e `file_path` in modo che ora usi i campi sulla struct `Config` invece.

Ora il nostro codice trasmette più chiaramente che `query` e `file_path` sono correlati e che il loro scopo è configurare come funzionerà il programma. Qualsiasi codice che usa questi valori sa di trovarli nell'istanza `config` nei campi nominati per il loro scopo.

#### Creare un costruttore per `Config` {#creating-a-constructor-for-config}

Finora, abbiamo estratto la logica responsabile dell'analisi degli argomenti della riga di comando da `main` e l'abbiamo messa nella funzione `parse_config`. Questo ci ha aiutato a vedere che i valori `query` e `file_path` erano correlati, e che questa relazione dovrebbe essere trasmessa nel nostro codice. Abbiamo poi aggiunto una struct `Config` per nominare lo scopo correlato di `query` e `file_path` e per essere in grado di restituire i nomi dei valori come nomi dei campi della struct dalla funzione `parse_config`.

Quindi, ora che lo scopo della funzione `parse_config` è creare un'istanza di `Config`, possiamo cambiare `parse_config` da una funzione semplice a una funzione chiamata `new` che è associata alla struct `Config`. Apportare questa modifica renderà il codice più idiomatico. Possiamo creare istanze di tipi nella libreria standard, come `String`, chiamando `String::new`. Allo stesso modo, cambiando `parse_config` in una funzione `new` associata a `Config`, saremo in grado di creare istanze di `Config` chiamando `Config::new`. La Lista 12-7 mostra le modifiche che dobbiamo apportare.

<Listing number="12-7" file-name="src/main.rs" caption="Cambiare `parse_config` in `Config::new`">

```rust,should_panic,noplayground
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-07/src/main.rs:here}}
```

</Listing>

Abbiamo aggiornato `main` dove stavamo chiamando `parse_config` per chiamare invece `Config::new`. Abbiamo cambiato il nome di `parse_config` in `new` e l'abbiamo spostata all'interno di un blocco `impl`, che associa la funzione `new` a `Config`. Prova a compilare di nuovo questo codice per assicurarti che funzioni.

### Correggere la gestione degli errori {#fixing-the-error-handling}

Ora lavoreremo sulla correzione della nostra gestione degli errori. Ricorda che tentare di accedere ai valori nel vettore `args` all'indice 1 o all'indice 2 causerà un panic del programma se il vettore contiene meno di tre elementi. Prova a eseguire il programma senza alcun argomento; sembrerà così:

```console
{{#include ../listings/ch12-an-io-project/listing-12-07/output.txt}}
```

La riga `index out of bounds: the len is 1 but the index is 1` è un messaggio di errore destinato ai programmatori. Non aiuterà i nostri utenti finali a capire cosa dovrebbero fare invece. Correggiamolo ora.

#### Migliorare il messaggio di errore {#improving-the-error-message}

Nella Lista 12-8, aggiungiamo un controllo nella funzione `new` che verificherà che la slice sia abbastanza lunga prima di accedere all'indice 1 e all'indice 2. Se la slice non è abbastanza lunga, il programma va in panic e visualizza un messaggio di errore migliore.

<Listing number="12-8" file-name="src/main.rs" caption="Aggiunta di un controllo per il numero di argomenti">

```rust,ignore
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-08/src/main.rs:here}}
```

</Listing>

Questo codice è simile alla [funzione `Guess::new` che abbiamo scritto nella Lista 9-13][ch9-custom-types]<!-- ignore -->, dove abbiamo chiamato `panic!` quando l'argomento `value` era fuori dall'intervallo di valori validi. Invece di controllare un intervallo di valori qui, stiamo controllando che la lunghezza di `args` sia almeno `3` e il resto della funzione può operare assumendo che questa condizione sia stata soddisfatta. Se `args` ha meno di tre elementi, questa condizione sarà `true`, e chiamiamo la macro `panic!` per terminare il programma immediatamente.

Con queste poche righe di codice extra in `new`, eseguiamo di nuovo il programma senza alcun argomento per vedere come appare l'errore ora:

```console
{{#include ../listings/ch12-an-io-project/listing-12-08/output.txt}}
```

Questa uscita è migliore: ora abbiamo un messaggio di errore ragionevole. Tuttavia, abbiamo anche informazioni estranee che non vogliamo dare ai nostri utenti. Forse la tecnica che abbiamo usato nella Lista 9-13 non è la migliore da usare qui: una chiamata a `panic!` è più appropriata per un problema di programmazione che per un problema di utilizzo, [come discusso nel Capitolo 9][ch9-error-guidelines]<!-- ignore -->. Invece, useremo l'altra tecnica che hai imparato nel Capitolo 9—[restituendo un `Result`][ch9-result]<!-- ignore --> che indica successo o errore.

<!-- Old headings. Do not remove or links may break. -->

<a id="returning-a-result-from-new-instead-of-calling-panic"></a>

#### Restituire un `Result` invece di chiamare `panic!` {#returning-a-result-instead-of-calling-panic}

Possiamo invece restituire un valore `Result` che conterrà un'istanza di `Config` nel caso di successo e descriverà il problema nel caso di errore. Cambieremo anche il nome della funzione da `new` a `build` perché molti programmatori si aspettano che le funzioni `new` non falliscano mai. Quando `Config::build` comunica con `main`, possiamo usare il tipo `Result` per segnalare che c'è stato un problema. Poi, possiamo cambiare `main` per convertire una variante `Err` in un errore più pratico per i nostri utenti senza il testo circostante su `thread 'main'` e `RUST_BACKTRACE` che una chiamata a `panic!` causa.

La Lista 12-9 mostra le modifiche che dobbiamo apportare al valore restituito della funzione che ora chiamiamo `Config::build` e al corpo della funzione necessario per restituire un `Result`. Nota che questo non compilerà finché non aggiorneremo anche `main`, cosa che faremo nella prossima lista.

<Listing number="12-9" file-name="src/main.rs" caption="Restituire un `Result` da `Config::build`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-09/src/main.rs:here}}
```

</Listing>

La nostra funzione `build` restituisce un `Result` con un'istanza di `Config` nel caso di successo e una stringa letterale nel caso di errore. I nostri valori di errore saranno sempre stringhe letterali che hanno il lifetime `'static`.

Abbiamo apportato due modifiche nel corpo della funzione: invece di chiamare `panic!` quando l'utente non passa abbastanza argomenti, ora restituiamo un valore `Err`, e abbiamo avvolto il valore restituito `Config` in un `Ok`. Queste modifiche fanno sì che la funzione si conformi alla sua nuova firma di tipo.

Restituire un valore `Err` da `Config::build` consente alla funzione `main` di gestire il valore `Result` restituito dalla funzione `build` e uscire dal processo in modo più pulito nel caso di errore.

<!-- Old headings. Do not remove or links may break. -->

<a id="calling-confignew-and-handling-errors"></a>

#### Chiamare `Config::build` e gestire gli errori {#calling-configbuild-and-handling-errors}

Per gestire il caso di errore e stampare un messaggio amichevole per l'utente, dobbiamo aggiornare `main` per gestire il `Result` restituito da `Config::build`, come mostrato nella Lista 12-10. Assumeremo anche la responsabilità di uscire dallo strumento della riga di comando con un codice di errore diverso da zero, allontanandola da `panic!` e implementandola invece a mano. Uno stato di uscita diverso da zero è una convenzione per segnalare al processo che ha chiamato il nostro programma che il programma è uscito con uno stato di errore.

<Listing number="12-10" file-name="src/main.rs" caption="Uscire con un codice di errore se la costruzione di una `Config` fallisce">

```rust,ignore
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-10/src/main.rs:here}}
```

</Listing>

In questa lista, abbiamo usato un metodo che non abbiamo ancora trattato in dettaglio: `unwrap_or_else`, che è definito su `Result<T, E>` dalla libreria standard. Usare `unwrap_or_else` ci permette di definire una gestione degli errori personalizzata, non basata su `panic!`. Se il `Result` è un valore `Ok`, il comportamento di questo metodo è simile a `unwrap`: restituisce il valore interno che `Ok` sta avvolgendo. Tuttavia, se il valore è un valore `Err`, questo metodo chiama il codice nella closure, che è una funzione anonima che definiamo e passiamo come argomento a `unwrap_or_else`. Tratteremo le closure in modo più dettagliato nel [Capitolo 13][ch13]<!-- ignore -->. Per ora, devi solo sapere che `unwrap_or_else` passerà il valore interno di `Err`, che in questo caso è la stringa statica `"not enough arguments"` che abbiamo aggiunto nella Lista 12-9, alla nostra closure nell'argomento `err` che appare tra le barre verticali. Il codice nella closure può quindi usare il valore `err` quando viene eseguito.

Abbiamo aggiunto una nuova riga `use` per portare `process` dalla libreria standard nell'ambito. Il codice nella closure che verrà eseguito nel caso di errore è solo di due righe: stampiamo il valore `err` e poi chiamiamo `process::exit`. La funzione `process::exit` fermerà il programma immediatamente e restituirà il numero che è stato passato come codice di stato di uscita. Questo è simile alla gestione basata su `panic!` che abbiamo usato nella Lista 12-8, ma non otteniamo più tutta l'uscita extra. Proviamo:

```console
{{#include ../listings/ch12-an-io-project/listing-12-10/output.txt}}
```

Fantastico! Questa uscita è molto più amichevole per i nostri utenti.

<!-- Old headings. Do not remove or links may break. -->

<a id="extracting-logic-from-the-main-function"></a>

### Estrarre la logica da `main` {#extracting-logic-from-main}

Ora che abbiamo finito di rifattorizzare l'analisi della configurazione, passiamo alla logica del programma. Come abbiamo affermato in ["Separare le preoccupazioni nei progetti binari"](#separation-of-concerns-for-binary-projects)<!-- ignore -->, estrarremo una funzione chiamata `run` che conterrà tutta la logica attualmente nella funzione `main` che non è coinvolta nella configurazione o nella gestione degli errori. Quando avremo finito, la funzione `main` sarà concisa e facile da verificare per ispezione, e saremo in grado di scrivere test per tutta l'altra logica.

La Lista 12-11 mostra il piccolo miglioramento incrementale dell'estrazione di una funzione `run`.

<Listing number="12-11" file-name="src/main.rs" caption="Estrazione di una funzione `run` contenente il resto della logica del programma">

```rust,ignore
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-11/src/main.rs:here}}
```

</Listing>

La funzione `run` ora contiene tutta la logica rimanente da `main`, a partire dalla lettura del file. La funzione `run` prende l'istanza di `Config` come argomento.

<!-- Old headings. Do not remove or links may break. -->

<a id="returning-errors-from-the-run-function"></a>

#### Restituire errori da `run` {#returning-errors-from-run}

Con la logica rimanente del programma separata nella funzione `run`, possiamo migliorare la gestione degli errori, come abbiamo fatto con `Config::build` nella Lista 12-9. Invece di permettere al programma di andare in panic chiamando `expect`, la funzione `run` restituirà un `Result<T, E>` quando qualcosa va storto. Questo ci permetterà di consolidare ulteriormente la logica attorno alla gestione degli errori in `main` in modo amichevole per l'utente. La Lista 12-12 mostra le modifiche che dobbiamo apportare alla firma e al corpo di `run`.

<Listing number="12-12" file-name="src/main.rs" caption="Cambiare la funzione `run` per restituire un `Result`">

```rust,ignore
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-12/src/main.rs:here}}
```

</Listing>

Abbiamo apportato tre modifiche significative qui. In primo luogo, abbiamo cambiato il tipo di ritorno della funzione `run` in `Result<(), Box<dyn Error>>`. Questa funzione restituiva precedentemente il tipo unit, `()`, e lo manteniamo come valore restituito nel caso `Ok`.

Per il tipo di errore, abbiamo usato l'oggetto trait `Box<dyn Error>` (e abbiamo portato `std::error::Error` nell'ambito con un'istruzione `use` in cima). Tratteremo gli oggetti trait nel [Capitolo 18][ch18]<!-- ignore -->. Per ora, sappi solo che `Box<dyn Error>` significa che la funzione restituirà un tipo che implementa il trait `Error`, ma non dobbiamo specificare quale tipo particolare sarà il valore restituito. Questo ci dà la flessibilità di restituire valori di errore che possono essere di tipi diversi in diversi casi di errore. La parola chiave `dyn` è l'abbreviazione di _dynamic_.

In secondo luogo, abbiamo rimosso la chiamata a `expect` a favore dell'operatore `?`, di cui abbiamo parlato nel [Capitolo 9][ch9-question-mark]<!-- ignore -->. Invece di andare in `panic!` su un errore, `?` restituirà il valore di errore dalla funzione corrente affinché il chiamante lo gestisca.

In terzo luogo, la funzione `run` ora restituisce un valore `Ok` nel caso di successo. Abbiamo dichiarato il tipo di successo della funzione `run` come `()` nella firma, il che significa che dobbiamo avvolgere il valore del tipo unit nel valore `Ok`. Questa sintassi `Ok(())` potrebbe sembrare un po' strana all'inizio. Ma usare `()` in questo modo è il modo idiomatico per indicare che stiamo chiamando `run` solo per i suoi effetti collaterali; non restituisce un valore di cui abbiamo bisogno.

Quando esegui questo codice, compilerà ma visualizzerà un avvertimento:

```console
{{#include ../listings/ch12-an-io-project/listing-12-12/output.txt}}
```

Rust ci dice che il nostro codice ha ignorato il valore `Result` e che il valore `Result` potrebbe indicare che si è verificato un errore. Ma non stiamo controllando se c'è stato o meno un errore, e il compilatore ci ricorda che probabilmente intendevamo avere del codice di gestione degli errori qui! Correggiamo quel problema ora.

#### Gestire gli errori restituiti da `run` in `main` {#handling-errors-returned-from-run-in-main}

Controlleremo gli errori e li gestiremo usando una tecnica simile a quella che abbiamo usato con `Config::build` nella Lista 12-10, ma con una leggera differenza:

<span class="filename">Nome file: src/main.rs</span>

```rust,ignore
{{#rustdoc_include ../listings/ch12-an-io-project/no-listing-01-handling-errors-in-main/src/main.rs:here}}
```

Usiamo `if let` invece di `unwrap_or_else` per controllare se `run` restituisce un valore `Err` e per chiamare `process::exit(1)` se lo fa. La funzione `run` non restituisce un valore che vogliamo `unwrap` nello stesso modo in cui `Config::build` restituisce l'istanza di `Config`. Poiché `run` restituisce `()` nel caso di successo, ci interessa solo rilevare un errore, quindi non abbiamo bisogno che `unwrap_or_else` restituisca il valore scartato, che sarebbe solo `()`.

I corpi delle funzioni `if let` e `unwrap_or_else` sono gli stessi in entrambi i casi: stampiamo l'errore e usciamo.

### Dividere il codice in una crate libreria {#splitting-code-into-a-library-crate}

Il nostro progetto `minigrep` sembra buono finora! Ora divideremo il file _src/main.rs_ e metteremo del codice nel file _src/lib.rs_. In questo modo, possiamo testare il codice e avere un file _src/main.rs_ con meno responsabilità.

Definiamo il codice responsabile della ricerca del testo in _src/lib.rs_ piuttosto che in _src/main.rs_, il che ci permetterà (o a chiunque altro usi la nostra libreria `minigrep`) di chiamare la funzione di ricerca da più contesti rispetto al nostro binario `minigrep`.

Prima, definiamo la firma della funzione `search` in _src/lib.rs_ come mostrato nella Lista 12-13, con un corpo che chiama la macro `unimplemented!`. Spiegheremo la firma in modo più dettagliato quando riempiremo l'implementazione.

<Listing number="12-13" file-name="src/lib.rs" caption="Definire la funzione `search` in *src/lib.rs*">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-13/src/lib.rs}}
```

</Listing>

Abbiamo usato la parola chiave `pub` sulla definizione della funzione per designare `search` come parte dell'API pubblica della nostra crate libreria. Ora abbiamo una crate libreria che possiamo usare dalla nostra crate binaria e che possiamo testare!

Ora dobbiamo portare il codice definito in _src/lib.rs_ nell'ambito della crate binaria in _src/main.rs_ e chiamarlo, come mostrato nella Lista 12-14.

<Listing number="12-14" file-name="src/main.rs" caption="Usare la funzione `search` della crate libreria `minigrep` in *src/main.rs*">

```rust,ignore
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-14/src/main.rs:here}}
```

</Listing>

Aggiungiamo una riga `use minigrep::search` per portare la funzione `search` dalla crate libreria nell'ambito della crate binaria. Poi, nella funzione `run`, invece di stampare il contenuto del file, chiamiamo la funzione `search` e passiamo il valore `config.query` e `contents` come argomenti. Poi, `run` userà un ciclo `for` per stampare ogni riga restituita da `search` che corrispondeva alla query. Questo è anche un buon momento per rimuovere le chiamate `println!` nella funzione `main` che mostravano la query e il percorso del file, in modo che il nostro programma stampi solo i risultati della ricerca (se non si verificano errori).

Nota che la funzione di ricerca raccoglierà tutti i risultati in un vettore che restituisce prima che avvenga qualsiasi stampa. Questa implementazione potrebbe essere lenta per visualizzare i risultati quando si cercano file grandi, perché i risultati non vengono stampati man mano che vengono trovati; discuteremo un possibile modo per risolvere questo problema usando gli iteratori nel Capitolo 13.

Uff! È stato un sacco di lavoro, ma ci siamo preparati per il successo in futuro. Ora è molto più facile gestire gli errori, e abbiamo reso il codice più modulare. Quasi tutto il nostro lavoro sarà fatto in _src/lib.rs_ da qui in poi.

Sfruttiamo questa nuova modularità facendo qualcosa che sarebbe stato difficile con il vecchio codice ma è facile con il nuovo codice: scriveremo alcuni test!

[ch13]: ch13-00-functional-features.html
[ch9-custom-types]: ch09-03-to-panic-or-not-to-panic.html#creating-custom-types-for-validation
[ch9-error-guidelines]: ch09-03-to-panic-or-not-to-panic.html#guidelines-for-error-handling
[ch9-result]: ch09-02-recoverable-errors-with-result.html
[ch18]: ch18-00-oop.html
[ch9-question-mark]: ch09-02-recoverable-errors-with-result.html#a-shortcut-for-propagating-errors-the--operator
