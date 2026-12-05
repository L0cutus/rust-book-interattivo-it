## Errori recuperabili con `Result` {#recoverable-errors-with-result}

La maggior parte degli errori non è abbastanza grave da richiedere l'arresto completo del programma. A volte, quando una funzione fallisce, lo fa per un motivo che puoi facilmente interpretare e gestire. Ad esempio, se provi ad aprire un file e l'operazione fallisce perché il file non esiste, potresti voler creare il file invece di terminare il processo.

Ricorda da ["Gestire i potenziali fallimenti con `Result`"][handle_failure]<!--
ignore --> nel Capitolo 2 che l'enum `Result` è definito come avente due
varianti, `Ok` ed `Err`, come segue:

```rust
enum Result<T, E> {
    Ok(T),
    Err(E),
}
```

`T` ed `E` sono parametri di tipo generici: tratteremo i generici in modo più
dettagliato nel Capitolo 10. Ciò che devi sapere adesso è che `T` rappresenta
il tipo del valore che verrà restituito in caso di successo all'interno della
variante `Ok`, e `E` rappresenta il tipo dell'errore che verrà restituito in
caso di fallimento all'interno della variante `Err`. Poiché `Result` ha questi
parametri di tipo generici, possiamo usare il tipo `Result` e le funzioni
definite su di esso in molte situazioni diverse in cui il valore di successo e
il valore di errore che vogliamo restituire possono differire.

Chiamiamo una funzione che restituisce un valore `Result` perché la funzione
potrebbe fallire. Nella Lista 9-3, proviamo ad aprire un file.

<Listing number="9-3" file-name="src/main.rs" caption="Aprire un file">

```rust
{{#rustdoc_include ../listings/ch09-error-handling/listing-09-03/src/main.rs}}
```

</Listing>

Il tipo di ritorno di `File::open` è un `Result<T, E>`. Il parametro generico `T`
è stato riempito dall'implementazione di `File::open` con il tipo del valore di
successo, `std::fs::File`, che è un handle di file. Il tipo di `E` usato nel
valore di errore è `std::io::Error`. Questo tipo di ritorno significa che la
chiamata a `File::open` potrebbe avere successo e restituire un handle di file
da cui possiamo leggere o su cui possiamo scrivere. La chiamata alla funzione
potrebbe anche fallire: ad esempio, il file potrebbe non esistere, oppure
potremmo non avere il permesso di accedere al file. La funzione `File::open`
deve avere un modo per dirci se ha avuto successo o è fallita e allo stesso
tempo fornirci o l'handle del file o le informazioni sull'errore. Queste
informazioni sono esattamente ciò che l'enum `Result` trasmette.

Nel caso in cui `File::open` abbia successo, il valore nella variabile
`greeting_file_result` sarà un'istanza di `Ok` che contiene un handle di file.
Nel caso in cui fallisca, il valore in `greeting_file_result` sarà un'istanza
di `Err` che contiene più informazioni sul tipo di errore che si è verificato.

Dobbiamo aggiungere codice alla Lista 9-3 per intraprendere azioni diverse a
seconda del valore restituito da `File::open`. La Lista 9-4 mostra un modo per
gestire il `Result` usando uno strumento di base, l'espressione `match` che
abbiamo discusso nel Capitolo 6.

<Listing number="9-4" file-name="src/main.rs" caption="Usare un'espressione `match` per gestire le varianti `Result` che potrebbero essere restituite">

```rust,should_panic
{{#rustdoc_include ../listings/ch09-error-handling/listing-09-04/src/main.rs}}
```

</Listing>

Nota che, come per l'enum `Option`, l'enum `Result` e le sue varianti sono
stati portati nell'ambito (scope) dal prelude, quindi non abbiamo bisogno di
specificare `Result::` prima delle varianti `Ok` ed `Err` nei rami del `match`.

Quando il risultato è `Ok`, questo codice restituirà il valore interno `file`
dalla variante `Ok`, e poi assegneremo quel valore di handle di file alla
variabile `greeting_file`. Dopo il `match`, possiamo usare l'handle del file
per la lettura o la scrittura.

L'altro ramo del `match` gestisce il caso in cui otteniamo un valore `Err` da
`File::open`. In questo esempio, abbiamo scelto di chiamare la macro `panic!`.
Se non c'è un file chiamato _hello.txt_ nella nostra directory corrente ed
eseguiamo questo codice, vedremo il seguente output dalla macro `panic!`:

```console
{{#include ../listings/ch09-error-handling/listing-09-04/output.txt}}
```

Come al solito, questo output ci dice esattamente cosa è andato storto.

### Corrispondere a Errori Diversi {#matching-on-different-errors}

Il codice nella Lista 9-4 eseguirà `panic!` indipendentemente dal motivo per cui
`File::open` è fallito. Tuttavia, vogliamo intraprendere azioni diverse per
motivi di fallimento diversi. Se `File::open` è fallito perché il file non
esiste, vogliamo creare il file e restituire l'handle al nuovo file. Se
`File::open` è fallito per qualsiasi altro motivo—ad esempio, perché non
avevamo il permesso di aprire il file—vogliamo comunque che il codice esegua
`panic!` nello stesso modo in cui ha fatto nella Lista 9-4. Per questo,
aggiungiamo un'espressione `match` interna, mostrata nella Lista 9-5.

<Listing number="9-5" file-name="src/main.rs" caption="Gestire diversi tipi di errori in modi diversi">

<!-- ignore this test because otherwise it creates hello.txt which causes other
tests to fail lol -->

```rust,ignore
{{#rustdoc_include ../listings/ch09-error-handling/listing-09-05/src/main.rs}}
```

</Listing>

Il tipo del valore che `File::open` restituisce all'interno della variante `Err`
è `io::Error`, che è una struct fornita dalla libreria standard. Questa struct
ha un metodo, `kind`, che possiamo chiamare per ottenere un valore
`io::ErrorKind`. L'enum `io::ErrorKind` è fornito dalla libreria standard e ha
varianti che rappresentano i diversi tipi di errori che potrebbero risultare da
un'operazione `io`. La variante che vogliamo usare è `ErrorKind::NotFound`, che
indica che il file che stiamo cercando di aprire non esiste ancora. Quindi,
facciamo il match su `greeting_file_result`, ma abbiamo anche un match interno
su `error.kind()`.

La condizione che vogliamo verificare nel match interno è se il valore restituito
da `error.kind()` è la variante `NotFound` dell'enum `ErrorKind`. Se lo è,
proviamo a creare il file con `File::create`. Tuttavia, poiché anche
`File::create` potrebbe fallire, abbiamo bisogno di un secondo ramo
nell'espressione `match` interna. Quando il file non può essere creato, viene
stampato un messaggio di errore diverso. Il secondo ramo del `match` esterno
rimane lo stesso, quindi il programma va in panic su qualsiasi errore diverso
dall'errore di file mancante.

> #### Alternative all'uso di `match` con `Result<T, E>` {#alternatives-to-using-match-with-resultt-e}
>
> È un sacco di `match`! L'espressione `match` è molto utile ma è anche molto
> primitiva. Nel Capitolo 13, imparerai a conoscere le closure, che vengono
> usate con molti dei metodi definiti su `Result<T, E>`. Questi metodi possono
> essere più concisi dell'uso di `match` quando si gestiscono valori
> `Result<T, E>` nel tuo codice.
>
> Ad esempio, ecco un altro modo per scrivere la stessa logica mostrata nella
> Lista 9-5, questa volta usando le closure e il metodo `unwrap_or_else`:
>
> <!-- CAN'T EXTRACT SEE https://github.com/rust-lang/mdBook/issues/1127 -->
>
> ```rust,ignore
> use std::fs::File;
> use std::io::ErrorKind;
>
> fn main() {
>     let greeting_file = File::open("hello.txt").unwrap_or_else(|error| {
>         if error.kind() == ErrorKind::NotFound {
>             File::create("hello.txt").unwrap_or_else(|error| {
>                 panic!("Problem creating the file: {error:?}");
>             })
>         } else {
>             panic!("Problem opening the file: {error:?}");
>         }
>     });
> }
> ```
>
> Sebbene questo codice abbia lo stesso comportamento della Lista 9-5, non
> contiene alcuna espressione `match` ed è più pulito da leggere. Torna a questo
> esempio dopo aver letto il Capitolo 13 e cerca il metodo `unwrap_or_else`
> nella documentazione della libreria standard. Molti altri di questi metodi
> possono ripulire enormi espressioni `match` nidificate quando hai a che fare
> con gli errori.

