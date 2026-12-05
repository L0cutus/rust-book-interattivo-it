## Creare un server web a thread singolo {#building-a-single-threaded-web-server}

Inizieremo facendo funzionare un server web a thread singolo. Prima di iniziare, diamo un’occhiata a una rapida panoramica dei protocolli coinvolti nella creazione di server web. I dettagli di questi protocolli sono oltre l’ambito (scope) di questo libro, ma una breve panoramica ti fornirà le informazioni necessarie.

I due protocolli principali coinvolti nei server web sono l'_Hypertext Transfer Protocol_ _(HTTP)_ e il _Transmission Control Protocol_ _(TCP)_. Entrambi i protocolli sono protocolli _richiesta-risposta_, il che significa che un _client_ inizia le richieste e un _server_ ascolta le richieste e fornisce una risposta al client. I contenuti di queste richieste e risposte sono definiti dai protocolli.

TCP è il protocollo di livello inferiore che descrive i dettagli di come le informazioni passano da un server a un altro, ma non specifica quali siano tali informazioni. HTTP si basa su TCP definendo i contenuti delle richieste e delle risposte. È tecnicamente possibile usare HTTP con altri protocolli, ma nella stragrande maggioranza dei casi, HTTP invia i suoi dati tramite TCP. Lavoreremo con i byte grezzi delle richieste e risposte TCP e HTTP.

### Ascoltare la connessione TCP {#listening-to-the-tcp-connection}

Il nostro server web deve ascoltare una connessione TCP, quindi questa è la prima parte su cui lavoreremo. La libreria standard offre un modulo `std::net` che ci permette di farlo. Creiamo un nuovo progetto nel modo usuale:

```console
$ cargo new hello
     Created binary (application) `hello` project
$ cd hello
```

Ora inserisci il codice nella Lista 21-1 in _src/main.rs_ per iniziare. Questo codice ascolterà all’indirizzo locale `127.0.0.1:7878` per i flussi TCP in ingresso. Quando riceve un flusso in ingresso, stamperà `Connection established!`.

<Listing number="21-1" file-name="src/main.rs" caption="Ascoltare i flussi in ingresso e stampare un messaggio quando ne riceviamo uno">

```rust,no_run
{{#rustdoc_include ../listings/ch21-web-server/listing-21-01/src/main.rs}}
```

</Listing>

Usando `TcpListener`, possiamo ascoltare le connessioni TCP all’indirizzo `127.0.0.1:7878`. Nell’indirizzo, la sezione prima dei due punti è un indirizzo IP che rappresenta il tuo computer (è lo stesso su ogni computer e non rappresenta specificamente il computer degli autori), e `7878` è la porta. Abbiamo scelto questa porta per due motivi: HTTP non è normalmente accettato su questa porta, quindi è improbabile che il nostro server vada in conflitto con qualsiasi altro server web in esecuzione sulla tua macchina, e 7878 è _rust_ digitato su un telefono.

La funzione `bind` in questo scenario funziona come la funzione `new` in quanto restituirà una nuova istanza di `TcpListener`. La funzione si chiama `bind` perché, nel networking, connettersi a una porta per ascoltare è noto come “binding to a port” (associarsi a una porta).

La funzione `bind` restituisce un `Result<T, E>`, il che indica che è possibile che il binding fallisca, ad esempio, se eseguissimo due istanze del nostro programma e avessimo quindi due programmi che ascoltano sulla stessa porta. Poiché stiamo scrivendo un server di base solo per scopi didattici, non ci preoccuperemo di gestire questo tipo di errori; invece, usiamo `unwrap` per fermare il programma se si verificano errori.

Il metodo `incoming` su `TcpListener` restituisce un iteratore che ci fornisce una sequenza di flussi (più specificamente, flussi di tipo `TcpStream`). Un singolo _flusso_ rappresenta una connessione aperta tra il client e il server. _Connessione_ è il nome dato all’intero processo di richiesta e risposta in cui un client si connette al server, il server genera una risposta e il server chiude la connessione. Pertanto, leggeremo dal `TcpStream` per vedere cosa ha inviato il client e poi scriveremo la nostra risposta sul flusso per inviare i dati al client. Nel complesso, questo ciclo `for` elaborerà ogni connessione a turno e produrrà una serie di flussi da gestire.

