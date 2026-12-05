## Ciao, Cargo! {#hello-cargo}

Cargo è il sistema di build e il gestore di pacchetti di Rust. La maggior parte dei Rustacean usa questo strumento per gestire i propri progetti Rust perché Cargo si occupa di molte attività al posto tuo, come compilare il tuo codice, scaricare le librerie da cui il tuo codice dipende e compilare quelle librerie. (Chiamiamo le librerie di cui il tuo codice ha bisogno _dipendenze_.)

I programmi Rust più semplici, come quello che abbiamo scritto finora, non hanno alcuna dipendenza. Se avessimo creato il progetto “Hello, world!” con Cargo, avrebbe utilizzato solo la parte di Cargo che gestisce la compilazione del tuo codice. Man mano che scrivi programmi Rust più complessi, aggiungerai dipendenze e, se inizi un progetto usando Cargo, aggiungere dipendenze sarà molto più facile.

Poiché la stragrande maggioranza dei progetti Rust usa Cargo, il resto di questo libro presuppone che tu stia usando Cargo. Cargo viene installato insieme a Rust se hai usato gli installer ufficiali discussi nella sezione [“Installazione”][installation]<!-- ignore -->. Se hai installato Rust in altri modi, verifica se Cargo è installato inserendo il seguente comando nel tuo terminale:

```console
$ cargo --version
```

Se vedi un numero di versione, ce l'hai! Se vedi un errore, come `command not found`, consulta la documentazione del tuo metodo di installazione per determinare come installare Cargo separatamente.

### Creare un progetto con Cargo {#creating-a-project-with-cargo}

Creiamo un nuovo progetto usando Cargo e vediamo come differisce dal nostro progetto “Hello, world!” originale. Torna alla tua directory _projects_ (o ovunque tu abbia deciso di archiviare il tuo codice). Poi, su qualsiasi sistema operativo, esegui il seguente comando:

```console
$ cargo new hello_cargo
$ cd hello_cargo
```

Il primo comando crea una nuova directory e un progetto chiamato _hello_cargo_. Abbiamo chiamato il nostro progetto _hello_cargo_ e Cargo crea i suoi file in una directory con lo stesso nome.

Entra nella directory _hello_cargo_ ed elenca i file. Vedrai che Cargo ha generato due file e una directory per noi: un file _Cargo.toml_ e una directory _src_ con un file _main.rs_ al suo interno.

Ha anche inizializzato un nuovo repository Git insieme a un file _.gitignore_. I file Git non verranno generati se esegui `cargo new` all'interno di un repository Git esistente; puoi sovrascrivere questo comportamento usando `cargo new --vcs=git`.

> Nota: Git è un sistema di controllo versione comune. Puoi cambiare `cargo new` in modo che usi un diverso sistema di controllo versione o nessun sistema di controllo versione usando il flag `--vcs`. Esegui `cargo new --help` per vedere le opzioni disponibili.

Apri _Cargo.toml_ nel tuo editor di testo preferito. Dovrebbe assomigliare al codice nella Lista 1-2.

<Listing number="1-2" file-name="Cargo.toml" caption="Contenuti di *Cargo.toml* generati da `cargo new`">

```toml
[package]
name = "hello_cargo"
version = "0.1.0"
edition = "2024"

[dependencies]
```

</Listing>

Questo file è nel formato [_TOML_][toml]<!-- ignore --> (_Tom’s Obvious, Minimal Language_), che è il formato di configurazione di Cargo.

La prima riga, `[package]`, è un'intestazione di sezione che indica che le istruzioni successive configurano un pacchetto. Man mano che aggiungiamo più informazioni a questo file, aggiungeremo altre sezioni.

Le tre righe successive impostano le informazioni di configurazione di cui Cargo ha bisogno per compilare il tuo programma: il nome, la versione e l'edizione di Rust da usare. Parleremo della chiave `edition` nell'[Appendice E][appendix-e]<!-- ignore -->.

L'ultima riga, `[dependencies]`, è l'inizio di una sezione in cui puoi elencare le dipendenze del tuo progetto. In Rust, i pacchetti di codice sono chiamati _crate_. Non avremo bisogno di altri crate per questo progetto, ma ne avremo bisogno nel primo progetto del Capitolo 2, quindi useremo questa sezione delle dipendenze allora.

