## Lavorare con le variabili d'ambiente {#working-with-environment-variables}

Miglioreremo il binario `minigrep` aggiungendo una funzionalità extra: un'opzione per la ricerca senza distinzione tra maiuscole e minuscole che l'utente può attivare tramite una variabile d'ambiente. Potremmo rendere questa funzionalità un'opzione da riga di comando e richiedere agli utenti di inserirla ogni volta che desiderano applicarla, ma rendendola invece una variabile d'ambiente, permettiamo ai nostri utenti di impostare la variabile d'ambiente una sola volta e di avere tutte le loro ricerche senza distinzione tra maiuscole e minuscole in quella sessione del terminale.

<!-- Old headings. Do not remove or links may break. -->
<a id="writing-a-failing-test-for-the-case-insensitive-search-function"></a>

### Scrivere un test fallimentare per la ricerca senza distinzione tra maiuscole e minuscole {#writing-a-failing-test-for-case-insensitive-search}

Per prima cosa aggiungiamo una nuova funzione `search_case_insensitive` alla libreria `minigrep` che verrà chiamata quando la variabile d'ambiente ha un valore. Continueremo a seguire il processo TDD, quindi il primo passo è ancora una volta scrivere un test fallimentare. Aggiungeremo un nuovo test per la nuova funzione `search_case_insensitive` e rinomineremo il nostro vecchio test da `one_result` a `case_sensitive` per chiarire le differenze tra i due test, come mostrato nella Lista 12-20.

