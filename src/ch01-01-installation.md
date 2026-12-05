## Installazione {#installation}

Il primo passo è installare Rust. Scaricheremo Rust tramite `rustup`, uno strumento da riga di comando per gestire le versioni di Rust e gli strumenti associati. Avrai bisogno di una connessione a Internet per il download.

> Nota: se per qualche motivo preferisci non usare `rustup`, consulta la pagina [Other Rust Installation Methods page][otherinstall] per altre opzioni.

I passaggi seguenti installano l'ultima versione stabile del compilatore Rust. Le garanzie di stabilità di Rust assicurano che tutti gli esempi nel libro che compilano continueranno a compilare con le versioni più recenti di Rust. L'output potrebbe variare leggermente tra le versioni perché Rust migliora spesso i messaggi di errore e gli avvisi. In altre parole, qualsiasi versione stabile più recente di Rust che installi seguendo questi passaggi dovrebbe funzionare come previsto con i contenuti di questo libro.

> ### Notazione della riga di comando {#command-line-notation}
>
> In questo capitolo e in tutto il libro, mostreremo alcuni comandi usati nel terminale. Le righe che devi inserire in un terminale iniziano tutte con `$`. Non devi digitare il carattere `$`; è il prompt della riga di comando mostrato per indicare l'inizio di ogni comando. Le righe che non iniziano con `$` mostrano tipicamente l'output del comando precedente. Inoltre, gli esempi specifici per PowerShell useranno `>` invece di `$`.

### Installare `rustup` su Linux o macOS {#installing-rustup-on-linux-or-macos}

Se usi Linux o macOS, apri un terminale e inserisci il seguente comando:

```console
$ curl --proto '=https' --tlsv1.2 https://sh.rustup.rs -sSf | sh
```

Il comando scarica uno script e avvia l'installazione dello strumento `rustup`, che installa l'ultima versione stabile di Rust. Potrebbe esserti chiesta la password. Se l'installazione ha successo, apparirà la seguente riga:

```text
Rust is installed now. Great!
```

Avrai anche bisogno di un _linker_, che è un programma che Rust usa per unire i suoi output compilati in un unico file. È probabile che tu ne abbia già uno. Se ricevi errori del linker, dovresti installare un compilatore C, che tipicamente include un linker. Un compilatore C è utile anche perché alcuni pacchetti Rust comuni dipendono da codice C e avranno bisogno di un compilatore C.

Su macOS, puoi ottenere un compilatore C eseguendo:

```console
$ xcode-select --install
```

Gli utenti Linux dovrebbero generalmente installare GCC o Clang, secondo la documentazione della loro distribuzione. Ad esempio, se usi Ubuntu, puoi installare il pacchetto `build-essential`.

### Installare `rustup` su Windows {#installing-rustup-on-windows}

Su Windows, vai su [https://www.rust-lang.org/tools/install][install]<!-- ignore
--> e segui le istruzioni per installare Rust. In un certo punto dell'installazione, ti verrà chiesto di installare Visual Studio. Questo fornisce un linker e le librerie native necessarie per compilare i programmi. Se hai bisogno di ulteriore aiuto in questo passaggio, consulta
[https://rust-lang.github.io/rustup/installation/windows-msvc.html][msvc]<!--
ignore -->.

Il resto del libro usa comandi che funzionano sia in _cmd.exe_ che in PowerShell. Se ci sono differenze specifiche, spiegheremo quale usare.

### Risoluzione dei problemi {#troubleshooting}

Per verificare se hai installato Rust correttamente, apri una shell e inserisci questa riga:

```console
$ rustc --version
```

Dovresti vedere il numero di versione, l'hash del commit e la data del commit per l'ultima versione stabile rilasciata, nel seguente formato:

```text
rustc x.y.z (abcabcabc yyyy-mm-dd)
```

Se vedi queste informazioni, hai installato Rust con successo! Se non vedi queste informazioni, controlla che Rust sia nella tua variabile di sistema `PATH` come segue.

In Windows CMD, usa:

```console
> echo %PATH%
```

In PowerShell, usa:

```powershell
> echo $env:Path
```

In Linux e macOS, usa:

```console
$ echo $PATH
```

Se tutto è corretto e Rust ancora non funziona, ci sono diversi posti dove puoi ottenere aiuto. Scopri come contattare altri Rustacean (un soprannome buffo che ci diamo) sulla [the community page][community].

### Aggiornamento e disinstallazione {#updating-and-uninstalling}

Una volta che Rust è installato tramite `rustup`, aggiornare a una versione appena rilasciata è facile. Dalla tua shell, esegui il seguente script di aggiornamento:

```console
$ rustup update
```

Per disinstallare Rust e `rustup`, esegui il seguente script di disinstallazione dalla tua shell:

```console
$ rustup self uninstall
```

<!-- Old headings. Do not remove or links may break. -->
<a id="local-documentation"></a>

### Leggere la documentazione locale {#reading-the-local-documentation}

L'installazione di Rust include anche una copia locale della documentazione così puoi leggerla offline. Esegui `rustup doc` per aprire la documentazione locale nel tuo browser.

Ogni volta che un tipo o una funzione è fornita dalla libreria standard e non sei sicuro di cosa faccia o come usarla, usa la documentazione dell'interfaccia di programmazione delle applicazioni (API) per scoprirlo!

<!-- Old headings. Do not remove or links may break. -->
<a id="text-editors-and-integrated-development-environments"></a>

### Usare editor di testo e IDE {#using-text-editors-and-ides}

Questo libro non fa assunzioni sugli strumenti che usi per scrivere codice Rust. Quasi qualsiasi editor di testo farà il lavoro! Tuttavia, molti editor di testo e ambienti di sviluppo integrati (IDE) hanno supporto integrato per Rust. Puoi sempre trovare un elenco abbastanza aggiornato di molti editor e IDE sulla [the tools page][tools] sul sito web di Rust.

### Lavorare offline con questo libro {#working-offline-with-this-book}

In diversi esempi, useremo pacchetti Rust oltre alla libreria standard. Per lavorare attraverso quegli esempi, avrai bisogno di una connessione a Internet o di aver scaricato quelle dipendenze in anticipo. Per scaricare le dipendenze in anticipo, puoi eseguire i seguenti comandi. (Spiegheremo cos'è `cargo` e cosa fa ciascuno di questi comandi in dettaglio più tardi.)

```console
$ cargo new get-dependencies
$ cd get-dependencies
$ cargo add rand@0.8.5 trpl@0.2.0
```

Questo memorizzerà nella cache i download per questi pacchetti così non dovrai scaricarli più tardi. Una volta eseguito questo comando, non hai bisogno di mantenere la cartella `get-dependencies`. Se hai eseguito questo comando, puoi usare il flag `--offline` con tutti i comandi `cargo` nel resto del libro per usare queste versioni memorizzate nella cache invece di tentare di usare la rete.

{{#quiz ../quizzes/ch01-01-installation.toml}}

[otherinstall]: https://forge.rust-lang.org/infra/other-installation-methods.html
[install]: https://www.rust-lang.org/tools/install
[msvc]: https://rust-lang.github.io/rustup/installation/windows-msvc.html
[community]: https://www.rust-lang.org/community
[tools]: https://www.rust-lang.org/tools
