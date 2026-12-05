<!-- Old headings. Do not remove or links may break. -->

<a id="writing-error-messages-to-standard-error-instead-of-standard-output"></a>

## Reindirizzare gli errori verso lo standard error {#redirecting-errors-to-standard-error}

Al momento, scriviamo tutta la nostra uscita nel terminale usando la macro
`println!`. Nella maggior parte dei terminali, esistono due tipi di uscita:
l'_uscita standard_ (`stdout`) per le informazioni generali e l'_errore
standard_ (`stderr`) per i messaggi di errore. Questa distinzione consente agli
utenti di scegliere di reindirizzare l'uscita corretta di un programma a un
file, continuando comunque a stampare i messaggi di errore sullo schermo.

La macro `println!` è in grado di stampare solo sull'uscita standard, quindi
dobbiamo usare qualcos'altro per stampare sull'errore standard.

### Verificare dove vengono scritti gli errori {#checking-where-errors-are-written}

Prima di tutto, osserviamo come il contenuto stampato da `minigrep` viene
attualmente scritto sull'uscita standard, inclusi eventuali messaggi di errore
che vorremmo invece scrivere sull'errore standard. Lo faremo reindirizzando il
flusso di uscita standard a un file, causando intenzionalmente un errore. Non
reindirizzeremo il flusso di errore standard, quindi qualsiasi contenuto inviato
all'errore standard continuerà a essere visualizzato sullo schermo.

Ci si aspetta che i programmi da riga di comando inviino i messaggi di errore al
flusso di errore standard, così da poter ancora vedere i messaggi di errore sullo
schermo anche se reindirizziamo il flusso di uscita standard a un file. Il nostro
programma non si comporta attualmente in modo corretto: stiamo per vedere che
salva l'uscita dei messaggi di errore in un file invece!

Per dimostrare questo comportamento, eseguiremo il programma con `>` e il
percorso del file, _output.txt_, a cui vogliamo reindirizzare il flusso di uscita
standard. Non passeremo alcun argomento, il che dovrebbe causare un errore:

```console
$ cargo run > output.txt
```

La sintassi `>` dice alla shell di scrivere il contenuto dell'uscita standard in
_output.txt_ invece che sullo schermo. Non abbiamo visto il messaggio di errore
che ci aspettavamo stampato sullo schermo, quindi significa che deve essere
finito nel file. Ecco cosa contiene _output.txt_:

```text
Problem parsing arguments: not enough arguments
```

Sì, il nostro messaggio di errore viene stampato sull'uscita standard. È molto
più utile che messaggi di errore come questo vengano stampati sull'errore
standard, così che solo i dati di un'esecuzione corretta finiscano nel file.
Cambieremo questo comportamento.

### Stampare gli errori sull'errore standard {#printing-errors-to-standard-error}

Useremo il codice nella Lista 12-24 per cambiare il modo in cui vengono
stampati i messaggi di errore. A causa del refactoring che abbiamo fatto
precedentemente in questo capitolo, tutto il codice che stampa i messaggi di
errore è in una sola funzione, `main`. La libreria standard fornisce la macro
`eprintln!` che stampa sul flusso di errore standard, quindi cambiamo i due
punti in cui stavamo chiamando `println!` per stampare gli errori, usando
`eprintln!` al loro posto.

<Listing number="12-24" file-name="src/main.rs" caption="Scrivere i messaggi di errore sull'errore standard invece che sull'uscita standard usando `eprintln!`">

```rust,ignore
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-24/src/main.rs:here}}
```

</Listing>

Eseguiamo ora di nuovo il programma nello stesso modo, senza argomenti e
reindirizzando l'uscita standard con `>`:

```console
$ cargo run > output.txt
Problem parsing arguments: not enough arguments
```

Ora vediamo l'errore sullo schermo e _output.txt_ non contiene nulla, che è il
comportamento che ci aspettiamo dai programmi da riga di comando.

Eseguiamo di nuovo il programma con argomenti che non causano un errore, ma
reindirizzando comunque l'uscita standard a un file, così:

```console
$ cargo run -- to poem.txt > output.txt
```

Non vedremo alcuna uscita nel terminale, e _output.txt_ conterrà i nostri
risultati:

<span class="filename">Filename: output.txt</span>

```text
Are you nobody, too?
How dreary to be somebody!
```

Questo dimostra che ora usiamo l'uscita standard per l'uscita corretta e
l'errore standard per l'uscita degli errori, come appropriato.

## Riepilogo {#summary}

Questo capitolo ha riassunto alcuni dei concetti principali che hai imparato
finora e ha trattato come eseguire operazioni di I/O comuni in Rust. Usando gli
argomenti da riga di comando, i file, le variabili d'ambiente e la macro
`eprintln!` per stampare gli errori, ora sei pronto per scrivere applicazioni da
riga di comando. Combinati con i concetti dei capitoli precedenti, il tuo codice
sarà ben organizzato, memorizzerà i dati in modo efficace nelle strutture dati
appropriate, gestirà gli errori elegantemente e sarà ben testato.

Nel prossimo capitolo, esploreremo alcune funzionalità di Rust influenzate dai
linguaggi funzionali: le closure e gli iteratori.
