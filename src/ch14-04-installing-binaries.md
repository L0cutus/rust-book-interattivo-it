<!-- Old headings. Do not remove or links may break. -->

<a id="installing-binaries-from-cratesio-with-cargo-install"></a>

## Installare binari con `cargo install` {#installing-binaries-with-cargo-install}

Il comando `cargo install` ti consente di installare e utilizzare crate binarie localmente. Questo non è pensato per sostituire i pacchetti di sistema; è piuttosto un modo comodo per gli sviluppatori Rust di installare strumenti condivisi da altri su [crates.io](https://crates.io/)<!-- ignore -->. Nota che puoi installare solo pacchetti che hanno target binari. Un _target binario_ è il programma eseguibile creato se la crate contiene un file _src/main.rs_ o un altro file specificato come binario, a differenza di un target libreria che non è eseguibile da solo ma è adatto per essere incluso in altri programmi. Di solito, le crate hanno informazioni nel file README su che tipo di crate sono: una libreria, un binario o entrambe.

Tutti i binari installati con `cargo install` vengono salvati nella cartella _bin_ della radice di installazione. Se hai installato Rust usando _rustup.rs_ e non hai configurazioni personalizzate, questa directory sarà *$HOME/.cargo/bin*. Assicurati che questa directory sia presente nella tua variabile `$PATH` per poter eseguire i programmi installati con `cargo install`.

Ad esempio, nel Capitolo 12 abbiamo menzionato che esiste un'implementazione Rust del tool `grep` chiamata `ripgrep` per la ricerca nei file. Per installare `ripgrep`, possiamo eseguire il seguente comando:

<!-- manual-regeneration
cargo install something you don't have, copy relevant output below
-->

```console
$ cargo install ripgrep
    Updating crates.io index
  Downloaded ripgrep v14.1.1
  Downloaded 1 crate (213.6 KB) in 0.40s
  Installing ripgrep v14.1.1
--snip--
   Compiling grep v0.3.2
    Finished `release` profile [optimized + debuginfo] target(s) in 6.73s
  Installing ~/.cargo/bin/rg
   Installed package `ripgrep v14.1.1` (executable `rg`)
```

La penultima riga dell'output mostra la posizione e il nome del binario installato, che nel caso di `ripgrep` è `rg`. Finché la directory di installazione è presente nella tua `$PATH`, come menzionato in precedenza, puoi eseguire `rg --help` e iniziare a usare uno strumento più veloce e più "Rustico" per cercare nei file!
