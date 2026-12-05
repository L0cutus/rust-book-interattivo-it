## Come scrivere test {#how-to-write-tests}

I _test_ sono funzioni Rust che verificano che il codice non di test funzioni nel modo previsto. I corpi delle funzioni di test in genere eseguono queste tre azioni:

- Configurano i dati o lo stato necessari.
- Eseguono il codice che si desidera testare.
- Affermano che i risultati siano quelli attesi.

Diamo un’occhiata alle funzionalità che Rust fornisce specificamente per scrivere test che eseguono queste azioni, tra cui l’attributo `test`, alcune macro e l’attributo `should_panic`.

<!-- Old headings. Do not remove or links may break. -->

<a id="the-anatomy-of-a-test-function"></a>

### Struttura delle funzioni di test {#structuring-test-functions}

Nella sua forma più semplice, un test in Rust è una funzione annotata con l’attributo `test`. Gli attributi sono metadati su parti di codice Rust; un esempio è l’attributo `derive` che abbiamo usato con gli struct nel Capitolo 5. Per trasformare una funzione in una funzione di test, aggiungi `#[test]` sulla riga prima di `fn`. Quando esegui i tuoi test con il comando `cargo test`, Rust compila un binario di esecuzione dei test che esegue le funzioni annotate e riporta se ogni funzione di test passa o fallisce.

Ogni volta che creiamo un nuovo progetto di libreria con Cargo, viene generato automaticamente per noi un modulo di test contenente una funzione di test. Questo modulo ti fornisce un modello per scrivere i tuoi test, così non devi cercare ogni volta la struttura e la sintassi esatte quando inizi un nuovo progetto. Puoi aggiungere tutte le funzioni di test aggiuntive e tutti i moduli di test che desideri!

Esploreremo alcuni aspetti del funzionamento dei test sperimentando il test modello prima di testare effettivamente qualsiasi codice. Poi, scriveremo alcuni test reali che chiamano codice che abbiamo scritto e affermano che il suo comportamento è corretto.

Creiamo un nuovo progetto di libreria chiamato `adder` che sommarà due numeri:

```console
$ cargo new adder --lib
     Created library `adder` project
$ cd adder
```

Il contenuto del file _src/lib.rs_ nella tua libreria `adder` dovrebbe essere simile alla Lista 11-1.

<Listing number="11-1" file-name="src/lib.rs" caption="Il codice generato automaticamente da `cargo new`">

<!-- manual-regeneration
cd listings/ch11-writing-automated-tests
rm -rf listing-11-01
cargo new listing-11-01 --lib --name adder
cd listing-11-01
echo "$ cargo test" > output.txt
RUSTFLAGS="-A unused_variables -A dead_code" RUST_TEST_THREADS=1 cargo test >> output.txt 2>&1
git diff output.txt # commit any relevant changes; discard irrelevant ones
cd ../../..
-->

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-01/src/lib.rs}}
```

</Listing>

Il file inizia con una funzione di esempio `add` così da avere qualcosa da testare.

Per ora, concentriamoci esclusivamente sulla funzione `it_works`. Nota l’annotazione `#[test]`: questo attributo indica che questa è una funzione di test, quindi l’esecutore dei test sa di trattare questa funzione come un test. Potremmo anche avere funzioni non di test nel modulo `tests` per aiutare a configurare scenari comuni o eseguire operazioni comuni, quindi dobbiamo sempre indicare quali funzioni sono test.

Il corpo della funzione di esempio usa la macro `assert_eq!` per affermare che `result`, che contiene il risultato della chiamata a `add` con 2 e 2, è uguale a 4. Questa affermazione serve come esempio del formato per un test tipico. Eseguiamolo per vedere che questo test passa.

Il comando `cargo test` esegue tutti i test nel nostro progetto, come mostrato nella Lista 11-2.

<Listing number="11-2" caption="L’output dell’esecuzione del test generato automaticamente">

