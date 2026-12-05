<!-- Old headings. Do not remove or links may break. -->

<a id="using-message-passing-to-transfer-data-between-threads"></a>

## Trasferire dati tra thread con il passaggio di messaggi {#transfer-data-between-threads-with-message-passing}

Un approccio sempre più popolare per garantire una concorrenza sicura è il passaggio di messaggi, in cui i thread o gli attori comunicano inviandosi reciprocamente messaggi contenenti dati. Ecco l'idea riassunta in uno slogan dalla [documentazione del linguaggio Go](https://golang.org/doc/effective_go.html#concurrency): “Non comunicare condividendo la memoria; invece, condividi la memoria comunicando.”

Per realizzare la concorrenza tramite invio di messaggi, la libreria standard di Rust fornisce un'implementazione dei canali. Un _canale_ è un concetto di programmazione generale tramite il quale i dati vengono inviati da un thread a un altro.

Puoi immaginare un canale nella programmazione come un canale d'acqua direzionale, come un ruscello o un fiume. Se metti qualcosa come un papero di gomma in un fiume, viaggerà a valle fino alla fine del corso d'acqua.

Un canale ha due metà: un trasmettitore e un ricevitore. La metà del trasmettitore è la posizione a monte dove metti il papero di gomma nel fiume, e la metà del ricevitore è dove il papero di gomma arriva a valle. Una parte del tuo codice chiama i metodi sul trasmettitore con i dati che vuoi inviare, e un'altra parte controlla l'estremità ricevente per i messaggi in arrivo. Si dice che un canale è _chiuso_ se una delle due metà, trasmettitore o ricevitore, viene eliminata (dropped).

Qui, lavoreremo fino a un programma che ha un thread per generare valori e inviarli attraverso un canale, e un altro thread che riceverà i valori e li stamperà. Invieremo semplici valori tra i thread usando un canale per illustrare la funzionalità. Una volta che avrai familiarizzato con la tecnica, potrai usare i canali per qualsiasi thread che debba comunicare con gli altri, come un sistema di chat o un sistema in cui molti thread eseguono parti di un calcolo e inviano le parti a un thread che aggrega i risultati.

Prima, nella Lista 16-6, creeremo un canale ma non faremo nulla con esso. Nota che questo non compilerà ancora perché Rust non può capire che tipo di valori vogliamo inviare attraverso il canale.