Per ora, la nostra gestione del flusso consiste nel chiamare `unwrap` per terminare il nostro programma se il flusso presenta errori; se non ci sono errori, il programma stampa un messaggio. Aggiungeremo più funzionalità per il caso di successo nella prossima lista. Il motivo per cui potremmo ricevere errori dal metodo `incoming` quando un client si connette al server è che non stiamo effettivamente iterando sulle connessioni. Invece, stiamo iterando sui _tentativi di connessione_. La connessione potrebbe non avere successo per una serie di motivi, molti dei quali specifici del sistema operativo. Ad esempio, molti sistemi operativi hanno un limite al numero di connessioni aperte simultanee che possono supportare; i nuovi tentativi di connessione oltre quel numero produrranno un errore finché alcune delle connessioni aperte non verranno chiuse.

Proviamo a eseguire questo codice! Invoca `cargo run` nel terminale e poi carica _127.0.0.1:7878_ in un browser web. Il browser dovrebbe mostrare un messaggio di errore come “Connection reset” perché il server non sta attualmente inviando dati. Ma quando guardi il tuo terminale, dovresti vedere diversi messaggi che sono stati stampati quando il browser si è connesso al server!

```text
     Running `target/debug/hello`
Connection established!
Connection established!
Connection established!
```

A volte vedrai più messaggi stampati per una singola richiesta del browser; il motivo potrebbe essere che il browser sta facendo una richiesta per la pagina così come una richiesta per altre risorse, come l’icona _favicon.ico_ che appare nella scheda del browser.

Potrebbe anche essere che il browser stia cercando di connettersi al server più volte perché il server non risponde con alcun dato. Quando `stream` esce dall’ambito (scope) e viene eliminato alla fine del ciclo, la connessione viene chiusa come parte dell’implementazione di `drop`. I browser a volte gestiscono le connessioni chiuse ritentando, perché il problema potrebbe essere temporaneo.

I browser a volte aprono anche più connessioni al server senza inviare alcuna richiesta in modo che, se in seguito *dovessero* inviare richieste, queste possano avvenire più rapidamente. Quando ciò accade, il nostro server vedrà ogni connessione, indipendentemente dal fatto che ci siano richieste su quella connessione. Molte versioni dei browser basati su Chrome fanno questo, ad esempio; puoi disabilitare quell’ottimizzazione usando la modalità di navigazione in incognito o usando un browser diverso.

Il fattore importante è che abbiamo ottenuto con successo un handle per una connessione TCP!

Ricorda di fermare il programma premendo <kbd>ctrl</kbd>-<kbd>C</kbd> quando hai finito di eseguire una particolare versione del codice. Poi, riavvia il programma invocando il comando `cargo run` dopo aver apportato ogni serie di modifiche al codice per assicurarti di eseguire il codice più recente.

### Leggere la richiesta {#reading-the-request}

Implementiamo la funzionalità per leggere la richiesta dal browser! Per separare le preoccupazioni di ottenere prima una connessione e poi intraprendere un’azione con la connessione, avvieremo una nuova funzione per elaborare le connessioni. In questa nuova funzione `handle_connection`, leggeremo i dati dal flusso TCP e li stamperemo in modo da poter vedere i dati inviati dal browser. Modifica il codice per farlo assomigliare alla Lista 21-2.

<Listing number="21-2" file-name="src/main.rs" caption="Leggere dal `TcpStream` e stampare i dati">

```rust,no_run
{{#rustdoc_include ../listings/ch21-web-server/listing-21-02/src/main.rs}}
```

</Listing>

Portiamo `std::io::BufReader` e `std::io::prelude` nell’ambito (scope) per accedere a trait e tipi che ci permettono di leggere e scrivere sul flusso. Nel ciclo `for` nella funzione `main`, invece di stampare un messaggio che dice che abbiamo effettuato una connessione, ora chiamiamo la nuova funzione `handle_connection` e passiamo il `stream` ad essa.

