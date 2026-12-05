## Pacchetti e crate {#packages-and-crates}

Le prime parti del sistema dei moduli che tratteremo sono i pacchetti e le crate.

Una _crate_ è la più piccola quantità di codice che il compilatore Rust considera in un dato momento. Anche se esegui `rustc` invece di `cargo` e passi un singolo file di codice sorgente (come abbiamo fatto all’inizio in [“Nozioni di base sui programmi Rust”][basics]<!-- ignore
--> nel Capitolo 1), il compilatore considera quel file una crate. Le crate possono contenere moduli, e i moduli possono essere definiti in altri file che vengono compilati insieme alla crate, come vedremo nelle prossime sezioni.

Una crate può essere di due tipi: una crate binaria o una crate libreria. Le _crate binarie_ sono programmi che puoi compilare in un eseguibile che puoi eseguire, come un programma da riga di comando o un server. Ognuna deve avere una funzione chiamata `main` che definisce cosa succede quando l’eseguibile viene eseguito. Tutte le crate che abbiamo creato finora sono state crate binarie.

Le _crate libreria_ non hanno una funzione `main` e non vengono compilate in un eseguibile. Invece, definiscono funzionalità destinate a essere condivise con più progetti. Ad esempio, la crate `rand` che abbiamo usato nel [Capitolo 2][rand]<!-- ignore --> fornisce funzionalità per generare numeri casuali. La maggior parte delle volte, quando i Rustacean dicono “crate”, intendono una crate libreria, e usano “crate” in modo intercambiabile con il concetto generale di programmazione di “libreria”.

La _radice della crate_ è un file sorgente da cui il compilatore Rust parte e che costituisce il modulo radice della tua crate (spiegheremo i moduli in dettaglio in [“Controllo dell’ambito (scope) e della privacy con i moduli”][modules]<!-- ignore -->).

Un _pacchetto_ è un insieme di una o più crate che fornisce un insieme di funzionalità. Un pacchetto contiene un file _Cargo.toml_ che descrive come costruire quelle crate. Cargo è effettivamente un pacchetto che contiene la crate binaria per lo strumento da riga di comando che hai usato per costruire il tuo codice. Il pacchetto Cargo contiene anche una crate libreria da cui dipende la crate binaria. Altri progetti possono dipendere dalla crate libreria di Cargo per usare la stessa logica usata dallo strumento da riga di comando Cargo.

Un pacchetto può contenere quante crate binarie vuoi, ma al massimo una sola crate libreria. Un pacchetto deve contenere almeno una crate, che sia una crate libreria o binaria.

Vediamo cosa succede quando creiamo un pacchetto. Per prima cosa, inseriamo il comando `cargo new my-project`:

```console
$ cargo new my-project
     Created binary (application) `my-project` package
$ ls my-project
Cargo.toml
src
$ ls my-project/src
main.rs
```

Dopo aver eseguito `cargo new my-project`, usiamo `ls` per vedere cosa crea Cargo. Nella directory _my-project_, c’è un file _Cargo.toml_, che ci dà un pacchetto. C’è anche una directory _src_ che contiene _main.rs_. Apri _Cargo.toml_ nel tuo editor di testo e nota che non c’è menzione di _src/main.rs_. Cargo segue una convenzione secondo cui _src/main.rs_ è la radice della crate per una crate binaria con lo stesso nome del pacchetto. Allo stesso modo, Cargo sa che se la directory del pacchetto contiene _src/lib.rs_, il pacchetto contiene una crate libreria con lo stesso nome del pacchetto, e _src/lib.rs_ è la sua radice della crate. Cargo passa i file radice della crate a `rustc` per costruire la libreria o il binario.

Qui, abbiamo un pacchetto che contiene solo _src/main.rs_, il che significa che contiene solo una crate binaria chiamata `my-project`. Se un pacchetto contiene _src/main.rs_ e _src/lib.rs_, ha due crate: una binaria e una libreria, entrambe con lo stesso nome del pacchetto. Un pacchetto può avere più crate binarie posizionando file nella directory _src/bin_: ogni file sarà una crate binaria separata.

{{#quiz ../quizzes/ch07-01-packages-and-crates.toml}}

[basics]: ch01-02-hello-world.html#rust-program-basics
[modules]: ch07-02-defining-modules-to-control-scope-and-privacy.html
[rand]: ch02-00-guessing-game-tutorial.html#generating-a-random-number
