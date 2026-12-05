## Workspaces di Cargo {#cargo-workspaces}

Nel Capitolo 12, abbiamo creato un pacchetto che includeva un crate binario e un crate libreria. Man mano che il tuo progetto si sviluppa, potresti scoprire che il crate libreria continua a crescere e vorresti dividere ulteriormente il tuo pacchetto in più crate libreria. Cargo offre una funzionalità chiamata _workspaces_ che può aiutare a gestire più pacchetti correlati che vengono sviluppati in parallelo.

### Creare un Workspace {#creating-a-workspace}

Un _workspace_ è un insieme di pacchetti che condividono lo stesso _Cargo.lock_ e la stessa directory di output. Creiamo un progetto utilizzando un workspace: useremo codice banale per poterci concentrare sulla struttura del workspace. Ci sono diversi modi per strutturare un workspace, quindi ne mostreremo solo uno comune. Avremo un workspace contenente un binario e due librerie. Il binario, che fornirà la funzionalità principale, dipenderà dalle due librerie. Una libreria fornirà una funzione `add_one` e l'altra libreria una funzione `add_two`. Questi tre crate faranno parte dello stesso workspace. Iniziamo creando una nuova directory per il workspace:

```console
$ mkdir add
$ cd add
```

Successivamente, nella directory _add_, creiamo il file _Cargo.toml_ che configurerà l'intero workspace. Questo file non avrà una sezione `[package]`. Invece, inizierà con una sezione `[workspace]` che ci permetterà di aggiungere membri al workspace. Ci assicuriamo anche di utilizzare la versione più recente e avanzata dell'algoritmo di risoluzione di Cargo nel nostro workspace impostando il valore `resolver` a `"3"`:

<span class="filename">Nome file: Cargo.toml</span>

```toml
{{#include ../listings/ch14-more-about-cargo/no-listing-01-workspace/add/Cargo.toml}}
```

Ora, creeremo il crate binario `adder` eseguendo `cargo new` all'interno della directory _add_:

<!-- manual-regeneration
cd listings/ch14-more-about-cargo/output-only-01-adder-crate/add
remove `members = ["adder"]` from Cargo.toml
rm -rf adder
cargo new adder
copy output below
-->

```console
$ cargo new adder
     Created binary (application) `adder` package
      Adding `adder` as member of workspace at `file:///projects/add`