Nella funzione `handle_connection`, creiamo una nuova istanza di `BufReader` che avvolge un riferimento al `stream`. Il `BufReader` aggiunge buffering gestendo per noi le chiamate ai metodi del trait `std::io::Read`.

Creiamo una variabile chiamata `http_request` per raccogliere le righe della richiesta che il browser invia al nostro server. Indichiamo che vogliamo raccogliere queste righe in un vettore aggiungendo l’annotazione di tipo `Vec<_>`.

`BufReader` implementa il trait `std::io::BufRead`, che fornisce il metodo `lines`. Il metodo `lines` restituisce un iteratore di `Result<String,
std::io::Error>` dividendo il flusso di dati ogni volta che vede un byte di nuova riga. Per ottenere ogni `String`, usiamo `map` e `unwrap` su ogni `Result`. Il `Result` potrebbe essere un errore se i dati non sono UTF-8 validi o se c’è stato un problema nella lettura dal flusso. Di nuovo, un programma di produzione dovrebbe gestire questi errori in modo più elegante, ma scegliamo di fermare il programma nel caso di errore per semplicità.

Il browser segnala la fine di una richiesta HTTP inviando due caratteri di nuova riga consecutivi, quindi per ottenere una richiesta dal flusso, prendiamo righe fino a quando non otteniamo una riga che è la stringa vuota. Una volta raccolte le righe nel vettore, le stampiamo usando la formattazione di debug carina in modo da poter dare un’occhiata alle istruzioni che il browser web sta inviando al nostro server.

Proviamo questo codice! Avvia il programma e fai una richiesta in un browser web di nuovo. Nota che otterremo ancora una pagina di errore nel browser, ma l’output del nostro programma nel terminale ora assomiglierà a questo:

<!-- manual-regeneration
cd listings/ch21-web-server/listing-21-02
cargo run
make a request to 127.0.0.1:7878
Can't automate because the output depends on making requests
-->

```console
$ cargo run
   Compiling hello v0.1.0 (file:///projects/hello)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.42s
     Running `target/debug/hello`
Request: [
    "GET / HTTP/1.1",
    "Host: 127.0.0.1:7878",
    "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:99.0) Gecko/20100101 Firefox/99.0",
    "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language: en-US,en;q=0.5",
    "Accept-Encoding: gzip, deflate, br",
    "DNT: 1",
    "Connection: keep-alive",
    "Upgrade-Insecure-Requests: 1",
    "Sec-Fetch-Dest: document",
    "Sec-Fetch-Mode: navigate",
    "Sec-Fetch-Site: none",
    "Sec-Fetch-User: ?1",
    "Cache-Control: max-age=0",
]
```

A seconda del tuo browser, potresti ottenere un output leggermente diverso. Ora che stampiamo i dati della richiesta, possiamo vedere perché otteniamo più connessioni da una singola richiesta del browser guardando il percorso dopo `GET` nella prima riga della richiesta. Se le connessioni ripetute stanno tutte richiedendo _/, sappiamo che il browser sta cercando di recuperare _/ ripetutamente perché non sta ottenendo una risposta dal nostro programma.

Analizziamo questi dati della richiesta per capire cosa sta chiedendo il browser al nostro programma.

<!-- Old headings. Do not remove or links may break. -->

<a id="a-closer-look-at-an-http-request"></a>
<a id="looking-closer-at-an-http-request"></a>

### Guardare più da vicino una richiesta HTTP {#looking-more-closely-at-an-http-request}

HTTP è un protocollo basato su testo e una richiesta ha questo formato:

```text
Method Request-URI HTTP-Version CRLF
headers CRLF
message-body
```

La prima riga è la _riga di richiesta_ che contiene informazioni su ciò che il client sta richiedendo. La prima parte della riga di richiesta indica il metodo utilizzato, come `GET` o `POST`, che descrive come il client sta effettuando questa richiesta. Il nostro client ha usato una richiesta `GET`, il che significa che sta chiedendo informazioni.

