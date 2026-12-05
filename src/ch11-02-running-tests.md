## Controllare come vengono eseguiti i test {#controlling-how-tests-are-run}

Proprio come `cargo run` compila il tuo codice e poi esegue il binario risultante, `cargo test` compila il tuo codice in modalità test ed esegue il binario di test risultante. Il comportamento predefinito del binario prodotto da `cargo test` è eseguire tutti i test in parallelo e catturare l'output generato durante l'esecuzione dei test, impedendo che l'output venga visualizzato e rendendo più facile leggere l'output relativo ai risultati dei test. Tuttavia, puoi specificare opzioni da riga di comando per modificare questo comportamento predefinito.

Alcune opzioni da riga di comando vengono passate a `cargo test`, mentre altre vengono passate al binario di test risultante. Per separare questi due tipi di argomenti, elenca gli argomenti destinati a `cargo test`, seguiti dal separatore `--`, e poi quelli destinati al binario di test. Eseguire `cargo test --help` mostra le opzioni che puoi usare con `cargo test`, mentre eseguire `cargo test -- --help` mostra le opzioni che puoi usare dopo il separatore. Queste opzioni sono anche documentate nella [sezione “Tests” di _The `rustc` Book_][tests].

[tests]: https://doc.rust-lang.org/rustc/tests/index.html

### Eseguire i test in parallelo o consecutivamente {#running-tests-in-parallel-or-consecutively}

Quando esegui più test, per impostazione predefinita vengono eseguiti in parallelo utilizzando i thread, il che significa che terminano più rapidamente e ottieni un feedback prima. Poiché i test vengono eseguiti contemporaneamente, devi assicurarti che i tuoi test non dipendano l'uno dall'altro o da uno stato condiviso, incluso un ambiente condiviso, come la directory di lavoro corrente o le variabili d'ambiente.

Ad esempio, supponiamo che ciascuno dei tuoi test esegua del codice che crea un file su disco chiamato _test-output.txt_ e scrive alcuni dati in quel file. Poi, ogni test legge i dati in quel file e asserisce che il file contiene un valore particolare, che è diverso per ogni test. Poiché i test vengono eseguiti contemporaneamente, un test potrebbe sovrascrivere il file nel tempo tra la scrittura e la lettura da parte di un altro test. Il secondo test fallirà quindi, non perché il codice sia errato, ma perché i test hanno interferito tra loro durante l'esecuzione in parallelo. Una soluzione è assicurarsi che ogni test scriva su un file diverso; un'altra soluzione è eseguire i test uno alla volta.

Se non vuoi eseguire i test in parallelo o se desideri un controllo più granulare sul numero di thread utilizzati, puoi passare il flag `--test-threads` e il numero di thread che vuoi usare al binario di test. Dai un'occhiata al seguente esempio:

```console
$ cargo test -- --test-threads=1
```

Abbiamo impostato il numero di thread di test a `1`, indicando al programma di non usare alcun parallelismo. Eseguire i test usando un solo thread richiederà più tempo rispetto all'esecuzione in parallelo, ma i test non interferiranno tra loro se condividono lo stato.

### Mostrare l'output delle funzioni {#showing-function-output}

Per impostazione predefinita, se un test passa, la libreria di test di Rust cattura tutto ciò che viene stampato sull'output standard. Ad esempio, se chiamiamo `println!` in un test e il test passa, non vedremo l'output di `println!` nel terminale; vedremo solo la riga che indica che il test è passato. Se un test fallisce, vedremo tutto ciò che è stato stampato sull'output standard insieme al resto del messaggio di errore.

Come esempio, la Lista 11-10 mostra una funzione stupida che stampa il valore del suo parametro e restituisce 10, insieme a un test che passa e un test che fallisce.

<Listing number="11-10" file-name="src/lib.rs" caption="Test per una funzione che chiama `println!`">

```rust,panics,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-10/src/lib.rs}}
```

</Listing>

Quando eseguiamo questi test con `cargo test`, vedremo il seguente output:

```console
{{#include ../listings/ch11-writing-automated-tests/listing-11-10/output.txt}}
```

Nota che in nessun punto di questo output vediamo `I got the value 4`, che viene stampato quando viene eseguito il test che passa. Quell'output è stato catturato. L'output del test fallito, `I got the value 8`, appare nella sezione del riepilogo dei risultati dei test, che mostra anche la causa del fallimento del test.

Se vogliamo vedere i valori stampati anche per i test che passano, possiamo dire a Rust di mostrare anche l'output dei test riusciti con `--show-output`:

