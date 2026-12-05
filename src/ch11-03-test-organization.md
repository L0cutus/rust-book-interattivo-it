## Organizzazione dei test {#test-organization}

Come menzionato all'inizio del capitolo, il testing è una disciplina complessa e persone diverse utilizzano terminologia e organizzazione differenti. La community Rust pensa ai test in termini di due categorie principali: unit test e test di integrazione. Gli _unit test_ sono piccoli e più mirati, testano un modulo in isolamento alla volta e possono testare interfacce private. I _test di integrazione_ sono interamente esterni alla tua libreria e usano il tuo codice nello stesso modo in cui lo userebbe qualsiasi altro codice esterno, utilizzando solo l'interfaccia pubblica e potenzialmente esercitando più moduli per test.

Scrivere entrambi i tipi di test è importante per garantire che le parti della tua libreria facciano ciò che ti aspetti, sia separatamente che insieme.

### Unit Test {#unit-tests}

Lo scopo degli unit test è testare ogni unità di codice in isolamento dal resto del codice per individuare rapidamente dove il codice funziona o non funziona come previsto. Metterai gli unit test nella directory _src_ in ogni file con il codice che stanno testando. La convenzione è creare un modulo chiamato `tests` in ogni file per contenere le funzioni di test e annotare il modulo con `cfg(test)`.

#### Il modulo `tests` e `#[cfg(test)]` {#the-tests-module-and-cfgtest}

L'annotazione `#[cfg(test)]` sul modulo `tests` dice a Rust di compilare ed eseguire il codice di test solo quando esegui `cargo test`, non quando esegui `cargo build`. Questo fa risparmiare tempo di compilazione quando vuoi solo costruire la libreria e fa risparmiare spazio nell'artefatto compilato risultante perché i test non sono inclusi. Vedrai che poiché i test di integrazione vanno in una directory diversa, non hanno bisogno dell'annotazione `#[cfg(test)]`. Tuttavia, poiché gli unit test vanno negli stessi file del codice, userai `#[cfg(test)]` per specificare che non dovrebbero essere inclusi nel risultato compilato.

Ricorda che quando abbiamo generato il nuovo progetto `adder` nella prima sezione di questo capitolo, Cargo ha generato questo codice per noi:

<span class="filename">Filename: src/lib.rs</span>

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-01/src/lib.rs}}
```

Sul modulo `tests` generato automaticamente, l'attributo `cfg` sta per _configuration_ (configurazione) e dice a Rust che l'elemento seguente dovrebbe essere incluso solo data una certa opzione di configurazione. In questo caso, l'opzione di configurazione è `test`, che è fornita da Rust per compilare ed eseguire i test. Utilizzando l'attributo `cfg`, Cargo compila il nostro codice di test solo se eseguiamo attivamente i test con `cargo test`. Questo include eventuali funzioni di supporto che potrebbero essere all'interno di questo modulo, oltre alle funzioni annotate con `#[test]`.

<!-- Old headings. Do not remove or links may break. -->

<a id="testing-private-functions"></a>

#### Test di funzioni private {#private-function-tests}

C'è un dibattito all'interno della community del testing sul fatto che le funzioni private debbano o meno essere testate direttamente, e altri linguaggi rendono difficile o impossibile testare le funzioni private. Indipendentemente dall'ideologia di testing a cui aderisci, le regole di privacy di Rust ti permettono di testare le funzioni private. Considera il codice nella Listing 11-12 con la funzione privata `internal_adder`.

<Listing number="11-12" file-name="src/lib.rs" caption="Testing a private function">

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-12/src/lib.rs}}
```

</Listing>

Nota che la funzione `internal_adder` non è marcata come `pub`. I test sono solo codice Rust, e il modulo `tests` è solo un altro modulo. Come abbiamo discusso in ["Percorsi per riferirsi a un elemento nell'albero dei moduli"][paths]<!-- ignore -->, gli elementi nei moduli figli possono usare gli elementi nei loro moduli antenati. In questo test, portiamo tutti gli elementi appartenenti al genitore del modulo `tests` nell'ambito (scope) con `use super::*`, e poi il test può chiamare `internal_adder`. Se non pensi che le funzioni private debbano essere testate, non c'è nulla in Rust che ti costringerà a farlo.

### Test di integrazione {#integration-tests}

In Rust, i test di integrazione sono interamente esterni alla tua libreria. Usano la tua libreria nello stesso modo in cui lo farebbe qualsiasi altro codice, il che significa che possono chiamare solo le funzioni che fanno parte dell'API pubblica della tua libreria. Il loro scopo è verificare che molte parti della tua libreria funzionino insieme correttamente. Unità di codice che funzionano correttamente da sole potrebbero avere problemi quando integrate, quindi la copertura dei test del codice integrato è importante anch'essa. Per creare test di integrazione, hai prima bisogno di una directory _tests_.

#### La directory _tests_ {#the-tests-directory}

Creiamo una directory _tests_ al livello superiore della directory del nostro progetto, accanto a _src_. Cargo sa di cercare i file di test di integrazione in questa directory. Possiamo poi creare tutti i file di test che vogliamo, e Cargo compilerà ciascuno dei file come un crate individuale.

Creiamo un test di integrazione. Con il codice nella Listing 11-12 ancora nel file _src/lib.rs_, crea una directory _tests_ e crea un nuovo file chiamato _tests/integration_test.rs_. La tua struttura di directory dovrebbe essere simile a questa:

```text
adder
├── Cargo.lock
├── Cargo.toml
├── src
│   └── lib.rs
└── tests
    └── integration_test.rs