La parte successiva della riga di richiesta è _/, che indica l'_uniform resource identifier_ _(URI)_ che il client sta richiedendo: un URI è quasi, ma non proprio, la stessa cosa di un _uniform resource locator_ _(URL)_. La differenza tra URI e URL non è importante per i nostri scopi in questo capitolo, ma la specifica HTTP usa il termine _URI_, quindi possiamo semplicemente sostituire mentalmente _URL_ con _URI_ qui.

L’ultima parte è la versione HTTP che il client usa, e poi la riga di richiesta termina con una sequenza CRLF. (_CRLF_ sta per _carriage return_ e _line feed_, che sono termini dell’era delle macchine da scrivere!) La sequenza CRLF può anche essere scritta come `\r\n`, dove `\r` è un carriage return e `\n` è un line feed. La _sequenza CRLF_ separa la riga di richiesta dal resto dei dati della richiesta. Nota che quando la CRLF viene stampata, vediamo l’inizio di una nuova riga piuttosto che `\r\n`.

Guardando i dati della riga di richiesta che abbiamo ricevuto eseguendo il nostro programma finora, vediamo che `GET` è il metodo, _/ è la URI della richiesta, e `HTTP/1.1` è la versione.

Dopo la riga di richiesta, le righe rimanenti che iniziano da `Host:` in poi sono header. Le richieste `GET` non hanno corpo.

Prova a fare una richiesta da un browser diverso o richiedi un indirizzo diverso, come _127.0.0.1:7878/test_, per vedere come cambiano i dati della richiesta.

Ora che sappiamo cosa sta chiedendo il browser, inviamo alcuni dati!

### Scrivere una risposta {#writing-a-response}

Implementeremo l’invio di dati in risposta a una richiesta del client. Le risposte hanno il seguente formato:

```text
HTTP-Version Status-Code Reason-Phrase CRLF
headers CRLF
message-body
```

La prima riga è una _riga di stato_ che contiene la versione HTTP usata nella risposta, un codice di stato numerico che riassume il risultato della richiesta e una frase di motivo che fornisce una descrizione testuale del codice di stato. Dopo la sequenza CRLF ci sono eventuali header, un’altra sequenza CRLF e il corpo della risposta.

Ecco un esempio di risposta che usa la versione HTTP 1.1 e ha un codice di stato di 200, una frase di motivo OK, nessun header e nessun corpo:

```text
HTTP/1.1 200 OK\r\n\r\n
```

Il codice di stato 200 è la risposta standard di successo. Il testo è una minuscola risposta HTTP di successo. Scriviamo questo sul flusso come nostra risposta a una richiesta riuscita! Dalla funzione `handle_connection`, rimuovi il `println!` che stampava i dati della richiesta e sostituiscilo con il codice nella Lista 21-3.

<Listing number="21-3" file-name="src/main.rs" caption="Scrivere una minuscola risposta HTTP di successo sul flusso">

```rust,no_run
{{#rustdoc_include ../listings/ch21-web-server/listing-21-03/src/main.rs:here}}
```

</Listing>

La prima nuova riga definisce la variabile `response` che contiene i dati del messaggio di successo. Poi, chiamiamo `as_bytes` sulla nostra `response` per convertire i dati della stringa in byte. Il metodo `write_all` su `stream` prende un `&[u8]` e invia quei byte direttamente giù per la connessione. Poiché l’operazione `write_all` potrebbe fallire, usiamo `unwrap` su qualsiasi risultato di errore come prima. Di nuovo, in un’applicazione reale, aggiungeresti la gestione degli errori qui.

Con queste modifiche, eseguiamo il nostro codice e facciamo una richiesta. Non stiamo più stampando alcun dato sul terminale, quindi non vedremo alcun output oltre a quello di Cargo. Quando carichi _127.0.0.1:7878_ in un browser web, dovresti ottenere una pagina vuota invece di un errore. Hai appena codificato a mano la ricezione di una richiesta HTTP e l’invio di una risposta!

### Restituire HTML reale {#returning-real-html}