Ora apri _src/main.rs_ e dai un'occhiata:

<span class="filename">Nome file: src/main.rs</span>

```rust
fn main() {
    println!("Hello, world!");
}
```

Cargo ha generato un programma “Hello, world!” per te, proprio come quello che abbiamo scritto nella Lista 1-1! Finora, le differenze tra il nostro progetto e il progetto generato da Cargo sono che Cargo ha posizionato il codice nella directory _src_ e abbiamo un file di configurazione _Cargo.toml_ nella directory principale.

Cargo si aspetta che i tuoi file sorgente risiedano all'interno della directory _src_. La directory principale del progetto è solo per file README, informazioni sulla licenza, file di configurazione e qualsiasi altra cosa non correlata al tuo codice. Usare Cargo ti aiuta a organizzare i tuoi progetti. C'è un posto per ogni cosa e ogni cosa è al suo posto.

Se hai iniziato un progetto che non usa Cargo, come abbiamo fatto con il progetto “Hello, world!”, puoi convertirlo in un progetto che usa Cargo. Sposta il codice del progetto nella directory _src_ e crea un file _Cargo.toml_ appropriato. Un modo semplice per ottenere quel file _Cargo.toml_ è eseguire `cargo init`, che lo creerà automaticamente per te.

### Compilare ed eseguire un progetto Cargo {#building-and-running-a-cargo-project}

Ora vediamo cosa cambia quando compiliamo ed eseguiamo il programma “Hello, world!” con Cargo! Dalla tua directory _hello_cargo_, compila il tuo progetto inserendo il seguente comando:

```console
$ cargo build
   Compiling hello_cargo v0.1.0 (file:///projects/hello_cargo)
    Finished dev [unoptimized + debuginfo] target(s) in 2.85 secs
```

Questo comando crea un file eseguibile in _target/debug/hello_cargo_ (o _target\debug\hello_cargo.exe_ su Windows) invece che nella tua directory corrente. Poiché la build predefinita è una build di debug, Cargo mette il binario in una directory chiamata _debug_. Puoi eseguire l'eseguibile con questo comando:

```console
$ ./target/debug/hello_cargo # or .\target\debug\hello_cargo.exe on Windows
Hello, world!
```

Se tutto va bene, `Hello, world!` dovrebbe essere stampato nel terminale. Eseguire `cargo build` per la prima volta fa anche sì che Cargo crei un nuovo file a livello principale: _Cargo.lock_. Questo file tiene traccia delle versioni esatte delle dipendenze nel tuo progetto. Questo progetto non ha dipendenze, quindi il file è un po' scarno. Non dovrai mai modificare manualmente questo file; Cargo gestisce i suoi contenuti per te.

Abbiamo appena compilato un progetto con `cargo build` e lo abbiamo eseguito con `./target/debug/hello_cargo`, ma possiamo anche usare `cargo run` per compilare il codice e poi eseguire l'eseguibile risultante tutto in un unico comando:

```console
$ cargo run
    Finished dev [unoptimized + debuginfo] target(s) in 0.0 secs
     Running `target/debug/hello_cargo`
Hello, world!
```

Usare `cargo run` è più comodo che doversi ricordare di eseguire `cargo build` e poi usare l'intero percorso del binario, quindi la maggior parte degli sviluppatori usa `cargo run`.

Nota che questa volta non abbiamo visto output che indicasse che Cargo stava compilando `hello_cargo`. Cargo ha capito che i file non erano cambiati, quindi non ha ricompilato ma ha semplicemente eseguito il binario. Se avessi modificato il tuo codice sorgente, Cargo avrebbe ricompilato il progetto prima di eseguirlo e avresti visto questo output:

```console
$ cargo run
   Compiling hello_cargo v0.1.0 (file:///projects/hello_cargo)
    Finished dev [unoptimized + debuginfo] target(s) in 0.33 secs
     Running `target/debug/hello_cargo`
Hello, world!
```

Cargo fornisce anche un comando chiamato `cargo check`. Questo comando controlla rapidamente il tuo codice per assicurarsi che compili, ma non produce un eseguibile:

```console
$ cargo check
   Checking hello_cargo v0.1.0 (file:///projects/hello_cargo)
    Finished dev [unoptimized + debuginfo] target(s) in 0.32 secs
```