{{#quiz ../quizzes/ch09-02-recoverable-errors-sec1.toml}}

<!-- Old headings. Do not remove or links may break. -->

<a id="shortcuts-for-panic-on-error-unwrap-and-expect"></a>

#### Scorciatoie per il Panic sugli Errori {#shortcuts-for-panic-on-error}

Usare `match` funziona abbastanza bene, ma può essere un po' verboso e non
comunica sempre bene l'intento. Il tipo `Result<T, E>` ha molti metodi di
aiuto definiti su di esso per svolgere vari compiti più specifici. Il metodo
`unwrap` è un metodo di scorciatoia implementato proprio come l'espressione
`match` che abbiamo scritto nella Lista 9-4. Se il valore `Result` è la variante
`Ok`, `unwrap` restituirà il valore all'interno di `Ok`. Se il `Result` è la
variante `Err`, `unwrap` chiamerà la macro `panic!` per noi. Ecco un esempio di
`unwrap` in azione:

<Listing file-name="src/main.rs">

```rust,should_panic
{{#rustdoc_include ../listings/ch09-error-handling/no-listing-04-unwrap/src/main.rs}}
```

</Listing>

Se eseguiamo questo codice senza un file _hello.txt_, vedremo un messaggio di
errore dalla chiamata `panic!` che il metodo `unwrap` effettua:

<!-- manual-regeneration
cd listings/ch09-error-handling/no-listing-04-unwrap
cargo run
copy and paste relevant text
-->

```text
thread 'main' panicked at src/main.rs:4:49:
called `Result::unwrap()` on an `Err` value: Os { code: 2, kind: NotFound, message: "No such file or directory" }
```

Allo stesso modo, il metodo `expect` ci permette anche di scegliere il messaggio
di errore del `panic!`. Usare `expect` invece di `unwrap` e fornire buoni
messaggi di errore può trasmettere la tua intenzione e rendere più facile
rintracciare la fonte di un panic. La sintassi di `expect` è simile a questa:

<Listing file-name="src/main.rs">

```rust,should_panic
{{#rustdoc_include ../listings/ch09-error-handling/no-listing-05-expect/src/main.rs}}
```

</Listing>

Usiamo `expect` nello stesso modo in cui usiamo `unwrap`: per restituire l'handle
del file o chiamare la macro `panic!`. Il messaggio di errore usato da `expect`
nella sua chiamata a `panic!` sarà il parametro che passiamo a `expect`,
anziché il messaggio `panic!` predefinito che `unwrap` usa. Ecco come appare:

<!-- manual-regeneration
cd listings/ch09-error-handling/no-listing-05-expect
cargo run
copy and paste relevant text
-->

```text
thread 'main' panicked at src/main.rs:5:10:
hello.txt should be included in this project: Os { code: 2, kind: NotFound, message: "No such file or directory" }
```

Nel codice di qualità di produzione, la maggior parte dei Rustacean sceglie
`expect` piuttosto che `unwrap` e fornisce più contesto sul perché ci si aspetta
che l'operazione abbia sempre successo. In questo modo, se le tue assunzioni
dovessero mai rivelarsi errate, avrai più informazioni da usare nel debugging.

### Propagare gli Errori {#propagating-errors}

Quando l'implementazione di una funzione chiama qualcosa che potrebbe fallire,
invece di gestire l'errore all'interno della funzione stessa, puoi restituire
l'errore al codice chiamante in modo che possa decidere cosa fare. Questo è
noto come _propagare_ l'errore e dà più controllo al codice chiamante, dove
potrebbero esserci più informazioni o logica che dettano come l'errore dovrebbe
essere gestito rispetto a ciò che hai disponibile nel contesto del tuo codice.

Ad esempio, la Lista 9-6 mostra una funzione che legge un nome utente da un
file. Se il file non esiste o non può essere letto, questa funzione restituirà
quegli errori al codice che ha chiamato la funzione.

<Listing number="9-6" file-name="src/main.rs" caption="Una funzione che restituisce errori al codice chiamante usando `match`">

<!-- Deliberately not using rustdoc_include here; the `main` function in the
file panics. We do want to include it for reader experimentation purposes, but
don't want to include it for rustdoc testing purposes. -->

```rust
{{#include ../listings/ch09-error-handling/listing-09-06/src/main.rs:here}}
```

</Listing>

Questa funzione può essere scritta in un modo molto più breve, ma inizieremo
facendo molto manualmente per esplorare la gestione degli errori; alla fine,
mostreremo il modo più breve. Diamo prima un'occhiata al tipo di ritorno della
funzione: `Result<String, io::Error>`. Questo significa che la funzione sta
restituendo un valore di tipo `Result<T, E>`, dove il parametro generico `T` è
stato riempito con il tipo concreto `String` e il tipo generico `E` è stato
riempito con il tipo concreto `io::Error`.

Se questa funzione ha successo senza problemi, il codice che chiama questa
funzione riceverà un valore `Ok` che contiene una `String`—lo `username` che
questa funzione ha letto dal file. Se questa funzione incontra problemi, il
codice chiamante riceverà un valore `Err` che contiene un'istanza di
`io::Error` che contiene più informazioni su quali erano i problemi. Abbiamo
scelto `io::Error` come tipo di ritorno di questa funzione perché è il tipo del
valore di errore restituito da entrambe le operazioni che chiamiamo nel corpo di
questa funzione che potrebbero fallire: la funzione `File::open` e il metodo
`read_to_string`.

Il corpo della funzione inizia chiamando la funzione `File::open`. Poi,
gestiamo il valore `Result` con un `match` simile al `match` nella Lista 9-4.
Se `File::open` ha successo, l'handle del file nella variabile di pattern `file`
diventa il valore nella variabile mutabile `username_file` e la funzione
continua. Nel caso `Err`, invece di chiamare `panic!`, usiamo la parola chiave
`return` per uscire precocemente dalla funzione completamente e passare il
valore di errore da `File::open`, ora nella variabile di pattern `e`, al codice
chiamante come valore di errore di questa funzione.

Quindi, se abbiamo un handle di file in `username_file`, la funzione poi crea
una nuova `String` nella variabile `username` e chiama il metodo
`read_to_string` sull'handle del file in `username_file` per leggere il
contenuto del file in `username`. Il metodo `read_to_string` restituisce anche
un `Result` perché potrebbe fallire, anche se `File::open` ha avuto successo.
Quindi, abbiamo bisogno di un altro `match` per gestire quel `Result`: se
`read_to_string` ha successo, allora la nostra funzione ha avuto successo, e
restituisci lo username dal file che ora è in `username` avvolto in un `Ok`. Se
`read_to_string` fallisce, restituiamo il valore di errore nello stesso modo in
cui abbiamo restituito il valore di errore nel `match` che ha gestito il valore
di ritorno di `File::open`. Tuttavia, non abbiamo bisogno di dire esplicitamente
`return`, perché questa è l'ultima espressione nella funzione.

Il codice che chiama questo codice gestirà poi l'ottenimento di un valore `Ok`
che contiene uno username o un valore `Err` che contiene un `io::Error`. Spetta
al codice chiamante decidere cosa fare con quei valori. Se il codice chiamante
ottiene un valore `Err`, potrebbe chiamare `panic!` e far crashare il programma,
usare uno username predefinito, o cercare lo username da qualche altra parte
che non sia un file, ad esempio. Non abbiamo abbastanza informazioni su ciò che
il codice chiamante sta effettivamente cercando di fare, quindi propaghiamo
tutte le informazioni di successo o errore verso l'alto affinché vengano
gestite in modo appropriato.

Questo modello di propagazione degli errori è così comune in Rust che Rust
fornisce l'operatore punto interrogativo `?` per rendere questo più facile.

<!-- Old headings. Do not remove or links may break. -->

<a id="a-shortcut-for-propagating-errors-the--operator"></a>

#### La Scorciatoia dell'Operatore `?` {#the--operator-shortcut}

La Lista 9-7 mostra un'implementazione di `read_username_from_file` che ha la
stessa funzionalità della Lista 9-6, ma questa implementazione usa l'operatore
`?`.

<Listing number="9-7" file-name="src/main.rs" caption="Una funzione che restituisce errori al codice chiamante usando l'operatore `?`">

<!-- Deliberately not using rustdoc_include here; the `main` function in the
file panics. We do want to include it for reader experimentation purposes, but
don't want to include it for rustdoc testing purposes. -->

```rust
{{#include ../listings/ch09-error-handling/listing-09-07/src/main.rs:here}}
```

</Listing>

Il `?` posto dopo un valore `Result` è definito per funzionare quasi nello
stesso modo delle espressioni `match` che abbiamo definito per gestire i valori
`Result` nella Lista 9-6. Se il valore del `Result` è un `Ok`, il valore
all'interno dell'`Ok` verrà restituito da questa espressione, e il programma
continuerà. Se il valore è un `Err`, l'`Err` verrà restituito dall'intera
funzione come se avessimo usato la parola chiave `return` in modo che il valore
di errore venga propagato al codice chiamante.

C'è una differenza tra ciò che fa l'espressione `match` della Lista 9-6 e ciò
che fa l'operatore `?`: i valori di errore su cui viene chiamato l'operatore `?`
passano attraverso la funzione `from`, definita nel trait `From` nella libreria
standard, che viene usata per convertire valori da un tipo a un altro. Quando
l'operatore `?` chiama la funzione `from`, il tipo di errore ricevuto viene
convertito nel tipo di errore definito nel tipo di ritorno della funzione
corrente. Questo è utile quando una funzione restituisce un tipo di errore per
rappresentare tutti i modi in cui una funzione potrebbe fallire, anche se le
parti potrebbero fallire per molte ragioni diverse.

Ad esempio, potremmo cambiare la funzione `read_username_from_file` nella Lista
9-7 per restituire un tipo di errore personalizzato chiamato `OurError` che
definiamo. Se definiamo anche `impl From<io::Error> for OurError` per
costruire un'istanza di `OurError` da un `io::Error`, allora le chiamate
all'operatore `?` nel corpo di `read_username_from_file` chiameranno `from` e
convertiranno i tipi di errore senza dover aggiungere altro codice alla
funzione.

Nel contesto della Lista 9-7, il `?` alla fine della chiamata `File::open`
restituirà il valore all'interno di un `Ok` alla variabile `username_file`. Se
si verifica un errore, l'operatore `?` uscirà precocemente dall'intera funzione
e darà qualsiasi valore `Err` al codice chiamante. La stessa cosa si applica al
`?` alla fine della chiamata `read_to_string`.

L'operatore `?` elimina un sacco di boilerplate e rende l'implementazione di
questa funzione più semplice. Potremmo anche accorciare ulteriormente questo
codice concatenando le chiamate ai metodi immediatamente dopo il `?`, come
mostrato nella Lista 9-8.

<Listing number="9-8" file-name="src/main.rs" caption="Concatenare chiamate ai metodi dopo l'operatore `?`">

<!-- Deliberately not using rustdoc_include here; the `main` function in the
file panics. We do want to include it for reader experimentation purposes, but
don't want to include it for rustdoc testing purposes. -->

```rust
{{#include ../listings/ch09-error-handling/listing-09-08/src/main.rs:here}}
```

</Listing>

Abbiamo spostato la creazione della nuova `String` in `username` all'inizio della
funzione; quella parte non è cambiata. Invece di creare una variabile
`username_file`, abbiamo concatenato la chiamata a `read_to_string` direttamente
sul risultato di `File::open("hello.txt")?`. Abbiamo ancora un `?` alla fine
della chiamata `read_to_string`, e restituiamo ancora un valore `Ok` contenente
`username` quando sia `File::open` che `read_to_string` hanno successo invece di
restituire errori. La funzionalità è di nuovo la stessa della Lista 9-6 e della
Lista 9-7; questo è solo un modo diverso e più ergonomico di scriverlo.

La Lista 9-9 mostra un modo per rendere questo ancora più breve usando
`fs::read_to_string`.

<Listing number="9-9" file-name="src/main.rs" caption="Usare `fs::read_to_string` invece di aprire e poi leggere il file">

<!-- Deliberately not using rustdoc_include here; the `main` function in the
file panics. We do want to include it for reader experimentation purposes, but
don't want to include it for rustdoc testing purposes. -->

```rust
{{#include ../listings/ch09-error-handling/listing-09-09/src/main.rs:here}}
```

</Listing>

Leggere un file in una stringa è un'operazione abbastanza comune, quindi la
libreria standard fornisce la comoda funzione `fs::read_to_string` che apre il
file, crea una nuova `String`, legge il contenuto del file, mette il contenuto
in quella `String` e la restituisce. Naturalmente, usare `fs::read_to_string`
non ci dà l'opportunità di spiegare tutta la gestione degli errori, quindi
l'abbiamo fatto nel modo più lungo prima.

<!-- Old headings. Do not remove or links may break. -->

<a id="where-the--operator-can-be-used"></a>

#### Dove Usare l'Operatore `?` {#where-to-use-the--operator}

L'operatore `?` può essere usato solo in funzioni il cui tipo di ritorno è
compatibile con il valore su cui viene usato il `?`. Questo perché l'operatore
`?` è definito per eseguire un ritorno anticipato di un valore fuori dalla
funzione, nello stesso modo dell'espressione `match` che abbiamo definito nella
Lista 9-6. Nella Lista 9-6, il `match` stava usando un valore `Result`, e il
ramo di ritorno anticipato restituiva un valore `Err(e)`. Il tipo di ritorno
della funzione deve essere un `Result` in modo che sia compatibile con questo
`return`.

Nella Lista 9-10, diamo un'occhiata all'errore che otterremo se usiamo
l'operatore `?` in una funzione `main` con un tipo di ritorno che è incompatibile
con il tipo del valore su cui usiamo `?`.

<Listing number="9-10" file-name="src/main.rs" caption="Tentare di usare il `?` nella funzione `main` che restituisce `()` non compila.">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch09-error-handling/listing-09-10/src/main.rs}}
```

</Listing>

Questo codice apre un file, che potrebbe fallire. L'operatore `?` segue il valore
`Result` restituito da `File::open`, ma questa funzione `main` ha il tipo di
ritorno di `()`, non `Result`. Quando compiliamo questo codice, otteniamo il
seguente messaggio di errore:

```console
{{#include ../listings/ch09-error-handling/listing-09-10/output.txt}}
```

Questo errore sottolinea che ci è permesso usare l'operatore `?` solo in una
funzione che restituisce `Result`, `Option`, o un altro tipo che implementa
`FromResidual`.

Per correggere l'errore, hai due scelte. Una scelta è cambiare il tipo di ritorno
della tua funzione in modo che sia compatibile con il valore su cui stai usando
l'operatore `?` purché tu non abbia restrizioni che lo impediscono. L'altra
scelta è usare un `match` o uno dei metodi `Result<T, E>` per gestire il
`Result<T, E>` nel modo appropriato.

Il messaggio di errore ha anche menzionato che `?` può essere usato con valori
`Option<T>` così come con `Result`. Come per l'uso di `?` su `Result`, puoi
usare `?` su `Option` solo in una funzione che restituisce un `Option`. Il
comportamento dell'operatore `?` quando chiamato su un `Option<T>` è simile al
suo comportamento quando chiamato su un `Result<T, E>`: se il valore è `None`,
il `None` verrà restituito precocemente dalla funzione a quel punto. Se il
valore è `Some`, il valore all'interno del `Some` è il valore risultante
dell'espressione, e la funzione continua. La Lista 9-11 ha un esempio di una
funzione che trova l'ultimo carattere della prima riga nel testo dato.

<Listing number="9-11" caption="Using the `?` operator on an `Option<T>`">

```rust
{{#rustdoc_include ../listings/ch09-error-handling/listing-09-11/src/main.rs:here}}
```

</Listing>

Questa funzione restituisce `Option<char>` perché è possibile che ci sia un
carattere lì, ma è anche possibile che non ce ne sia uno. Questo codice prende
l'argomento slice di stringa `text` e chiama il metodo `lines` su di esso, che
restituisce un iteratore sulle righe nella stringa. Poiché questa funzione vuole
esaminare la prima riga, chiama `next` sull'iteratore per ottenere il primo
valore dall'iteratore. Se `text` è la stringa vuota, questa chiamata a `next`
restituirà `None`, nel qual caso usiamo `?` per fermarci e restituire `None` da
`last_char_of_first_line`. Se `text` non è la stringa vuota, `next` restituirà
un valore `Some` contenente una slice di stringa della prima riga in `text`.

Il `?` estrae la slice di stringa, e possiamo chiamare `chars` su quella slice di
stringa per ottenere un iteratore dei suoi caratteri. Siamo interessati
all'ultimo carattere in questa prima riga, quindi chiamiamo `last` per
restituire l'ultimo elemento nell'iteratore. Questo è un `Option` perché è
possibile che la prima riga sia la stringa vuota; ad esempio, se `text` inizia
con una riga vuota ma ha caratteri su altre righe, come in `"\nhi"`. Tuttavia,
se c'è un ultimo carattere sulla prima riga, verrà restituito nella variante
`Some`. L'operatore `?` nel mezzo ci dà un modo conciso per esprimere questa
logica, permettendoci di implementare la funzione in una riga. Se non potessimo
usare l'operatore `?` su `Option`, dovremmo implementare questa logica usando
più chiamate a metodi o un'espressione `match`.

Nota che puoi usare l'operatore `?` su un `Result` in una funzione che restituisce
`Result`, e puoi usare l'operatore `?` su un `Option` in una funzione che
restituisce `Option`, ma non puoi mescolarli. L'operatore `?` non convertirà
automaticamente un `Result` in un `Option` o viceversa; in quei casi, puoi usare
metodi come il metodo `ok` su `Result` o il metodo `ok_or` su `Option` per fare
la conversione esplicitamente.

Finora, tutte le funzioni `main` che abbiamo usato restituiscono `()`. La
funzione `main` è speciale perché è il punto di ingresso e di uscita di un
programma eseguibile, e ci sono restrizioni su quale può essere il suo tipo di
ritorno affinché il programma si comporti come previsto.

Fortunatamente, `main` può anche restituire un `Result<(), E>`. La Lista 9-12 ha
il codice della Lista 9-10, ma abbiamo cambiato il tipo di ritorno di `main` in
`Result<(), Box<dyn Error>>` e aggiunto un valore di ritorno `Ok(())` alla fine.
Questo codice ora compila.

<Listing number="9-12" file-name="src/main.rs" caption="Changing `main` to return `Result<(), E>` permette l'uso dell'operatore `?` su valori `Result`.">

```rust,ignore
{{#rustdoc_include ../listings/ch09-error-handling/listing-09-12/src/main.rs}}
```

</Listing>

Il tipo `Box<dyn Error>` è un trait object, di cui parleremo in ["Usare i Trait
Objects per Astrarre il Comportamento Condiviso"][trait-objects]<!-- ignore -->
nel Capitolo 18. Per ora, puoi leggere `Box<dyn Error>` come "qualsiasi tipo di
errore". Usare `?` su un valore `Result` in una funzione `main` con il tipo di
errore `Box<dyn Error>` è permesso perché permette a qualsiasi valore `Err` di
essere restituito precocemente. Anche se il corpo di questa funzione `main`
restituirà solo errori di tipo `std::io::Error`, specificando `Box<dyn Error>`,
questa firma continuerà a essere corretta anche se più codice che restituisce
altri errori viene aggiunto al corpo di `main`.

Quando una funzione `main` restituisce un `Result<(), E>`, l'eseguibile uscirà
con un valore di `0` se `main` restituisce `Ok(())` e uscirà con un valore
diverso da zero se `main` restituisce un valore `Err`. Gli eseguibili scritti in
C restituiscono interi quando escono: i programmi che escono con successo
restituiscono l'intero `0`, e i programmi che hanno errori restituiscono un
intero diverso da `0`. Rust restituisce anche interi dagli eseguibili per essere
compatibile con questa convenzione.

La funzione `main` può restituire qualsiasi tipo che implementa [il trait
`std::process::Termination`][termination]<!-- ignore -->, che contiene una
funzione `report` che restituisce un `ExitCode`. Consulta la documentazione
della libreria standard per maggiori informazioni sull'implementazione del trait
`Termination` per i tuoi tipi.

Ora che abbiamo discusso i dettagli della chiamata a `panic!` o della
restituzione di `Result`, torniamo all'argomento di come decidere quale è
appropriato usare in quali casi.

{{#quiz ../quizzes/ch09-02-recoverable-errors-sec2.toml}}

[handle_failure]: ch02-00-guessing-game-tutorial.html#handling-potential-failure-with-result
[trait-objects]: ch18-02-trait-objects.html#using-trait-objects-to-abstract-over-shared-behavior
[termination]: https://doc.rust-lang.org/std/process/trait.Termination.html