```console
{{#include ../listings/ch11-writing-automated-tests/listing-11-01/output.txt}}
```

</Listing>

Cargo ha compilato ed eseguito il test. Vediamo la riga `running 1 test`. La riga successiva mostra il nome della funzione di test generata, chiamata `tests::it_works`, e che il risultato dell’esecuzione di quel test è `ok`. Il riepilogo complessivo `test result: ok.` significa che tutti i test sono passati, e la parte che recita `1 passed; 0 failed` totalizza il numero di test che sono passati o falliti.

È possibile marcare un test come ignorato in modo che non venga eseguito in una particolare istanza; tratteremo questo argomento nella sezione [“Ignorare i test a meno che non siano specificamente richiesti”][ignoring]<!-- ignore --> più avanti in questo capitolo. Poiché non l’abbiamo fatto qui, il riepilogo mostra `0 ignored`. Possiamo anche passare un argomento al comando `cargo test` per eseguire solo i test il cui nome corrisponde a una stringa; questo è chiamato _filtraggio_, e lo tratteremo nella sezione [“Eseguire un sottoinsieme di test per nome”][subset]<!-- ignore -->. Qui, non abbiamo filtrato i test in esecuzione, quindi la fine del riepilogo mostra `0 filtered out`.

La statistica `0 measured` è per i test di benchmark che misurano le prestazioni. I test di benchmark sono, al momento della stesura di questo testo, disponibili solo in Rust nightly. Vedi [la documentazione sui test di benchmark][bench] per saperne di più.

La parte successiva dell’output del test che inizia con `Doc-tests adder` riguarda i risultati di eventuali test della documentazione. Non abbiamo ancora test della documentazione, ma Rust può compilare qualsiasi esempio di codice che appare nella nostra documentazione API. Questa funzionalità aiuta a mantenere sincronizzati la tua documentazione e il tuo codice! Discuteremo come scrivere test della documentazione nella sezione [“Commenti della documentazione come test”][doc-comments]<!-- ignore --> del Capitolo 14. Per ora, ignoreremo l’output di `Doc-tests`.

Iniziamo a personalizzare il test secondo le nostre esigenze. Per prima cosa, cambia il nome della funzione `it_works` in un nome diverso, come `exploration`, così:

