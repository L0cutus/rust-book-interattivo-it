## Appendice D: Strumenti di sviluppo utili {#appendix-d-useful-development-tools}

In questo appendice parleremo di alcuni utili strumenti di sviluppo forniti dal progetto Rust. Esamineremo la formattazione automatica, i modi rapidi per applicare le correzioni degli avvisi, un linter e l'integrazione con gli IDE.

### Formattazione automatica con `rustfmt` {#automatic-formatting-with-rustfmt}

Lo strumento `rustfmt` riformatta il tuo codice secondo lo stile di codice della community. Molti progetti collaborativi utilizzano `rustfmt` per evitare discussioni sullo stile da usare quando si scrive in Rust: tutti formattano il proprio codice utilizzando questo strumento.

Le installazioni di Rust includono `rustfmt` per impostazione predefinita, quindi dovresti già avere i programmi `rustfmt` e `cargo-fmt` sul tuo sistema. Questi due comandi sono analoghi a `rustc` e `cargo` nel senso che `rustfmt` consente un controllo più granulare, mentre `cargo-fmt` comprende le convenzioni di un progetto che utilizza Cargo. Per formattare qualsiasi progetto Cargo, inserisci il seguente comando:

```console
$ cargo fmt
```

L'esecuzione di questo comando riformatta tutto il codice Rust nel crate corrente. Dovrebbe cambiare solo lo stile del codice, non la sua semantica. Per maggiori informazioni su `rustfmt`, consulta la [sua documentazione][rustfmt].

### Correggi il tuo codice con `rustfix` {#fix-your-code-with-rustfix}

Lo strumento `rustfix` è incluso nelle installazioni di Rust e può correggere automaticamente gli avvisi del compilatore che hanno un modo chiaro per risolvere il problema, che è probabilmente quello che vuoi. Probabilmente hai già visto avvisi del compilatore in passato. Ad esempio, considera questo codice:

<span class="filename">Nome file: src/main.rs</span>

```rust
fn main() {
    let mut x = 42;
    println!("{x}");
}
```

Qui, definiamo la variabile `x` come mutabile, ma non la modifichiamo mai effettivamente. Rust ci avvisa di ciò:

```console
$ cargo build
   Compiling myprogram v0.1.0 (file:///projects/myprogram)
warning: variable does not need to be mutable
 --> src/main.rs:2:9
  |
2 |     let mut x = 0;
  |         ----^
  |         |
  |         help: remove this `mut`
  |
  = note: `#[warn(unused_mut)]` on by default
```

L'avviso suggerisce di rimuovere la parola chiave `mut`. Possiamo applicare automaticamente quel suggerimento utilizzando lo strumento `rustfix` eseguendo il comando `cargo fix`:

```console
$ cargo fix
    Checking myprogram v0.1.0 (file:///projects/myprogram)
      Fixing src/main.rs (1 fix)
    Finished dev [unoptimized + debuginfo] target(s) in 0.59s
```

Quando guardiamo di nuovo _src/main.rs_, vedremo che `cargo fix` ha modificato il codice:

<span class="filename">Nome file: src/main.rs</span>

```rust
fn main() {
    let x = 42;
    println!("{x}");
}
```

La variabile `x` è ora immutabile e l'avviso non appare più.

Puoi anche usare il comando `cargo fix` per transizionare il tuo codice tra diverse edizioni di Rust. Le edizioni sono trattate nell'[Appendice E][editions]<!-- ignore -->.

### Ulteriori lint con Clippy {#more-lints-with-clippy}

Lo strumento Clippy è una raccolta di lint per analizzare il tuo codice in modo da poter individuare errori comuni e migliorare il tuo codice Rust. Clippy è incluso nelle installazioni standard di Rust.

Per eseguire i lint di Clippy su qualsiasi progetto Cargo, inserisci il seguente comando:

```console
$ cargo clippy
```

Ad esempio, supponiamo di scrivere un programma che utilizza un'approssimazione di una costante matematica, come pi, come fa questo programma:

<Listing file-name="src/main.rs">

```rust
fn main() {
    let x = 3.1415;
    let r = 8.0;
    println!("the area of the circle is {}", x * r * r);
}
```

</Listing>

L'esecuzione di `cargo clippy` su questo progetto produce questo errore:

```text
error: approximate value of `f{32, 64}::consts::PI` found
 --> src/main.rs:2:13
  |
2 |     let x = 3.1415;
  |             ^^^^^^
  |
  = note: `#[deny(clippy::approx_constant)]` on by default
  = help: consider using the constant directly
  = help: for further information visit https://rust-lang.github.io/rust-clippy/master/index.html#approx_constant
```

Questo errore ti informa che Rust ha già una costante `PI` più precisa definita e che il tuo programma sarebbe più corretto se utilizzassi la costante invece del valore approssimato. Dovresti quindi modificare il tuo codice per utilizzare la costante `PI`.

Il codice seguente non produce alcun errore o avviso da parte di Clippy:

<Listing file-name="src/main.rs">

```rust
fn main() {
    let x = std::f64::consts::PI;
    let r = 8.0;
    println!("the area of the circle is {}", x * r * r);
}
```

</Listing>

Per maggiori informazioni su Clippy, consulta la [sua documentazione][clippy].

### Integrazione IDE utilizzando `rust-analyzer` {#ide-integration-using-rust-analyzer}

Per facilitare l'integrazione con gli IDE, la community di Rust raccomanda l'uso di [`rust-analyzer`][rust-analyzer]<!-- ignore -->. Questo strumento è un insieme di utility incentrate sul compilatore che parlano il [Language Server Protocol][lsp]<!-- ignore -->, che è una specifica per gli IDE e i linguaggi di programmazione per comunicare tra loro. Diversi client possono usare `rust-analyzer`, come ad esempio [il plug-in Rust analyzer per Visual Studio Code][vscode].

Visita la [pagina principale][rust-analyzer]<!-- ignore --> del progetto `rust-analyzer` per le istruzioni di installazione, quindi installa il supporto per il language server nel tuo IDE specifico. Il tuo IDE acquisirà funzionalità come il completamento automatico, il salto alla definizione e gli errori in linea.

[rustfmt]: https://github.com/rust-lang/rustfmt
[editions]: appendix-05-editions.md
[clippy]: https://github.com/rust-lang/rust-clippy
[rust-analyzer]: https://rust-analyzer.github.io
[lsp]: http://langserver.org/
[vscode]: https://marketplace.visualstudio.com/items?itemName=rust-lang.rust-analyzer