<Listing number="12-20" file-name="src/lib.rs" caption="Aggiunta di un nuovo test fallimentare per la funzione senza distinzione tra maiuscole e minuscole che stiamo per aggiungere">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-20/src/lib.rs:here}}
```

</Listing>

Nota che abbiamo modificato anche il `contents` del vecchio test. Abbiamo aggiunto una nuova riga con il testo `"Duct tape."` usando una _D_ maiuscola che non dovrebbe corrispondere alla query `"duct"` quando cerchiamo in modo sensibile alla distinzione tra maiuscole e minuscole. Modificare il vecchio test in questo modo aiuta a garantire che non rompiamo accidentalmente la funzionalità di ricerca sensibile alla distinzione tra maiuscole e minuscole che abbiamo già implementato. Questo test dovrebbe passare ora e dovrebbe continuare a passare mentre lavoriamo sulla ricerca senza distinzione tra maiuscole e minuscole.

Il nuovo test per la ricerca _insensibile_ alla distinzione tra maiuscole e minuscole usa `"rUsT"` come query. Nella funzione `search_case_insensitive` che stiamo per aggiungere, la query `"rUsT"` dovrebbe corrispondere alla riga contenente `"Rust:"` con una _R_ maiuscola e corrispondere alla riga `"Trust me."` anche se entrambe hanno una capitalizzazione diversa dalla query. Questo è il nostro test fallimentare, e fallirà la compilazione perché non abbiamo ancora definito la funzione `search_case_insensitive`. Sentiti libero di aggiungere un'implementazione scheletrica che restituisce sempre un vettore vuoto, simile a come abbiamo fatto per la funzione `search` nella Lista 12-16, per vedere il test compilare e fallire.

### Implementare la funzione `search_case_insensitive` {#implementing-the-search_case_insensitive-function}

La funzione `search_case_insensitive`, mostrata nella Lista 12-21, sarà quasi identica alla funzione `search`. L'unica differenza è che trasformeremo in minuscolo la `query` e ogni `line` in modo che, indipendentemente dalla capitalizzazione degli argomenti di input, avranno la stessa capitalizzazione quando verificheremo se la riga contiene la query.

<Listing number="12-21" file-name="src/lib.rs" caption="Definizione della funzione `search_case_insensitive` per trasformare in minuscolo la query e la riga prima di confrontarle">

```rust,noplayground
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-21/src/lib.rs:here}}
```

</Listing>

Per prima cosa, trasformiamo in minuscolo la stringa `query` e la memorizziamo in una nuova variabile con lo stesso nome, facendo shadowing della `query` originale. Chiamare `to_lowercase` sulla query è necessario affinché, indipendentemente dal fatto che la query dell'utente sia `"rust"`, `"RUST"`, `"Rust"` o `"rUsT"`, tratteremo la query come se fosse `"rust"` e saremo insensibili alla capitalizzazione. Sebbene `to_lowercase` gestisca l'Unicode di base, non sarà accurato al 100 percento. Se stessimo scrivendo un'applicazione reale, vorremmo fare un po' più di lavoro qui, ma questa sezione riguarda le variabili d'ambiente, non l'Unicode, quindi lasceremo le cose così come sono.

Nota che `query` è ora una `String` piuttosto che una stringa slice perché chiamare `to_lowercase` crea nuovi dati piuttosto che fare riferimento a dati esistenti. Supponiamo che la query sia `"rUsT"`, ad esempio: quella stringa slice non contiene una `u` o una `t` minuscole da usare per noi, quindi dobbiamo allocare una nuova `String` contenente `"rust"`. Quando passiamo `query` come argomento al metodo `contains` ora, dobbiamo aggiungere una e commerciale (&) perché la firma di `contains` è definita per accettare una stringa slice.

Successivamente, aggiungiamo una chiamata a `to_lowercase` su ogni `line` per trasformare in minuscolo tutti i caratteri. Ora che abbiamo convertito `line` e `query` in minuscolo, troveremo corrispondenze indipendentemente dalla capitalizzazione della query.

Vediamo se questa implementazione supera i test:

```console
{{#include ../listings/ch12-an-io-project/listing-12-21/output.txt}}
```

Fantastico! Sono passati. Ora chiamiamo la nuova funzione `search_case_insensitive` dalla funzione `run`. Per prima cosa, aggiungeremo un'opzione di configurazione alla struct `Config` per passare tra la ricerca sensibile alla distinzione tra maiuscole e minuscole e quella insensibile. Aggiungere questo campo causerà errori del compilatore perché non stiamo inizializzando questo campo da nessuna parte ancora:

<span class="filename">Nome file: src/main.rs</span>

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-22/src/main.rs:here}}
```

Abbiamo aggiunto il campo `ignore_case` che contiene un Booleano. Successivamente, dobbiamo far sì che la funzione `run` controlli il valore del campo `ignore_case` e lo usi per decidere se chiamare la funzione `search` o la funzione `search_case_insensitive`, come mostrato nella Lista 12-22. Questo ancora non compila.

<Listing number="12-22" file-name="src/main.rs" caption="Chiamata di `search` o `search_case_insensitive` in base al valore in `config.ignore_case`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-22/src/main.rs:there}}
```

</Listing>

Infine, dobbiamo controllare la variabile d'ambiente. Le funzioni per lavorare con le variabili d'ambiente si trovano nel modulo `env` della libreria standard, che è già nell'ambito (scope) in cima a _src/main.rs_. Useremo la funzione `var` dal modulo `env` per controllare se è stato impostato un valore per una variabile d'ambiente chiamata `IGNORE_CASE`, come mostrato nella Lista 12-23.

<Listing number="12-23" file-name="src/main.rs" caption="Controllo di qualsiasi valore in una variabile d'ambiente chiamata `IGNORE_CASE`">

```rust,ignore,noplayground
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-23/src/main.rs:here}}
```

</Listing>

Qui, creiamo una nuova variabile, `ignore_case`. Per impostare il suo valore, chiamiamo la funzione `env::var` e le passiamo il nome della variabile d'ambiente `IGNORE_CASE`. La funzione `env::var` restituisce un `Result` che sarà la variante `Ok` riuscita che contiene il valore della variabile d'ambiente se la variabile d'ambiente è impostata a qualsiasi valore. Restituirà la variante `Err` se la variabile d'ambiente non è impostata.

Stiamo usando il metodo `is_ok` sul `Result` per controllare se la variabile d'ambiente è impostata, il che significa che il programma dovrebbe eseguire una ricerca senza distinzione tra maiuscole e minuscole. Se la variabile d'ambiente `IGNORE_CASE` non è impostata a nulla, `is_ok` restituirà `false` e il programma eseguirà una ricerca sensibile alla distinzione tra maiuscole e minuscole. Non ci interessa il _valore_ della variabile d'ambiente, solo se è impostata o meno, quindi stiamo controllando `is_ok` piuttosto che usare `unwrap`, `expect` o uno degli altri metodi che abbiamo visto su `Result`.

Passiamo il valore nella variabile `ignore_case` all'istanza di `Config` in modo che la funzione `run` possa leggere quel valore e decidere se chiamare `search_case_insensitive` o `search`, come abbiamo implementato nella Lista 12-22.

Proviamolo! Per prima cosa, eseguiremo il nostro programma senza la variabile d'ambiente impostata e con la query `to`, che dovrebbe corrispondere a qualsiasi riga che contiene la parola _to_ tutta in minuscolo:

```console
{{#include ../listings/ch12-an-io-project/listing-12-23/output.txt}}
```

Sembra che funzioni ancora! Ora eseguiamo il programma con `IGNORE_CASE` impostato a `1` ma con la stessa query `to`:

```console
$ IGNORE_CASE=1 cargo run -- to poem.txt
```

Se stai usando PowerShell, dovrai impostare la variabile d'ambiente ed eseguire il programma come comandi separati:

```console
PS> $Env:IGNORE_CASE=1; cargo run -- to poem.txt
```

Questo farà sì che `IGNORE_CASE` persista per il resto della tua sessione della shell. Può essere annullata con il cmdlet `Remove-Item`:

```console
PS> Remove-Item Env:IGNORE_CASE
```

Dovremmo ottenere righe che contengono _to_ che potrebbero avere lettere maiuscole:

<!-- manual-regeneration
cd listings/ch12-an-io-project/listing-12-23
IGNORE_CASE=1 cargo run -- to poem.txt
can't extract because of the environment variable
-->

```console
Are you nobody, too?
How dreary to be somebody!
To tell your name the livelong day
To an admiring bog!
```

Eccellente, abbiamo anche ottenuto righe contenenti _To_! Il nostro programma `minigrep` può ora eseguire ricerche senza distinzione tra maiuscole e minuscole controllate da una variabile d'ambiente. Ora sai come gestire le opzioni impostate utilizzando sia gli argomenti da riga di comando che le variabili d'ambiente.

Alcuni programmi permettono argomenti _e_ variabili d'ambiente per la stessa configurazione. In quei casi, i programmi decidono che uno o l'altro ha la precedenza. Per un altro esercizio da fare da solo, prova a controllare la sensibilità alla distinzione tra maiuscole e minuscole tramite un argomento da riga di comando o una variabile d'ambiente. Decidi se l'argomento da riga di comando o la variabile d'ambiente dovrebbe avere la precedenza se il programma viene eseguito con uno impostato per essere sensibile alla distinzione tra maiuscole e minuscole e l'altro impostato per ignorarla.

Il modulo `std::env` contiene molte altre funzionalità utili per gestire le variabili d'ambiente: consulta la sua documentazione per vedere cosa è disponibile.