```

Eseguire `cargo new` all'interno di un workspace aggiunge automaticamente anche il nuovo pacchetto creato alla chiave `members` nella definizione `[workspace]` nel _Cargo.toml_ del workspace, in questo modo:

```toml
{{#include ../listings/ch14-more-about-cargo/output-only-01-adder-crate/add/Cargo.toml}}
```

A questo punto, possiamo costruire il workspace eseguendo `cargo build`. I file nella tua directory _add_ dovrebbero apparire così:

```text
├── Cargo.lock
├── Cargo.toml
├── adder
│   ├── Cargo.toml
│   └── src
│       └── main.rs
└── target
```

Il workspace ha una sola directory _target_ al livello superiore in cui verranno posizionati gli artefatti compilati; il pacchetto `adder` non ha una propria directory _target_. Anche se eseguissimo `cargo build` dall'interno della directory _adder_, gli artefatti compilati finirebbero comunque in _add/target_ anziché in _add/adder/target_. Cargo struttura la directory _target_ in un workspace in questo modo perché i crate in un workspace sono destinati a dipendere l'uno dall'altro. Se ogni crate avesse la propria directory _target_, ogni crate dovrebbe ricompilare ciascuno degli altri crate nel workspace per posizionare gli artefatti nella propria directory _target_. Condividendo una sola directory _target_, i crate possono evitare ricompilazioni non necessarie.

### Creare il Secondo Pacchetto nel Workspace {#creating-the-second-package-in-the-workspace}

Successivamente, creiamo un altro pacchetto membro nel workspace e chiamiamolo `add_one`. Genera un nuovo crate libreria chiamato `add_one`:

<!-- manual-regeneration
cd listings/ch14-more-about-cargo/output-only-02-add-one/add
remove `"add_one"` from `members` list in Cargo.toml
rm -rf add_one
cargo new add_one --lib
copy output below
-->

```console
$ cargo new add_one --lib
     Created library `add_one` package
      Adding `add_one` as member of workspace at `file:///projects/add`
```

Il _Cargo.toml_ di livello superiore ora includerà il percorso _add_one_ nella lista `members`:

<span class="filename">Nome file: Cargo.toml</span>

```toml
{{#include ../listings/ch14-more-about-cargo/no-listing-02-workspace-with-two-crates/add/Cargo.toml}}
```

La tua directory _add_ dovrebbe ora avere queste directory e file:

```text
├── Cargo.lock
├── Cargo.toml
├── add_one
│   ├── Cargo.toml
│   └── src
│       └── lib.rs
├── adder
│   ├── Cargo.toml
│   └── src
│       └── main.rs
└── target
```

Nel file _add_one/src/lib.rs_, aggiungiamo una funzione `add_one`:

<span class="filename">Nome file: add_one/src/lib.rs</span>

```rust,noplayground
{{#rustdoc_include ../listings/ch14-more-about-cargo/no-listing-02-workspace-with-two-crates/add/add_one/src/lib.rs}}
```

Ora possiamo far dipendere il pacchetto `adder` con il nostro binario dal pacchetto `add_one` che contiene la nostra libreria. Per prima cosa, dovremo aggiungere una dipendenza di percorso su `add_one` in _adder/Cargo.toml_.

<span class="filename">Nome file: adder/Cargo.toml</span>

```toml
{{#include ../listings/ch14-more-about-cargo/no-listing-02-workspace-with-two-crates/add/adder/Cargo.toml:6:7}}
```

Cargo non presume che i crate in un workspace dipendano l'uno dall'altro, quindi dobbiamo essere espliciti sulle relazioni di dipendenza.

Successivamente, usiamo la funzione `add_one` (dal crate `add_one`) nel crate `adder`. Apri il file _adder/src/main.rs_ e modifica la funzione `main` per chiamare la funzione `add_one`, come nella Lista 14-7.

<Listing number="14-7" file-name="adder/src/main.rs" caption="Utilizzo del crate libreria `add_one` dal crate `adder`">

```rust,ignore
{{#rustdoc_include ../listings/ch14-more-about-cargo/listing-14-07/add/adder/src/main.rs}}
```

</Listing>

Costruiamo il workspace eseguendo `cargo build` nella directory _add_ di livello superiore!

<!-- manual-regeneration
cd listings/ch14-more-about-cargo/listing-14-07/add
cargo build
copy output below; the output updating script doesn't handle subdirectories in paths properly
-->

```console
$ cargo build
   Compiling add_one v0.1.0 (file:///projects/add/add_one)
   Compiling adder v0.1.0 (file:///projects/add/adder)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.22s
```

Per eseguire il crate binario dalla directory _add_, possiamo specificare quale pacchetto nel workspace vogliamo eseguire utilizzando l'argomento `-p` e il nome del pacchetto con `cargo run`:

<!-- manual-regeneration
cd listings/ch14-more-about-cargo/listing-14-07/add
cargo run -p adder
copy output below; the output updating script doesn't handle subdirectories in paths properly
-->

```console
$ cargo run -p adder
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.00s
     Running `target/debug/adder`
Hello, world! 10 plus one is 11!
```

Questo esegue il codice in _adder/src/main.rs_, che dipende dal crate `add_one`.

<!-- Old headings. Do not remove or links may break. -->

<a id="depending-on-an-external-package-in-a-workspace"></a>

### Dipendere da un Pacchetto Esterno {#depending-on-an-external-package}

Nota che il workspace ha un solo file _Cargo.lock_ al livello superiore, piuttosto che avere un _Cargo.lock_ nella directory di ogni crate. Questo assicura che tutti i crate utilizzino la stessa versione di tutte le dipendenze. Se aggiungiamo il pacchetto `rand` ai file _adder/Cargo.toml_ e _add_one/Cargo.toml_, Cargo risolverà entrambi a una sola versione di `rand` e la registrerà nell'unico _Cargo.lock_. Far sì che tutti i crate nel workspace utilizzino le stesse dipendenze significa che i crate saranno sempre compatibili tra loro. Aggiungiamo il crate `rand` alla sezione `[dependencies]` nel file _add_one/Cargo.toml_ in modo da poter usare il crate `rand` nel crate `add_one`:

<!-- When updating the version of `rand` used, also update the version of
`rand` used in these files so they all match:
* ch02-00-guessing-game-tutorial.md
* ch07-04-bringing-paths-into-scope-with-the-use-keyword.md
-->

<span class="filename">Nome file: add_one/Cargo.toml</span>

```toml
{{#include ../listings/ch14-more-about-cargo/no-listing-03-workspace-with-external-dependency/add/add_one/Cargo.toml:6:7}}
```

Ora possiamo aggiungere `use rand;` al file _add_one/src/lib.rs_, e costruire l'intero workspace eseguendo `cargo build` nella directory _add_ porterà in e compilerà il crate `rand`. Otterremo un avvertimento perché non ci stiamo riferendo al `rand` che abbiamo portato nell'ambito (scope):

<!-- manual-regeneration
cd listings/ch14-more-about-cargo/no-listing-03-workspace-with-external-dependency/add
cargo build
copy output below; the output updating script doesn't handle subdirectories in paths properly
-->

```console
$ cargo build
    Updating crates.io index
  Downloaded rand v0.8.5
   --snip--
   Compiling rand v0.8.5
   Compiling add_one v0.1.0 (file:///projects/add/add_one)
warning: unused import: `rand`
 --> add_one/src/lib.rs:1:5
  |
1 | use rand;
  |     ^^^^
  |
  = note: `#[warn(unused_imports)]` on by default

warning: `add_one` (lib) generated 1 warning (run `cargo fix --lib -p add_one` to apply 1 suggestion)
   Compiling adder v0.1.0 (file:///projects/add/adder)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.95s
```

Il _Cargo.lock_ di livello superiore ora contiene informazioni sulla dipendenza di `add_one` su `rand`. Tuttavia, anche se `rand` è usato da qualche parte nel workspace, non possiamo usarlo in altri crate nel workspace a meno che non aggiungiamo `rand` anche ai loro file _Cargo.toml_. Ad esempio, se aggiungiamo `use rand;` al file _adder/src/main.rs_ per il pacchetto `adder`, otterremo un errore:

<!-- manual-regeneration
cd listings/ch14-more-about-cargo/output-only-03-use-rand/add
cargo build
copy output below; the output updating script doesn't handle subdirectories in paths properly
-->

```console
$ cargo build
  --snip--
   Compiling adder v0.1.0 (file:///projects/add/adder)
error[E0432]: unresolved import `rand`
 --> adder/src/main.rs:2:5
  |
2 | use rand;
  |     ^^^^ no external crate `rand`
```

Per correggere questo, modifica il file _Cargo.toml_ per il pacchetto `adder` e indica che `rand` è una dipendenza anche per esso. Costruire il pacchetto `adder` aggiungerà `rand` alla lista delle dipendenze per `adder` in _Cargo.lock_, ma non verranno scaricate copie aggiuntive di `rand`. Cargo assicurerà che ogni crate in ogni pacchetto nel workspace che usa il pacchetto `rand` utilizzi la stessa versione, purché specifichino versioni compatibili di `rand`, risparmiando spazio e assicurando che i crate nel workspace siano compatibili tra loro.

Se i crate nel workspace specificano versioni incompatibili della stessa dipendenza, Cargo risolverà ciascuna di esse ma cercherà comunque di risolvere il minor numero possibile di versioni.

Nota che Cargo assicura la compatibilità solo all'interno delle regole della [Versionamento Semantico]. Ad esempio, supponiamo che un workspace abbia un crate che dipende da `rand` 0.8.0, e un altro crate che dipende da `rand` 0.8.1. Le regole semver dicono che 0.8.1 è compatibile con 0.8.0, quindi entrambi i crate dipenderanno da 0.8.1 (o potenzialmente da una patch più recente, come 0.8.2). Ma se un crate dipende da `rand` 0.7.0 e un altro da `rand` 0.8.0, quelle versioni sono incompatibili secondo il versionamento semantico. Pertanto, Cargo utilizzerà una versione diversa di `rand` per ogni crate.

### Aggiungere un Test a un Workspace {#adding-a-test-to-a-workspace}

Per un ulteriore miglioramento, aggiungiamo un test della funzione `add_one::add_one` all'interno del crate `add_one`:

<span class="filename">Nome file: add_one/src/lib.rs</span>

```rust,noplayground
{{#rustdoc_include ../listings/ch14-more-about-cargo/no-listing-04-workspace-with-tests/add/add_one/src/lib.rs}}
```

Ora esegui `cargo test` nella directory _add_ di livello superiore. Eseguire `cargo test` in un workspace strutturato come questo eseguirà i test per tutti i crate nel workspace:

<!-- manual-regeneration
cd listings/ch14-more-about-cargo/no-listing-04-workspace-with-tests/add
cargo test
copy output below; the output updating script doesn't handle subdirectories in
paths properly
-->

```console
$ cargo test
   Compiling add_one v0.1.0 (file:///projects/add/add_one)
   Compiling adder v0.1.0 (file:///projects/add/adder)
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.20s
     Running unittests src/lib.rs (target/debug/deps/add_one-93c49ee75dc46543)

running 1 test
test tests::it_works ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

     Running unittests src/main.rs (target/debug/deps/adder-3a47283c568d2b6a)

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests add_one

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

La prima sezione dell'output mostra che il test `it_works` nel crate `add_one` è passato. La sezione successiva mostra che non sono stati trovati test nel crate `adder`, e poi l'ultima sezione mostra che non sono stati trovati test di documentazione nel crate `add_one`.

Possiamo anche eseguire i test per un particolare crate in un workspace dalla directory di livello superiore utilizzando il flag `-p` e specificando il nome del crate che vogliamo testare:

<!-- manual-regeneration
cd listings/ch14-more-about-cargo/no-listing-04-workspace-with-tests/add
cargo test -p add_one
copy output below; the output updating script doesn't handle subdirectories in paths properly
-->

```console
$ cargo test -p add_one
    Finished `test` profile [unoptimized + debuginfo] target(s) in 0.00s
     Running unittests src/lib.rs (target/debug/deps/add_one-93c49ee75dc46543)

running 1 test
test tests::it_works ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

   Doc-tests add_one

running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

Questo output mostra che `cargo test` ha eseguito solo i test per il crate `add_one` e non ha eseguito i test del crate `adder`.

Se pubblichi i crate nel workspace su
[crates.io](https://crates.io/)<!-- ignore -->, ogni crate nel workspace
dovrà essere pubblicato separatamente. Come per `cargo test`, possiamo pubblicare
un particolare crate nel nostro workspace utilizzando il flag `-p` e specificando
il nome del crate che vogliamo pubblicare.

Per ulteriore pratica, aggiungi un crate `add_two` a questo workspace in modo simile al crate `add_one`!

Man mano che il tuo progetto cresce, considera l'uso di un workspace: ti consente di lavorare con componenti più piccoli e più facili da capire piuttosto che con un unico grande blocco di codice. Inoltre, mantenere i crate in un workspace può rendere più facile il coordinamento tra i crate se vengono spesso modificati contemporaneamente.

{{#quiz ../quizzes/ch14-03-cargo-workspaces.toml}}

[Semantic Versioning]: https://semver.org/
