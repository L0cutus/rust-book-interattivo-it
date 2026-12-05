## Ciao, mondo! {#hello-world}

Ora che hai installato Rust, è il momento di scrivere il tuo primo programma Rust.
È tradizione, quando si impara un nuovo linguaggio, scrivere un piccolo programma
che stampi a schermo il testo `Hello, world!`, quindi faremo lo stesso qui!

> Nota: Questo libro presuppone una familiarità di base con la riga di comando. Rust non
> impone requisiti specifici sull'editor, sugli strumenti o sulla posizione del codice, quindi
> se preferisci usare un IDE invece della riga di comando, sentiti libero di usare il tuo
> IDE preferito. Molti IDE ora offrono un certo grado di supporto per Rust; consulta la
> documentazione dell'IDE per i dettagli. Il team di Rust si è concentrato sull'abilitare
> un ottimo supporto IDE tramite `rust-analyzer`. Vedi [Appendice D][devtools]<!-- ignore -->
> per maggiori dettagli.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->
<a id="creating-a-project-directory"></a>

### Configurazione della directory del progetto {#project-directory-setup}

Inizierai creando una directory per memorizzare il tuo codice Rust. A Rust non importa
dove risiede il tuo codice, ma per gli esercizi e i progetti in questo libro,
suggeriamo di creare una directory _projects_ nella tua home directory e di mantenere
tutti i tuoi progetti lì.

Apri un terminale e inserisci i seguenti comandi per creare una directory _projects_
e una directory per il progetto “Hello, world!” all'interno della directory _projects_.

Per Linux, macOS e PowerShell su Windows, inserisci questo:

```console
$ mkdir ~/projects
$ cd ~/projects
$ mkdir hello_world
$ cd hello_world
```

Per CMD su Windows, inserisci questo:

```cmd
> mkdir "%USERPROFILE%\projects"
> cd /d "%USERPROFILE%\projects"
> mkdir hello_world
> cd hello_world
```

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->
<a id="writing-and-running-a-rust-program"></a>

### Nozioni di base su un programma Rust {#rust-program-basics}

Successivamente, crea un nuovo file sorgente e chiamalo _main.rs_. I file Rust terminano sempre
con l'estensione _.rs_. Se usi più di una parola nel nome del file, la convenzione è usare
un underscore per separarle. Ad esempio, usa
_hello_world.rs_ piuttosto che _helloworld.rs_.

Ora apri il file _main.rs_ appena creato e inserisci il codice nella Lista 1-1.

<Listing number="1-1" file-name="main.rs" caption="Un programma che stampa `Hello, world!`">

```rust
fn main() {
    println!("Hello, world!");
}
```

</Listing>

Salva il file e torna alla finestra del terminale nella directory
_~/projects/hello_world_. Su Linux o macOS, inserisci i seguenti
comandi per compilare ed eseguire il file:

```console
$ rustc main.rs
$ ./main
Hello, world!
```

Su Windows, inserisci il comando `.\main` invece di `./main`:

```powershell
> rustc main.rs
> .\main
Hello, world!
```

Indipendentemente dal sistema operativo, la stringa `Hello, world!` dovrebbe essere stampata
sul terminale. Se non vedi questo output, fai riferimento alla sezione
[“Risoluzione dei problemi”][troubleshooting]<!-- ignore --> della sezione Installazione
per modi per ottenere aiuto.

Se `Hello, world!` è stato stampato, congratulazioni! Hai ufficialmente scritto un programma
Rust. Questo ti rende un programmatore Rust—benvenuto!

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="anatomy-of-a-rust-program"></a>

### Anatomia di un programma Rust {#the-anatomy-of-a-rust-program}

Rivediamo questo programma “Hello, world!” in dettaglio. Ecco il primo pezzo del puzzle:

```rust
fn main() {

}
```

Queste righe definiscono una funzione chiamata `main`. La funzione `main` è speciale:
è sempre il primo codice eseguito in ogni programma Rust eseguibile. Qui, la
prima riga dichiara una funzione chiamata `main` che non ha parametri e non
restituisce nulla. Se ci fossero parametri, andrebbero dentro le parentesi (`()`).

Il corpo della funzione è racchiuso tra `{}`. Rust richiede le parentesi graffe attorno a tutti
i corpi delle funzioni. È buona pratica posizionare la parentesi graffa aperta sulla stessa
riga della dichiarazione della funzione, aggiungendo uno spazio in mezzo.