<span class="filename">Filename: src/lib.rs</span>

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-01-changing-test-name/src/lib.rs}}
```

Poi, esegui di nuovo `cargo test`. L’output ora mostra `exploration` invece di `it_works`:

```console
{{#include ../listings/ch11-writing-automated-tests/no-listing-01-changing-test-name/output.txt}}
```

Ora aggiungeremo un altro test, ma questa volta creeremo un test che fallisce! I test falliscono quando qualcosa nella funzione di test va in panic. Ogni test viene eseguito in un nuovo thread, e quando il thread principale vede che un thread di test è morto, il test viene marcato come fallito. Nel Capitolo 9, abbiamo parlato di come il modo più semplice per andare in panic sia chiamare la macro `panic!`. Inserisci il nuovo test come una funzione chiamata `another`, così il tuo file _src/lib.rs_ sarà simile alla Lista 11-3.

<Listing number="11-3" file-name="src/lib.rs" caption="Aggiunta di un secondo test che fallirà perché chiamiamo la macro `panic!`">

```rust,panics,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-03/src/lib.rs}}
```

</Listing>

Esegui di nuovo i test usando `cargo test`. L’output dovrebbe essere simile alla Lista 11-4, che mostra che il nostro test `exploration` è passato e `another` è fallito.

<Listing number="11-4" caption="Risultati dei test quando un test passa e un test fallisce">

```console
{{#include ../listings/ch11-writing-automated-tests/listing-11-03/output.txt}}
```

</Listing>

<!-- manual-regeneration
rg panicked listings/ch11-writing-automated-tests/listing-11-03/output.txt
check the line number of the panic matches the line number in the following paragraph
 -->

Invece di `ok`, la riga `test tests::another` mostra `FAILED`. Due nuove sezioni appaiono tra i risultati individuali e il riepilogo: la prima mostra il motivo dettagliato per ogni fallimento del test. In questo caso, otteniamo i dettagli che `tests::another` è fallito perché è andato in panic con il messaggio `Make this test fail` alla riga 17 nel file _src/lib.rs_. La sezione successiva elenca solo i nomi di tutti i test falliti, il che è utile quando ci sono molti test e molti output dettagliati di test falliti. Possiamo usare il nome di un test fallito per eseguire solo quel test per debuggarlo più facilmente; parleremo più avanti dei modi per eseguire i test nella sezione [“Controllare come vengono eseguiti i test”][controlling-how-tests-are-run]<!-- ignore -->.

La riga di riepilogo viene visualata alla fine: nel complesso, il nostro risultato del test è `FAILED`. Abbiamo avuto un test passato e un test fallito.

Ora che hai visto come appaiono i risultati dei test in diversi scenari, diamo un’occhiata ad alcune macro diverse da `panic!` che sono utili nei test.

<!-- Old headings. Do not remove or links may break. -->

<a id="checking-results-with-the-assert-macro"></a>

### Verificare i risultati con `assert!` {#checking-results-with-assert}

La macro `assert!`, fornita dalla libreria standard, è utile quando vuoi assicurarti che una certa condizione in un test valuti a `true`. Passiamo alla macro `assert!` un argomento che valuta a un Booleano. Se il valore è `true`, non succede nulla e il test passa. Se il valore è `false`, la macro `assert!` chiama `panic!` per causare il fallimento del test. Usare la macro `assert!` ci aiuta a verificare che il nostro codice funzioni nel modo in cui intendiamo.

Nel Capitolo 5, Lista 5-15, abbiamo usato uno struct `Rectangle` e un metodo `can_hold`, che sono ripetuti qui nella Lista 11-5. Mettiamo questo codice nel file _src/lib.rs_, poi scriviamo alcuni test per esso usando la macro `assert!`.

<Listing number="11-5" file-name="src/lib.rs" caption="Lo struct `Rectangle` e il suo metodo `can_hold` dal Capitolo 5">

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-05/src/lib.rs}}
```

</Listing>

Il metodo `can_hold` restituisce un Booleano, il che significa che è un caso d’uso perfetto per la macro `assert!`. Nella Lista 11-6, scriviamo un test che esercita il metodo `can_hold` creando un’istanza di `Rectangle` che ha una larghezza di 8 e un’altezza di 7 e affermando che può contenere un’altra istanza di `Rectangle` che ha una larghezza di 5 e un’altezza di 1.

<Listing number="11-6" file-name="src/lib.rs" caption="Un test per `can_hold` che verifica se un rettangolo più grande può effettivamente contenere un rettangolo più piccolo">

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-06/src/lib.rs:here}}
```

</Listing>

Nota la riga `use super::*;` all’interno del modulo `tests`. Il modulo `tests` è un modulo regolare che segue le usuali regole di visibilità che abbiamo trattato nel Capitolo 7 nella sezione [“Percorsi per riferirsi a un elemento nell’albero dei moduli”][paths-for-referring-to-an-item-in-the-module-tree]<!-- ignore -->. Poiché il modulo `tests` è un modulo interno, dobbiamo portare il codice sotto test nel modulo esterno nell’ambito (scope) del modulo interno. Usiamo un glob qui, quindi tutto ciò che definiamo nel modulo esterno è disponibile per questo modulo `tests`.

Abbiamo chiamato il nostro test `larger_can_hold_smaller`, e abbiamo creato le due istanze di `Rectangle` di cui abbiamo bisogno. Poi, abbiamo chiamato la macro `assert!` e le abbiamo passato il risultato della chiamata a `larger.can_hold(&smaller)`. Questa espressione dovrebbe restituire `true`, quindi il nostro test dovrebbe passare. Vediamo!

```console
{{#include ../listings/ch11-writing-automated-tests/listing-11-06/output.txt}}
```

Passa! Aggiungiamo un altro test, questa volta affermando che un rettangolo più piccolo non può contenere un rettangolo più grande:

<span class="filename">Filename: src/lib.rs</span>

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-02-adding-another-rectangle-test/src/lib.rs:here}}
```

Poiché il risultato corretto della funzione `can_hold` in questo caso è `false`, dobbiamo negare quel risultato prima di passarlo alla macro `assert!`. Di conseguenza, il nostro test passerà se `can_hold` restituisce `false`:

```console
{{#include ../listings/ch11-writing-automated-tests/no-listing-02-adding-another-rectangle-test/output.txt}}
```

Due test che passano! Ora vediamo cosa succede ai nostri risultati dei test quando introduciamo un bug nel nostro codice. Cambieremo l’implementazione del metodo `can_hold` sostituendo il segno di maggiore (`>`) con un segno di minore (`<`) quando confronta le larghezze:

```rust,not_desired_behavior,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-03-introducing-a-bug/src/lib.rs:here}}
```

Eseguire i test ora produce il seguente output:

```console
{{#include ../listings/ch11-writing-automated-tests/no-listing-03-introducing-a-bug/output.txt}}
```

I nostri test hanno individuato il bug! Poiché `larger.width` è `8` e `smaller.width` è `5`, il confronto delle larghezze in `can_hold` ora restituisce `false`: 8 non è minore di 5.

<!-- Old headings. Do not remove or links may break. -->

<a id="testing-equality-with-the-assert_eq-and-assert_ne-macros"></a>

### Testare l’uguaglianza con `assert_eq!` e `assert_ne!` {#testing-equality-with-assert_eq-and-assert_ne}

Un modo comune per verificare la funzionalità è testare l’uguaglianza tra il risultato del codice sotto test e il valore che ti aspetti che il codice restituisca. Potresti farlo usando la macro `assert!` e passandole un’espressione che usa l’operatore `==`. Tuttavia, questo è un test così comune che la libreria standard fornisce una coppia di macro—`assert_eq!` e `assert_ne!`—per eseguire questo test in modo più conveniente. Queste macro confrontano due argomenti per uguaglianza o disuguaglianza, rispettivamente. Stamperanno anche i due valori se l’affermazione fallisce, il che rende più facile vedere _perché_ il test è fallito; al contrario, la macro `assert!` indica solo che ha ottenuto un valore `false` per l’espressione `==`, senza stampare i valori che hanno portato al valore `false`.

Nella Lista 11-7, scriviamo una funzione chiamata `add_two` che aggiunge `2` al suo parametro, e poi testiamo questa funzione usando la macro `assert_eq!`.

<Listing number="11-7" file-name="src/lib.rs" caption="Testare la funzione `add_two` usando la macro `assert_eq!`">

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-07/src/lib.rs}}
```

</Listing>

Verifichiamo che passi!

```console
{{#include ../listings/ch11-writing-automated-tests/listing-11-07/output.txt}}
```

Creiamo una variabile chiamata `result` che contiene il risultato della chiamata a `add_two(2)`. Poi, passiamo `result` e `4` come argomenti alla macro `assert_eq!`. La riga di output per questo test è `test tests::it_adds_two ... ok`, e il testo `ok` indica che il nostro test è passato!

Introduciamo un bug nel nostro codice per vedere come appare `assert_eq!` quando fallisce. Cambia l’implementazione della funzione `add_two` per aggiungere invece `3`:

```rust,not_desired_behavior,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-04-bug-in-add-two/src/lib.rs:here}}
```

Esegui di nuovo i test:

```console
{{#include ../listings/ch11-writing-automated-tests/no-listing-04-bug-in-add-two/output.txt}}
```

Il nostro test ha individuato il bug! Il test `tests::it_adds_two` è fallito, e il messaggio ci dice che l’affermazione fallita era `left == right` e quali sono i valori di `left` e `right`. Questo messaggio ci aiuta a iniziare il debug: l’argomento `left`, dove avevamo il risultato della chiamata a `add_two(2)`, era `5`, ma l’argomento `right` era `4`. Puoi immaginare che questo sarebbe particolarmente utile quando abbiamo molti test in corso.

Nota che in alcuni linguaggi e framework di test, i parametri per le funzioni di affermazione di uguaglianza sono chiamati `expected` e `actual`, e l’ordine in cui specifichiamo gli argomenti conta. Tuttavia, in Rust, sono chiamati `left` e `right`, e l’ordine in cui specifichiamo il valore che ci aspettiamo e il valore che il codice produce non conta. Potremmo scrivere l’affermazione in questo test come `assert_eq!(4, result)`, il che risulterebbe nello stesso messaggio di fallimento che mostra `` assertion `left == right` failed ``.

La macro `assert_ne!` passerà se i due valori che le diamo non sono uguali e fallirà se sono uguali. Questa macro è più utile nei casi in cui non siamo sicuri di quale sarà un valore, ma sappiamo cosa il valore _non_ dovrebbe essere. Ad esempio, se stiamo testando una funzione che è garantita per cambiare il suo input in qualche modo, ma il modo in cui l’input viene cambiato dipende dal giorno della settimana in cui eseguiamo i nostri test, la cosa migliore da affermare potrebbe essere che l’output della funzione non è uguale all’input.

Sotto la superficie, le macro `assert_eq!` e `assert_ne!` usano gli operatori `==` e `!=`, rispettivamente. Quando le affermazioni falliscono, queste macro stampano i loro argomenti usando la formattazione debug, il che significa che i valori confrontati devono implementare i trait `PartialEq` e `Debug`. Tutti i tipi primitivi e la maggior parte dei tipi della libreria standard implementano questi trait. Per gli struct e gli enum che definisci tu stesso, dovrai implementare `PartialEq` per affermare l’uguaglianza di quei tipi. Dovrai anche implementare `Debug` per stampare i valori quando l’affermazione fallisce. Poiché entrambi i trait sono derivabili, come menzionato nella Lista 5-12 nel Capitolo 5, questo è di solito semplice come aggiungere l’annotazione `#[derive(PartialEq, Debug)]` alla definizione del tuo struct o enum. Vedi l’Appendice C, [“Trait derivabili”][derivable-traits]<!-- ignore --> per maggiori dettagli su questi e altri trait derivabili.

### Aggiungere messaggi di fallimento personalizzati {#adding-custom-failure-messages}

Puoi anche aggiungere un messaggio personalizzato da stampare con il messaggio di fallimento come argomenti opzionali alle macro `assert!`, `assert_eq!` e `assert_ne!`. Qualsiasi argomento specificato dopo gli argomenti obbligatori viene passato alla macro `format!` (discusso in [“Concatenare con `+` o `format!`”][concatenating]<!-- ignore --> nel Capitolo 8), quindi puoi passare una stringa di formato che contiene segnaposto `{}` e valori da inserire in quei segnaposto. I messaggi personalizzati sono utili per documentare cosa significa un’affermazione; quando un test fallisce, avrai un’idea migliore di quale sia il problema con il codice.

Ad esempio, supponiamo che abbiamo una funzione che saluta le persone per nome e vogliamo testare che il nome che passiamo alla funzione appaia nell’output:

<span class="filename">Filename: src/lib.rs</span>
```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-05-greeter/src/lib.rs}}
```

I requisiti per questo programma non sono ancora stati concordati, e siamo abbastanza sicuri che il testo `Hello` all’inizio del saluto cambierà. Abbiamo deciso che non vogliamo dover aggiornare il test quando i requisiti cambiano, quindi invece di controllare l’uguaglianza esatta con il valore restituito dalla funzione `greeting`, affermeremo semplicemente che l’output contiene il testo del parametro di input.

Ora introduciamo un bug in questo codice cambiando `greeting` per escludere `name` per vedere come appare il fallimento del test predefinito:

```rust,not_desired_behavior,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-06-greeter-with-bug/src/lib.rs:here}}
```

Eseguire questo test produce il seguente output:

```console
{{#include ../listings/ch11-writing-automated-tests/no-listing-06-greeter-with-bug/output.txt}}
```

Questo risultato indica solo che l’affermazione è fallita e su quale riga si trova l’affermazione. Un messaggio di fallimento più utile stamperebbe il valore dalla funzione `greeting`. Aggiungiamo un messaggio di fallimento personalizzato composto da una stringa di formato con un segnaposto riempito con il valore effettivo che abbiamo ottenuto dalla funzione `greeting`:

```rust,ignore
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-07-custom-failure-message/src/lib.rs:here}}
```

Ora quando eseguiamo il test, otterremo un messaggio di errore più informativo:

```console
{{#include ../listings/ch11-writing-automated-tests/no-listing-07-custom-failure-message/output.txt}}
```

Possiamo vedere il valore che abbiamo effettivamente ottenuto nell’output del test, il che ci aiuterebbe a debuggare cosa è successo invece di cosa ci aspettavamo che succedesse.

### Verificare i panic con `should_panic` {#checking-for-panics-with-should_panic}

Oltre a verificare i valori restituiti, è importante verificare che il nostro codice gestisca le condizioni di errore come ci aspettiamo. Ad esempio, considera il tipo `Guess` che abbiamo creato nel Capitolo 9, Lista 9-13. Altro codice che usa `Guess` dipende dalla garanzia che le istanze di `Guess` conterranno solo valori tra 1 e 100. Possiamo scrivere un test che assicuri che tentare di creare un’istanza di `Guess` con un valore fuori da quell’intervallo vada in panic.

Facciamo questo aggiungendo l’attributo `should_panic` alla nostra funzione di test. Il test passa se il codice all’interno della funzione va in panic; il test fallisce se il codice all’interno della funzione non va in panic.

La Lista 11-8 mostra un test che verifica che le condizioni di errore di `Guess::new` accadano quando ci aspettiamo che accada.

<Listing number="11-8" file-name="src/lib.rs" caption="Testare che una condizione causerà un `panic!`">

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-08/src/lib.rs}}
```

</Listing>

Mettiamo l’attributo `#[should_panic]` dopo l’attributo `#[test]` e prima della funzione di test a cui si applica. Vediamo il risultato quando questo test passa:

```console
{{#include ../listings/ch11-writing-automated-tests/listing-11-08/output.txt}}
```

Sembra buono! Ora introduciamo un bug nel nostro codice rimuovendo la condizione che la funzione `new` vada in panic se il valore è maggiore di 100:

```rust,not_desired_behavior,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-08-guess-with-bug/src/lib.rs:here}}
```

Quando eseguiamo il test nella Lista 11-8, fallirà:

```console
{{#include ../listings/ch11-writing-automated-tests/no-listing-08-guess-with-bug/output.txt}}
```

Non otteniamo un messaggio molto utile in questo caso, ma quando guardiamo la funzione di test, vediamo che è annotata con `#[should_panic]`. Il fallimento che abbiamo ottenuto significa che il codice nella funzione di test non ha causato un panic.

I test che usano `should_panic` possono essere imprecisi. Un test `should_panic` passerebbe anche se il test va in panic per una ragione diversa da quella che ci aspettavamo. Per rendere i test `should_panic` più precisi, possiamo aggiungere un parametro opzionale `expected` all’attributo `should_panic`. L’ambiente di test assicurerà che il messaggio di fallimento contenga il testo fornito. Ad esempio, considera il codice modificato per `Guess` nella Lista 11-9 dove la funzione `new` va in panic con messaggi diversi a seconda che il valore sia troppo piccolo o troppo grande.