Perché non dovresti volere un eseguibile? Spesso, `cargo check` è molto più veloce di `cargo build` perché salta il passaggio di produzione dell'eseguibile. Se controlli continuamente il tuo lavoro mentre scrivi il codice, usare `cargo check` accelererà il processo di sapere se il tuo progetto compila ancora! Pertanto, molti Rustacean eseguono `cargo check` periodicamente mentre scrivono il loro programma per assicurarsi che compili. Poi, eseguono `cargo build` quando sono pronti a usare l'eseguibile.

Ricapitoliamo ciò che abbiamo imparato finora su Cargo:

- Possiamo creare un progetto usando `cargo new`.
- Possiamo compilare un progetto usando `cargo build`.
- Possiamo compilare ed eseguire un progetto in un unico passaggio usando `cargo run`.
- Possiamo compilare un progetto senza produrre un binario per controllare gli errori usando `cargo check`.
- Invece di salvare il risultato della build nella stessa directory del nostro codice, Cargo lo salva nella directory _target/debug_.

Un ulteriore vantaggio dell'uso di Cargo è che i comandi sono gli stessi indipendentemente dal sistema operativo su cui stai lavorando. Quindi, a questo punto, non forniremo più istruzioni specifiche per Linux e macOS rispetto a Windows.

### Compilare per la release {#building-for-release}

Quando il tuo progetto è finalmente pronto per la release, puoi usare `cargo build --release` per compilarlo con le ottimizzazioni. Questo comando creerà un eseguibile in _target/release_ invece che in _target/debug_. Le ottimizzazioni rendono il tuo codice Rust più veloce, ma attivarle allunga il tempo necessario per compilare il tuo programma. Questo è il motivo per cui ci sono due profili diversi: uno per lo sviluppo, quando vuoi ricompilare rapidamente e spesso, e un altro per costruire il programma finale che darai a un utente, che non verrà ricompilato ripetutamente e che funzionerà il più velocemente possibile. Se stai facendo benchmarking del tempo di esecuzione del tuo codice, assicurati di eseguire `cargo build --release` e fare il benchmark con l'eseguibile in _target/release_.

<!-- Old headings. Do not remove or links may break. -->
<a id="cargo-as-convention"></a>

### Sfruttare le convenzioni di Cargo {#leveraging-cargos-conventions}

Con progetti semplici, Cargo non offre molto valore rispetto all'uso semplice di `rustc`, ma dimostrerà il suo valore man mano che i tuoi programmi diventano più intricati. Una volta che i programmi crescono fino a più file o hanno bisogno di una dipendenza, è molto più facile lasciare che Cargo coordini la build.

Anche se il progetto `hello_cargo` è semplice, ora utilizza gran parte degli strumenti reali che userai nel resto della tua carriera Rust. In effetti, per lavorare su qualsiasi progetto esistente, puoi usare i seguenti comandi per scaricare il codice usando Git, cambiare nella directory di quel progetto e compilare:

```console
$ git clone example.org/someproject
$ cd someproject
$ cargo build
```

Per maggiori informazioni su Cargo, consulta la [sua documentazione][cargo].

{{#quiz ../quizzes/ch01-03-hello-cargo.toml}}


## Riepilogo {#summary}

Sei già partito alla grande nel tuo viaggio con Rust! In questo capitolo, hai imparato come:

- Installare l'ultima versione stabile di Rust usando `rustup`.
- Aggiornare a una versione più recente di Rust.
- Aprire la documentazione installata localmente.
- Scrivere ed eseguire un programma “Hello, world!” usando `rustc` direttamente.
- Creare ed eseguire un nuovo progetto usando le convenzioni di Cargo.

Questo è un ottimo momento per costruire un programma più sostanziale per abituarsi a leggere e scrivere codice Rust. Quindi, nel Capitolo 2, costruiremo un gioco per indovinare un numero. Se preferisci iniziare imparando come funzionano i concetti di programmazione comuni in Rust, vedi il Capitolo 3 e poi torna al Capitolo 2.

[installation]: ch01-01-installation.html#installation
[toml]: https://toml.io
[appendix-e]: appendix-05-editions.html
[cargo]: https://doc.rust-lang.org/cargo/