> Nota: Se vuoi mantenere uno stile standard tra i progetti Rust, puoi
> usare uno strumento di formattazione automatica chiamato `rustfmt` per formattare il tuo codice in uno
> stile particolare (maggiori dettagli su `rustfmt` in
> [Appendice D][devtools]<!-- ignore -->). Il team di Rust ha incluso questo strumento
> nella distribuzione standard di Rust, come `rustc`, quindi dovrebbe essere già
> installato sul tuo computer!

Il corpo della funzione `main` contiene il seguente codice:

```rust
println!("Hello, world!");
```

Questa riga fa tutto il lavoro in questo piccolo programma: stampa il testo sullo
schermo. Ci sono tre dettagli importanti da notare qui.

Primo, `println!` chiama una macro Rust. Se avesse chiamato una funzione invece,
sarebbe scritta come `println` (senza il `!`). Le macro Rust sono un modo per scrivere
codice che genera codice per estendere la sintassi di Rust, e ne discuteremo in modo
più dettagliato nel [Capitolo 20][ch20-macros]<!-- ignore -->. Per ora, devi solo
sapere che usare un `!` significa che stai chiamando una macro invece di una normale
funzione e che le macro non seguono sempre le stesse regole delle funzioni.

Secondo, vedi la stringa `"Hello, world!"`. Passiamo questa stringa come argomento
a `println!`, e la stringa viene stampata sullo schermo.

Terzo, terminiamo la riga con un punto e virgola (`;`), che indica che questa
espressione è finita e la successiva è pronta per iniziare. La maggior parte delle righe di codice Rust
termina con un punto e virgola.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->
<a id="compiling-and-running-are-separate-steps"></a>

### Compilazione ed esecuzione {#compilation-and-execution}

Hai appena eseguito un programma appena creato, quindi esaminiamo ogni passaggio nel
processo.

Prima di eseguire un programma Rust, devi compilarlo usando il compilatore Rust inserendo
il comando `rustc` e passando il nome del tuo file sorgente, così:

```console
$ rustc main.rs
```

Se hai un background in C o C++, noterai che questo è simile a `gcc`
o `clang`. Dopo una compilazione riuscita, Rust produce un eseguibile binario.

Su Linux, macOS e PowerShell su Windows, puoi vedere l'eseguibile inserendo
il comando `ls` nella tua shell:

```console
$ ls
main  main.rs
```

Su Linux e macOS, vedrai due file. Con PowerShell su Windows, vedrai
gli stessi tre file che vedresti usando CMD. Con CMD su Windows, dovresti
inserire il seguente:

```cmd
> dir /B %= the /B option says to only show the file names =%
main.exe
main.pdb
main.rs
```

Questo mostra il file di codice sorgente con l'estensione _.rs_, il file eseguibile
(_main.exe_ su Windows, ma _main_ su tutte le altre piattaforme) e, quando si usa
Windows, un file contenente informazioni di debug con l'estensione _.pdb_.
Da qui, esegui il file _main_ o _main.exe_, così:

```console
$ ./main # or .\main on Windows
```

Se il tuo _main.rs_ è il tuo programma “Hello, world!”, questa riga stamperà `Hello,
world!` sul tuo terminale.

Se hai più familiarità con un linguaggio dinamico, come Ruby, Python o
JavaScript, potresti non essere abituato a compilare ed eseguire un programma come
passaggi separati. Rust è un linguaggio _compilato in anticipo_ (ahead-of-time compiled), il che significa che puoi
compilare un programma e dare l'eseguibile a qualcun altro, e loro possono eseguirlo
anche senza avere Rust installato. Se dai a qualcuno un file _.rb_, _.py_ o
_.js_, hanno bisogno di avere un'implementazione di Ruby, Python o JavaScript
installata (rispettivamente). Ma in quei linguaggi, hai bisogno solo di un comando per
compilare ed eseguire il tuo programma. Tutto è un compromesso nel design del linguaggio.

Compilare semplicemente con `rustc` va bene per programmi semplici, ma man mano che il tuo progetto
cresce, vorrai gestire tutte le opzioni e rendere facile condividere il tuo
codice. Successivamente, ti presenteremo lo strumento Cargo, che ti aiuterà a scrivere
programmi Rust nel mondo reale.

{{#quiz ../quizzes/ch01-02-hello-world.toml}}


[troubleshooting]: ch01-01-installation.html#troubleshooting
[devtools]: appendix-04-useful-development-tools.html
[ch20-macros]: ch20-05-macros.html