Implementiamo la funzionalità per restituire più di una pagina vuota. Crea il nuovo file _hello.html_ nella radice della directory del tuo progetto, non nella directory _src_. Puoi inserire qualsiasi HTML tu voglia; la Lista 21-4 mostra una possibilità.

<Listing number="21-4" file-name="hello.html" caption="Un file HTML di esempio da restituire in una risposta">

```html
{{#include ../listings/ch21-web-server/listing-21-05/hello.html}}
```

</Listing>

Questo è un documento HTML5 minimale con un’intestazione e del testo. Per restituirlo dal server quando viene ricevuta una richiesta, modificheremo `handle_connection` come mostrato nella Lista 21-5 per leggere il file HTML, aggiungerlo alla risposta come corpo e inviarlo.

<Listing number="21-5" file-name="src/main.rs" caption="Inviare il contenuto di *hello.html* come corpo della risposta">

```rust,no_run
{{#rustdoc_include ../listings/ch21-web-server/listing-21-05/src/main.rs:here}}
```

</Listing>

Abbiamo aggiunto `fs` all’istruzione `use` per portare il modulo del filesystem della libreria standard nell’ambito (scope). Il codice per leggere il contenuto di un file in una stringa dovrebbe sembrarti familiare; lo abbiamo usato quando abbiamo letto il contenuto di un file per il nostro progetto I/O nella Lista 12-4.

Successivamente, usiamo `format!` per aggiungere il contenuto del file come corpo della risposta di successo. Per garantire una risposta HTTP valida, aggiungiamo l’header `Content-Length`, che è impostato alla dimensione del nostro corpo della risposta—in questo caso, la dimensione di `hello.html`.

Esegui questo codice con `cargo run` e carica _127.0.0.1:7878_ nel tuo browser; dovresti vedere il tuo HTML renderizzato!

Attualmente, stiamo ignorando i dati della richiesta in `http_request` e stiamo semplicemente restituendo il contenuto del file HTML incondizionatamente. Ciò significa che se provi a richiedere _127.0.0.1:7878/something-else_ nel tuo browser, otterrai comunque questa stessa risposta HTML. Al momento, il nostro server è molto limitato e non fa ciò che fanno la maggior parte dei server web. Vogliamo personalizzare le nostre risposte in base alla richiesta e inviare indietro il file HTML solo per una richiesta ben formata a _/.

### Validare la richiesta e rispondere selettivamente {#validating-the-request-and-selectively-responding}

Attualmente, il nostro server web restituirà l’HTML nel file indipendentemente da ciò che il client ha richiesto. Aggiungiamo la funzionalità per verificare che il browser stia richiedendo _/ prima di restituire il file HTML e per restituire un errore se il browser richiede qualcos’altro. Per questo dobbiamo modificare `handle_connection`, come mostrato nella Lista 21-6. Questo nuovo codice controlla il contenuto della richiesta ricevuta rispetto a come sappiamo che appare una richiesta per _/ e aggiunge blocchi `if` e `else` per trattare le richieste in modo diverso.

<Listing number="21-6" file-name="src/main.rs" caption="Gestire le richieste a */* in modo diverso dalle altre richieste">

```rust,no_run
{{#rustdoc_include ../listings/ch21-web-server/listing-21-06/src/main.rs:here}}
```

</Listing>

Guarderemo solo la prima riga della richiesta HTTP, quindi piuttosto che leggere l’intera richiesta in un vettore, chiamiamo `next` per ottenere il primo elemento dall’iteratore. Il primo `unwrap` si occupa dell’`Option` e ferma il programma se l’iteratore non ha elementi. Il secondo `unwrap` gestisce il `Result` e ha lo stesso effetto dell’`unwrap` che era nella `map` aggiunta nella Lista 21-2.

Successivamente, controlliamo la `request_line` per vedere se è uguale alla riga di richiesta di una richiesta GET al percorso _/. Se lo è, il blocco `if` restituisce il contenuto del nostro file HTML.

Se la `request_line` _non_ è uguale alla richiesta GET al percorso _/, significa che abbiamo ricevuto qualche altra richiesta. Aggiungeremo codice al blocco `else` tra poco per rispondere a tutte le altre richieste.