<Listing number="11-9" file-name="src/lib.rs" caption="Testare per un `panic!` con un messaggio di panic contenente una sottostringa specificata">

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/listing-11-09/src/lib.rs:here}}
```

</Listing>

Questo test passerà perché il valore che mettiamo nel parametro `expected` dell’attributo `should_panic` è una sottostringa del messaggio con cui la funzione `Guess::new` va in panic. Avremmo potuto specificare l’intero messaggio di panic che ci aspettiamo, che in questo caso sarebbe `Guess value must be less than or equal to 100, got 200`. Cosa scegli di specificare dipende da quanto del messaggio di panic è unico o dinamico e da quanto vuoi che il tuo test sia preciso. In questo caso, una sottostringa del messaggio di panic è sufficiente per assicurare che il codice nella funzione di test esegua il caso `else if value > 100`.

Per vedere cosa succede quando un test `should_panic` con un messaggio `expected` fallisce, introduciamo di nuovo un bug nel nostro codice scambiando i corpi dei blocchi `if value < 1` e `else if value > 100`:

```rust,ignore,not_desired_behavior
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-09-guess-with-panic-msg-bug/src/lib.rs:here}}
```

Questa volta quando eseguiamo il test `should_panic`, fallirà:

```console
{{#include ../listings/ch11-writing-automated-tests/no-listing-09-guess-with-panic-msg-bug/output.txt}}
```

Il messaggio di fallimento indica che questo test ha effettivamente fatto panic come ci aspettavamo, ma il messaggio di panic non includeva la stringa attesa `less than or equal to 100`. Il messaggio di panic che abbiamo ottenuto in questo caso era `Guess value must be greater than or equal to 1, got 200`. Ora possiamo iniziare a capire dove è il nostro bug!

### Usare `Result<T, E>` nei test {#using-resultt-e-in-tests}

Tutti i nostri test finora vanno in panic quando falliscono. Possiamo anche scrivere test che usano `Result<T, E>`! Ecco il test dalla Lista 11-1, riscritto per usare `Result<T,
E>` e restituire un `Err` invece di andare in panic:

```rust,noplayground
{{#rustdoc_include ../listings/ch11-writing-automated-tests/no-listing-10-result-in-tests/src/lib.rs:here}}
```

La funzione `it_works` ora ha il tipo di ritorno `Result<(), String>`. Nel corpo della funzione, invece di chiamare la macro `assert_eq!`, restituiamo `Ok(())` quando il test passa e un `Err` con una `String` all’interno quando il test fallisce.

Scrivere test in modo che restituiscano un `Result<T, E>` ti permette di usare l’operatore punto interrogativo nel corpo dei test, il che può essere un modo conveniente per scrivere test che dovrebbero fallire se qualsiasi operazione al loro interno restituisce una variante `Err`.

Non puoi usare l’annotazione `#[should_panic]` sui test che usano `Result<T,
E>`. Per affermare che un’operazione restituisce una variante `Err`, _non_ usare l’operatore punto interrogativo sul valore `Result<T, E>`. Invece, usa `assert!(value.is_err())`.

Ora che conosci diversi modi per scrivere test, diamo un’occhiata a cosa succede quando eseguiamo i nostri test ed esploriamo le diverse opzioni che possiamo usare con `cargo test`.

{{#quiz ../quizzes/ch11-01-writing-tests.toml}}

[concatenating]: ch08-02-strings.html#concatenating-with--or-format
[bench]: https://doc.rust-lang.org/unstable-book/library-features/test.html
[ignoring]: ch11-02-running-tests.html#ignoring-tests-unless-specifically-requested
[subset]: ch11-02-running-tests.html#running-a-subset-of-tests-by-name
[controlling-how-tests-are-run]: ch11-02-running-tests.html#controlling-how-tests-are-run
[derivable-traits]: appendix-03-derivable-traits.html
[doc-comments]: ch14-02-publishing-to-crates-io.html#documentation-comments-as-tests
[paths-for-referring-to-an-item-in-the-module-tree]: ch07-03-paths-for-referring-to-an-item-in-the-module-tree.html