```

Inserisci il codice della Listing 11-13 nel file _tests/integration_test.rs_.

<Listing number="11-13" file-name="tests/integration_test.rs" caption="An integration test of a function in the `adder` crate">

```rust,ignore
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-13/tests/integration_test.rs}}
```

</Listing>

Ogni file nella directory _tests_ è un crate separato, quindi dobbiamo portare la nostra libreria nell'ambito di ogni crate di test. Per questo motivo, aggiungiamo `use adder::add_two;` all'inizio del codice, cosa che non ci serviva negli unit test.

Non abbiamo bisogno di annotare alcun codice in _tests/integration_test.rs_ con `#[cfg(test)]`. Cargo tratta la directory _tests_ in modo speciale e compila i file in questa directory solo quando eseguiamo `cargo test`. Esegui `cargo test` ora:

```console
{{#include ../listings/ch11-writing-automated-tests/listing-11-13/output.txt}}
```

Le tre sezioni dell'output includono gli unit test, il test di integrazione e i doc test. Nota che se un test in una sezione fallisce, le sezioni successive non verranno eseguite. Ad esempio, se un unit test fallisce, non ci sarà alcun output per i test di integrazione e i doc test, perché quei test verranno eseguiti solo se tutti gli unit test passano.

La prima sezione per gli unit test è la stessa che abbiamo visto finora: una riga per ogni unit test (uno chiamato `internal` che abbiamo aggiunto nella Listing 11-12) e poi una riga di riepilogo per gli unit test.

La sezione dei test di integrazione inizia con la riga `Running tests/integration_test.rs`. Successivamente, c'è una riga per ogni funzione di test in quel test di integrazione e una riga di riepilogo per i risultati del test di integrazione appena prima che inizi la sezione `Doc-tests adder`.

Ogni file di test di integrazione ha la sua sezione, quindi se aggiungiamo più file nella directory _tests_, ci saranno più sezioni di test di integrazione.

Possiamo comunque eseguire una particolare funzione di test di integrazione specificando il nome della funzione di test come argomento a `cargo test`. Per eseguire tutti i test in un particolare file di test di integrazione, usa l'argomento `--test` di `cargo test` seguito dal nome del file:

```console
{{#include ../listings/ch11-writing-automated-tests/output-only-05-single-integration/output.txt}}
```

Questo comando esegue solo i test nel file _tests/integration_test.rs_.

#### Sottomoduli nei test di integrazione {#submodules-in-integration-tests}

Man mano che aggiungi più test di integrazione, potresti voler creare più file nella directory _tests_ per organizzarli; ad esempio, puoi raggruppare le funzioni di test in base alla funzionalità che stanno testando. Come menzionato in precedenza, ogni file nella directory _tests_ è compilato come un proprio crate separato, il che è utile per creare ambiti (scope) separati per imitare più da vicino il modo in cui gli utenti finali useranno il tuo crate. Tuttavia, questo significa che i file nella directory _tests_ non condividono lo stesso comportamento dei file in _src_, come hai imparato nel Capitolo 7 riguardo a come separare il codice in moduli e file.

Il comportamento diverso dei file nella directory _tests_ è più evidente quando hai un insieme di funzioni di supporto da usare in più file di test di integrazione, e provi a seguire i passaggi nella sezione ["Separare i moduli in file diversi"][separating-modules-into-files]<!-- ignore --> del Capitolo 7 per estrarle in un modulo comune. Ad esempio, se creiamo _tests/common.rs_ e mettiamo una funzione chiamata `setup` in essa, possiamo aggiungere del codice a `setup` che vogliamo chiamare da più funzioni di test in più file di test:

<span class="filename">Filename: tests/common.rs</span>

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-12-shared-test-code-problem/tests/common.rs}}
```

Quando eseguiamo di nuovo i test, vedremo una nuova sezione nell'output dei test per il file _common.rs_, anche se questo file non contiene alcuna funzione di test né abbiamo chiamato la funzione `setup` da nessuna parte:

```console
{{#include ../listings/ch11-writing-automated-tests/no-listing-12-shared-test-code-problem/output.txt}}
```

Avere `common` che appare nei risultati dei test con `running 0 tests` visualizzato per esso non è ciò che volevamo. Volevamo solo condividere del codice con gli altri file di test di integrazione. Per evitare che `common` appaia nell'output dei test, invece di creare _tests/common.rs_, creeremo _tests/common/mod.rs_. La directory del progetto ora ha questo aspetto:

```text
├── Cargo.lock
├── Cargo.toml
├── src
│   └── lib.rs
└── tests
    ├── common
    │   └── mod.rs
    └── integration_test.rs
```

Questa è la vecchia convenzione di denominazione che Rust comprende anche, che abbiamo menzionato in ["Percorsi di file alternativi"][alt-paths]<!-- ignore --> nel Capitolo 7. Nominare il file in questo modo dice a Rust di non trattare il modulo `common` come un file di test di integrazione. Quando spostiamo il codice della funzione `setup` in _tests/common/mod.rs_ e cancelliamo il file _tests/common.rs_, la sezione nell'output dei test non apparirà più. I file nelle sottodirectory della directory _tests_ non vengono compilati come crate separati o non hanno sezioni nell'output dei test.

Dopo aver creato _tests/common/mod.rs_, possiamo usarlo da uno qualsiasi dei file di test di integrazione come modulo. Ecco un esempio di chiamata alla funzione `setup` dal test `it_adds_two` in _tests/integration_test.rs_:

<span class="filename">Filename: tests/integration_test.rs</span>

```rust,ignore
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-13-fix-shared-test-code-problem/tests/integration_test.rs}}
```

Nota che la dichiarazione `mod common;` è la stessa della dichiarazione del modulo che abbiamo dimostrato nella Listing 7-21. Poi, nella funzione di test, possiamo chiamare la funzione `common::setup()`.

#### Test di integrazione per crate binari {#integration-tests-for-binary-crates}

Se il nostro progetto è un crate binario che contiene solo un file _src/main.rs_ e non ha un file _src/lib.rs_, non possiamo creare test di integrazione nella directory _tests_ e portare le funzioni definite nel file _src/main.rs_ nell'ambito con un'istruzione `use`. Solo i crate libreria espongono funzioni che altri crate possono usare; i crate binari sono destinati a essere eseguiti da soli.

Questo è uno dei motivi per cui i progetti Rust che forniscono un binario hanno un file _src/main.rs_ semplice che chiama la logica che vive nel file _src/lib.rs_. Utilizzando quella struttura, i test di integrazione _possono_ testare il crate libreria con `use` per rendere disponibile la funzionalità importante. Se la funzionalità importante funziona, la piccola quantità di codice nel file _src/main.rs_ funzionerà altrettanto bene, e quella piccola quantità di codice non ha bisogno di essere testata.

## Riepilogo {#summary}

Le funzionalità di testing di Rust forniscono un modo per specificare come il codice dovrebbe funzionare per garantire che continui a funzionare come ti aspetti, anche mentre apporti modifiche. Gli unit test esercitano diverse parti di una libreria separatamente e possono testare dettagli di implementazione privati. I test di integrazione verificano che molte parti della libreria funzionino insieme correttamente, e usano l'API pubblica della libreria per testare il codice nello stesso modo in cui lo userebbe il codice esterno. Anche se il sistema di tipi di Rust e le regole di ownership aiutano a prevenire alcuni tipi di bug, i test sono ancora importanti per ridurre i bug logici relativi a come ci si aspetta che il tuo codice si comporti.

Combiniamo le conoscenze che hai appreso in questo capitolo e nei capitoli precedenti per lavorare su un progetto!

{{#quiz ../quizzes/ch11-03-test-organization.toml}}

[paths]: ch07-03-paths-for-referring-to-an-item-in-the-module-tree.html
[separating-modules-into-files]: ch07-05-separating-modules-into-different-files.html
[alt-paths]: ch07-05-separating-modules-into-different-files.html#alternate-file-paths