Esegui questo codice ora e richiedi _127.0.0.1:7878_; dovresti ottenere l’HTML in _hello.html_. Se fai qualsiasi altra richiesta, come _127.0.0.1:7878/something-else_, otterrai un errore di connessione come quelli che hai visto quando eseguivi il codice nella Lista 21-1 e nella Lista 21-2.

Ora aggiungiamo il codice nella Lista 21-7 al blocco `else` per restituire una risposta con il codice di stato 404, che segnala che il contenuto per la richiesta non è stato trovato. Restituiremo anche un po’ di HTML per una pagina da renderizzare nel browser indicando la risposta all’utente finale.

<Listing number="21-7" file-name="src/main.rs" caption="Rispondere con il codice di stato 404 e una pagina di errore se è stato richiesto qualcosa di diverso da */*">

```rust,no_run
{{#rustdoc_include ../listings/ch21-web-server/listing-21-07/src/main.rs:here}}
```

</Listing>

Qui, la nostra risposta ha una riga di stato con il codice di stato 404 e la frase di motivo `NOT FOUND`. Il corpo della risposta sarà l’HTML nel file _404.html_. Dovrai creare un file _404.html_ accanto a _hello.html_ per la pagina di errore; di nuovo, sentiti libero di usare qualsiasi HTML tu voglia, o usa l’HTML di esempio nella Lista 21-8.

<Listing number="21-8" file-name="404.html" caption="Contenuto di esempio per la pagina da inviare indietro con qualsiasi risposta 404">

```html
{{#include ../listings/ch21-web-server/listing-21-07/404.html}}
```

</Listing>

Con queste modifiche, esegui di nuovo il tuo server. Richiedere _127.0.0.1:7878_ dovrebbe restituire il contenuto di _hello.html_, e qualsiasi altra richiesta, come _127.0.0.1:7878/foo_, dovrebbe restituire l’HTML di errore da _404.html_.

<!-- Old headings. Do not remove or links may break. -->

<a id="a-touch-of-refactoring"></a>

### Refactoring {#refactoring}

Al momento, i blocchi `if` e `else` hanno molta ripetizione: stanno entrambi leggendo file e scrivendo il contenuto dei file sul flusso. Le uniche differenze sono la riga di stato e il nome del file. Rendiamo il codice più conciso estraendo quelle differenze in righe `if` e `else` separate che assegneranno i valori della riga di stato e del nome del file a variabili; possiamo poi usare quelle variabili incondizionatamente nel codice per leggere il file e scrivere la risposta. La Lista 21-9 mostra il codice risultante dopo aver sostituito i grandi blocchi `if` e `else`.

<Listing number="21-9" file-name="src/main.rs" caption="Refactoring dei blocchi `if` e `else` per contenere solo il codice che differisce tra i due casi">

```rust,no_run
{{#rustdoc_include ../listings/ch21-web-server/listing-21-09/src/main.rs:here}}
```

</Listing>

Ora i blocchi `if` e `else` restituiscono solo i valori appropriati per la riga di stato e il nome del file in una tupla; usiamo poi la destrutturazione per assegnare questi due valori a `status_line` e `filename` usando un pattern nell’istruzione `let`, come discusso nel Capitolo 19.

Il codice precedentemente duplicato è ora fuori dai blocchi `if` e `else` e usa le variabili `status_line` e `filename`. Questo rende più facile vedere la differenza tra i due casi, e significa che abbiamo solo un posto da aggiornare nel codice se vogliamo cambiare come funzionano la lettura del file e la scrittura della risposta. Il comportamento del codice nella Lista 21-9 sarà lo stesso di quello nella Lista 21-7.

Fantastico! Ora abbiamo un semplice server web in circa 40 righe di codice Rust che risponde a una richiesta con una pagina di contenuto e risponde a tutte le altre richieste con una risposta 404.

Attualmente, il nostro server gira in un singolo thread, il che significa che può servire solo una richiesta alla volta. Esaminiamo come questo possa essere un problema simulando alcune richieste lente. Poi, lo sistemeremo in modo che il nostro server possa gestire più richieste contemporaneamente.