```console
$ cargo test -- --show-output
```

Quando eseguiamo di nuovo i test nella Lista 11-10 con il flag `--show-output`, vediamo il seguente output:

```console
{{#include ../listings/ch11-writing-automated-tests/output-only-01-show-output/output.txt}}
```

### Eseguire un sottoinsieme di test per nome {#running-a-subset-of-tests-by-name}

A volte l'esecuzione di una suite di test completa può richiedere molto tempo. Se stai lavorando su codice in un'area specifica, potresti voler eseguire solo i test relativi a quel codice. Puoi scegliere quali test eseguire passando a `cargo test` il nome o i nomi dei test che vuoi eseguire come argomento.

Per dimostrare come eseguire un sottoinsieme di test, creeremo prima tre test per la nostra funzione `add_two`, come mostrato nella Lista 11-11, e sceglieremo quali eseguire.

<Listing number="11-11" file-name="src/lib.rs" caption="Tre test con tre nomi diversi">

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-11/src/lib.rs}}
```

</Listing>

Se eseguiamo i test senza passare alcun argomento, come abbiamo visto in precedenza, tutti i test verranno eseguiti in parallelo:

```console
{{#include ../listings/ch11-writing-automated-tests/listing-11-11/output.txt}}
```

#### Eseguire singoli test {#running-single-tests}

Possiamo passare il nome di qualsiasi funzione di test a `cargo test` per eseguire solo quel test:

```console
{{#include ../listings/ch11-writing-automated-tests/output-only-02-single-test/output.txt}}
```

È stato eseguito solo il test con il nome `one_hundred`; gli altri due test non corrispondevano a quel nome. L'output dei test ci fa sapere che avevamo altri test che non sono stati eseguiti mostrando `2 filtered out` alla fine.

Non possiamo specificare i nomi di più test in questo modo; verrà utilizzato solo il primo valore dato a `cargo test`. Ma c'è un modo per eseguire più test.

#### Filtrare per eseguire più test {#filtering-to-run-multiple-tests}

Possiamo specificare una parte del nome di un test, e qualsiasi test il cui nome corrisponda a quel valore verrà eseguito. Ad esempio, poiché due dei nomi dei nostri test contengono `add`, possiamo eseguire quei due test eseguendo `cargo test add`:

```console
{{#include ../listings/ch11-writing-automated-tests/output-only-03-multiple-tests/output.txt}}
```

Questo comando ha eseguito tutti i test con `add` nel nome e ha filtrato il test chiamato `one_hundred`. Nota anche che il modulo in cui appare un test diventa parte del nome del test, quindi possiamo eseguire tutti i test in un modulo filtrando per il nome del modulo.

<!-- Vecchie intestazioni. Non rimuovere o i link potrebbero rompersi. -->

<a id="ignoring-some-tests-unless-specifically-requested"></a>

### Ignorare i test a meno che non siano specificamente richiesti {#ignoring-tests-unless-specifically-requested}

A volte alcuni test specifici possono richiedere molto tempo per essere eseguiti, quindi potresti volerli escludere durante la maggior parte delle esecuzioni di `cargo test`. Invece di elencare come argomento tutti i test che vuoi eseguire, puoi annotare i test che richiedono molto tempo usando l'attributo `ignore` per escluderli, come mostrato qui:

<span class="filename">Nome file: src/lib.rs</span>

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-11-ignore-a-test/src/lib.rs:here}}
```

Dopo `#[test]`, aggiungiamo la riga `#[ignore]` al test che vogliamo escludere. Ora, quando eseguiamo i nostri test, `it_works` viene eseguito, ma `expensive_test` no:

```console
{{#include ../listings/ch11-writing-automated-tests/no-listing-11-ignore-a-test/output.txt}}
```

La funzione `expensive_test` è elencata come `ignored`. Se vogliamo eseguire solo i test ignorati, possiamo usare `cargo test -- --ignored`:

```console
{{#include ../listings/ch11-writing-automated-tests/output-only-04-running-ignored/output.txt}}
```

Controllando quali test vengono eseguiti, puoi assicurarti che i risultati di `cargo test` vengano restituiti rapidamente. Quando sei in un punto in cui ha senso controllare i risultati dei test `ignored` e hai il tempo di aspettare i risultati, puoi eseguire `cargo test -- --ignored`. Se vuoi eseguire tutti i test, siano essi ignorati o meno, puoi eseguire `cargo test -- --include-ignored`.

{{#quiz ../quizzes/ch11-02-running-tests.toml}}