<Listing number="16-6" file-name="src/main.rs" caption="Creare un canale e assegnare le due metà a `tx` e `rx`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-06/src/main.rs}}
```

</Listing>

Creiamo un nuovo canale usando la funzione `mpsc::channel`; `mpsc` sta per _multiple producer, single consumer_ (produttore multiplo, consumatore singolo). In breve, il modo in cui la libreria standard di Rust implementa i canali significa che un canale può avere più estremità di _invio_ che producono valori ma solo un'estremità di _ricezione_ che consuma quei valori. Immagina più ruscelli che confluiscono in un grande fiume: tutto ciò che viene inviato attraverso uno qualsiasi dei ruscelli finirà in un unico fiume alla fine. Per ora inizieremo con un singolo produttore, ma aggiungeremo più produttori quando faremo funzionare questo esempio.

La funzione `mpsc::channel` restituisce una tupla, il cui primo elemento è l'estremità di invio—il trasmettitore—e il cui secondo elemento è l'estremità di ricezione—il ricevitore. Le abbreviazioni `tx` e `rx` sono tradizionalmente usate in molti campi per _transmitter_ (trasmettitore) e _receiver_ (ricevitore), rispettivamente, quindi nominiamo le nostre variabili così per indicare ciascuna estremità. Stiamo usando un'istruzione `let` con un pattern che destruttura le tuple; discuteremo l'uso dei pattern nelle istruzioni `let` e della destrutturazione nel Capitolo 19. Per ora, sappi che usare un'istruzione `let` in questo modo è un approccio conveniente per estrarre i pezzi della tupla restituita da `mpsc::channel`.

Spostiamo l'estremità di trasmissione in un thread generato (spawned) e facciamogli inviare una stringa in modo che il thread generato comunichi con il thread principale, come mostrato nella Lista 16-7. Questo è come mettere un papero di gomma nel fiume a monte o inviare un messaggio di chat da un thread a un altro.

<Listing number="16-7" file-name="src/main.rs" caption='Moving `tx` to a spawned thread and sending `"hi"`'>

```rust
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-07/src/main.rs}}
```

</Listing>

Ancora una volta, stiamo usando `thread::spawn` per creare un nuovo thread e poi usando `move` per spostare `tx` nella closure in modo che il thread generato possieda `tx`. Il thread generato deve possedere il trasmettitore per poter inviare messaggi attraverso il canale.

Il trasmettitore ha un metodo `send` che accetta il valore che vogliamo inviare. Il metodo `send` restituisce un tipo `Result<T, E>`, quindi se il ricevitore è già stato eliminato e non c'è nessun posto dove inviare un valore, l'operazione di invio restituirà un errore. In questo esempio, stiamo chiamando `unwrap` per andare in panic in caso di errore. Ma in un'applicazione reale, lo gestiremmo correttamente: torna al Capitolo 9 per rivedere le strategie per una corretta gestione degli errori.

Nella Lista 16-8, otterremo il valore dal ricevitore nel thread principale. Questo è come recuperare il papero di gomma dall'acqua alla fine del fiume o ricevere un messaggio di chat.

<Listing number="16-8" file-name="src/main.rs" caption='Receiving the value `"hi"` in the main thread and printing it'>

```rust
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-08/src/main.rs}}
```

</Listing>

Il ricevitore ha due metodi utili: `recv` e `try_recv`. Stiamo usando `recv`, abbreviazione di _receive_ (ricevere), che bloccherà l'esecuzione del thread principale e attenderà fino a quando un valore non viene inviato attraverso il canale. Una volta che un valore viene inviato, `recv` lo restituirà in un `Result<T, E>`. Quando il trasmettitore si chiude, `recv` restituirà un errore per segnalare che non arriveranno più valori.

Il metodo `try_recv` non blocca, ma restituirà invece immediatamente un `Result<T, E>`: un valore `Ok` contenente un messaggio se uno è disponibile e un valore `Err` se non ci sono messaggi questa volta. Usare `try_recv` è utile se questo thread ha altro lavoro da fare mentre aspetta i messaggi: potremmo scrivere un ciclo che chiama `try_recv` ogni tanto, gestisce un messaggio se uno è disponibile, e altrimenti fa altro lavoro per un po' prima di controllare di nuovo.

Abbiamo usato `recv` in questo esempio per semplicità; non abbiamo altro lavoro per il thread principale da fare oltre ad aspettare i messaggi, quindi bloccare il thread principale è appropriato.

Quando eseguiamo il codice nella Lista 16-8, vedremo il valore stampato dal thread principale:

<!-- Not extracting output because changes to this output aren't significant;
the changes are likely to be due to the threads running differently rather than
changes in the compiler -->

```text
Got: hi
```

Perfetto!

<!-- Old headings. Do not remove or links may break. -->

<a id="channels-and-ownership-transference"></a>

### Trasferire l'ownership attraverso i canali {#transferring-ownership-through-channels}

Le regole di ownership svolgono un ruolo vitale nell'invio di messaggi perché ti aiutano a scrivere codice concorrente sicuro. Prevenire gli errori nella programmazione concorrente è il vantaggio di pensare all'ownership in tutti i tuoi programmi Rust. Facciamo un esperimento per mostrare come canali e ownership lavorano insieme per prevenire problemi: proveremo a usare un valore `val` nel thread generato _dopo_ averlo inviato attraverso il canale. Prova a compilare il codice nella Lista 16-9 per vedere perché questo codice non è permesso.

<Listing number="16-9" file-name="src/main.rs" caption="Tentare di usare `val` dopo averlo inviato attraverso il canale">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-09/src/main.rs}}
```

</Listing>

Qui, proviamo a stampare `val` dopo averlo inviato attraverso il canale tramite `tx.send`. Permetterlo sarebbe una cattiva idea: una volta che il valore è stato inviato a un altro thread, quel thread potrebbe modificarlo o eliminarlo prima che noi proviamo a usare di nuovo il valore. Potenzialmente, le modifiche dell'altro thread potrebbero causare errori o risultati inaspettati a causa di dati incoerenti o inesistenti. Tuttavia, Rust ci dà un errore se proviamo a compilare il codice nella Lista 16-9:

```console
{{#include ../listings/ch16-fearless-concurrency/listing-16-09/output.txt}}
```

Il nostro errore di concorrenza ha causato un errore in fase di compilazione. La funzione `send` prende l'ownership del suo parametro, e quando il valore viene spostato, il ricevitore ne prende l'ownership. Questo ci impedisce di usare accidentalmente il valore di nuovo dopo l'invio; il sistema di ownership verifica che tutto sia a posto.

<!-- Old headings. Do not remove or links may break. -->

<a id="sending-multiple-values-and-seeing-the-receiver-waiting"></a>

### Inviare più valori {#sending-multiple-values}

Il codice nella Lista 16-8 è stato compilato ed eseguito, ma non ci ha mostrato chiaramente che due thread separati stavano parlando tra loro attraverso il canale.

Nella Lista 16-10, abbiamo apportato alcune modifiche che dimostreranno che il codice nella Lista 16-8 è in esecuzione in modo concorrente: il thread generato ora invierà più messaggi e farà una pausa di un secondo tra ogni messaggio.

<Listing number="16-10" file-name="src/main.rs" caption="Inviare più messaggi e fare una pausa tra ciascuno">

```rust,noplayground
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-10/src/main.rs}}
```

</Listing>

Questa volta, il thread generato ha un vettore di stringhe che vogliamo inviare al thread principale. Iteriamo su di esse, inviandole una per una, e facciamo una pausa tra ciascuna chiamando la funzione `thread::sleep` con un valore `Duration` di un secondo.

Nel thread principale, non stiamo più chiamando esplicitamente la funzione `recv`: invece, stiamo trattando `rx` come un iteratore. Per ogni valore ricevuto, lo stampiamo. Quando il canale è chiuso, l'iterazione terminerà.

Eseguendo il codice nella Lista 16-10, dovresti vedere il seguente output con una pausa di un secondo tra ogni riga:

<!-- Not extracting output because changes to this output aren't significant;
the changes are likely to be due to the threads running differently rather than
changes in the compiler -->

```text
Got: hi
Got: from
Got: the
Got: thread
```

Poiché non abbiamo alcun codice che fa pause o ritardi nel ciclo `for` nel thread principale, possiamo dire che il thread principale sta aspettando di ricevere valori dal thread generato.

<!-- Old headings. Do not remove or links may break. -->

<a id="creating-multiple-producers-by-cloning-the-transmitter"></a>

### Creare più produttori {#creating-multiple-producers}

Prima abbiamo menzionato che `mpsc` era un acronimo per _multiple producer, single consumer_. Mettiamo `mpsc` in uso ed espandiamo il codice nella Lista 16-10 per creare più thread che inviano tutti valori allo stesso ricevitore. Possiamo farlo clonando il trasmettitore, come mostrato nella Lista 16-11.

<Listing number="16-11" file-name="src/main.rs" caption="Inviare più messaggi da più produttori">

```rust,noplayground
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-11/src/main.rs:here}}
```

</Listing>

Questa volta, prima di creare il primo thread generato, chiamiamo `clone` sul trasmettitore. Questo ci darà un nuovo trasmettitore che possiamo passare al primo thread generato. Passiamo il trasmettitore originale a un secondo thread generato. Questo ci dà due thread, ciascuno dei quali invia messaggi diversi all'unico ricevitore.

Quando esegui il codice, il tuo output dovrebbe assomigliare a questo:

<!-- Not extracting output because changes to this output aren't significant;
the changes are likely to be due to the threads running differently rather than
changes in the compiler -->

```text
Got: hi
Got: more
Got: from
Got: messages
Got: for
Got: the
Got: thread
Got: you
```

Potresti vedere i valori in un ordine diverso, a seconda del tuo sistema. Questo è ciò che rende la concorrenza interessante così come difficile. Se sperimenti con `thread::sleep`, dandogli vari valori nei diversi thread, ogni esecuzione sarà più non deterministica e creerà un output diverso ogni volta.

Ora che abbiamo visto come funzionano i canali, diamo un'occhiata a un diverso metodo di concorrenza.

{{#quiz ../quizzes/ch16-02-message-passing.toml}}
