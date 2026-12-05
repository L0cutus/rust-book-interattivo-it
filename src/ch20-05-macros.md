## Macro {#macros}

Abbiamo usato macro come `println!` per tutto il libro, ma non abbiamo ancora esplorato a fondo cosa sia una macro e come funzioni. Il termine _macro_ si riferisce a una famiglia di funzionalità in Rust: le macro dichiarative con `macro_rules!` e tre tipi di macro procedurali:

- Macro `#[derive]` personalizzate che specificano il codice aggiunto con l'attributo `derive` usato su struct ed enum
- Macro simili ad attributi che definiscono attributi personalizzabili utilizzabili su qualsiasi item
- Macro simili a funzioni che sembrano chiamate a funzioni ma operano sui token specificati come loro argomento

Tratteremo ciascuna di queste in dettaglio, ma prima, diamo un'occhiata al motivo per cui abbiamo bisogno delle macro quando abbiamo già le funzioni.

### La differenza tra macro e funzioni {#the-difference-between-macros-and-functions}

Fondamentalmente, le macro sono un modo per scrivere codice che scrive altro codice, noto come _metaprogrammazione_. Nell'Appendice C, discutiamo dell'attributo `derive`, che genera per te un'implementazione di varie trait. Abbiamo anche usato le macro `println!` e `vec!` per tutto il libro. Tutte queste macro si _espandono_ per produrre più codice di quello che hai scritto manualmente.

La metaprogrammazione è utile per ridurre la quantità di codice che devi scrivere e mantenere, il che è anche uno dei ruoli delle funzioni. Tuttavia, le macro hanno alcuni poteri aggiuntivi che le funzioni non hanno.

Una firma di funzione deve dichiarare il numero e il tipo di parametri che la funzione ha. Le macro, d'altra parte, possono accettare un numero variabile di parametri: possiamo chiamare `println!("hello")` con un argomento o `println!("hello {}", name)` con due argomenti. Inoltre, le macro vengono espanse prima che il compiler interpreti il significato del codice, quindi una macro può, ad esempio, implementare una trait su un dato tipo. Una funzione non può farlo, perché viene chiamata a runtime e una trait deve essere implementata a tempo di compilazione.

Lo svantaggio dell'implementazione di una macro invece di una funzione è che le definizioni delle macro sono più complesse delle definizioni delle funzioni perché stai scrivendo codice Rust che scrive codice Rust. A causa di questa indirezione, le definizioni delle macro sono generalmente più difficili da leggere, capire e mantenere rispetto alle definizioni delle funzioni.

Un'altra importante differenza tra macro e funzioni è che devi definire le macro o portarle nell'ambito (scope) _prima_ di chiamarle in un file, a differenza delle funzioni che puoi definire ovunque e chiamare ovunque.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="declarative-macros-with-macro_rules-for-general-metaprogramming"></a>

### Macro dichiarative per la metaprogrammazione generale {#declarative-macros-for-general-metaprogramming}

La forma di macro più utilizzata in Rust è la _macro dichiarativa_. Queste sono anche talvolta chiamate "macro per esempio", "macro `macro_rules!`" o semplicemente "macro". Nel loro nucleo, le macro dichiarative ti permettono di scrivere qualcosa di simile a un'espressione `match` di Rust. Come discusso nel Capitolo 6, le espressioni `match` sono strutture di controllo che prendono un'espressione, confrontano il valore risultante dell'espressione con dei pattern e poi eseguono il codice associato al pattern corrispondente. Anche le macro confrontano un valore con dei pattern associati a codice specifico: in questa situazione, il valore è il codice sorgente Rust letterale passato alla macro; i pattern vengono confrontati con la struttura di quel codice sorgente; e il codice associato a ciascun pattern, quando corrisponde, sostituisce il codice passato alla macro. Tutto questo avviene durante la compilazione.

Per definire una macro, usi la costruzione `macro_rules!`. Esploriamo come usare `macro_rules!` guardando come è definita la macro `vec!`. Il Capitolo 8 ha trattato come possiamo usare la macro `vec!` per creare un nuovo vettore con valori particolari. Per esempio, la seguente macro crea un nuovo vettore contenente tre interi:

```rust
let v: Vec<u32> = vec![1, 2, 3];
```

Potremmo anche usare la macro `vec!` per creare un vettore di due interi o un vettore di cinque slice di stringhe. Non potremmo usare una funzione per fare lo stesso perché non conosceremmo il numero o il tipo di valori in anticipo.

La Lista 20-35 mostra una definizione leggermente semplificata della macro `vec!`.

<Listing number="20-35" file-name="src/lib.rs" caption="Una versione semplificata della definizione della macro `vec!`">

```rust,noplayground
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-35/src/lib.rs}}
```

</Listing>

> Nota: La definizione effettiva della macro `vec!` nella libreria standard include codice per pre-allocare la corretta quantità di memoria in anticipo. Quel codice è un'ottimizzazione che non includiamo qui, per rendere l'esempio più semplice.

L'annotazione `#[macro_export]` indica che questa macro dovrebbe essere resa disponibile ogni volta che la crate in cui la macro è definita viene portata nell'ambito. Senza questa annotazione, la macro non può essere portata nell'ambito.

Iniziamo quindi la definizione della macro con `macro_rules!` e il nome della macro che stiamo definendo _senza_ il punto esclamativo. Il nome, in questo caso `vec`, è seguito da parentesi graffe che denotano il corpo della definizione della macro.

La struttura nel corpo di `vec!` è simile alla struttura di un'espressione `match`. Qui abbiamo un ramo con il pattern `( $( $x:expr ),* )`, seguito da `=>` e il blocco di codice associato a questo pattern. Se il pattern corrisponde, il blocco di codice associato verrà emesso. Dato che questo è l'unico pattern in questa macro, c'è solo un modo valido di corrispondere; qualsiasi altro pattern risulterà in un errore. Le macro più complesse avranno più di un ramo.

La sintassi del pattern valida nelle definizioni delle macro è diversa dalla sintassi del pattern trattata nel Capitolo 19 perché i pattern delle macro sono confrontati con la struttura del codice Rust piuttosto che con i valori. Analizziamo cosa significano i pezzi del pattern nella Lista 20-29; per la sintassi completa del pattern delle macro, vedi la [Rust Reference][ref].

Prima, usiamo un set di parentesi per racchiudere l'intero pattern. Usiamo un segno di dollaro (`$`) per dichiarare una variabile nel sistema delle macro che conterrà il codice Rust corrispondente al pattern. Il segno di dollaro rende chiaro che questa è una variabile macro a differenza di una normale variabile Rust. Poi viene un set di parentesi che cattura i valori che corrispondono al pattern all'interno delle parentesi per l'uso nel codice di sostituzione. All'interno di `$()` c'è `$x:expr`, che corrisponde a qualsiasi espressione Rust e dà all'espressione il nome `$x`.

La virgola dopo `$()` indica che un carattere separatore virgola letterale deve apparire tra ogni istanza del codice che corrisponde al codice in `$()`. L'asterisco `*` specifica che il pattern corrisponde a zero o più di ciò che precede l'asterisco.

Quando chiamiamo questa macro con `vec![1, 2, 3];`, il pattern `$x` corrisponde tre volte con le tre espressioni `1`, `2` e `3`.

Ora diamo un'occhiata al pattern nel corpo del codice associato a questo ramo: `temp_vec.push()` all'interno di `$()*` viene generato per ogni parte che corrisponde a `$()` nel pattern zero o più volte a seconda di quante volte il pattern corrisponde. La `$x` viene sostituita con ogni espressione corrispondente. Quando chiamiamo questa macro con `vec![1, 2, 3];`, il codice generato che sostituisce questa chiamata alla macro sarà il seguente:

```rust,ignore
{
    let mut temp_vec = Vec::new();
    temp_vec.push(1);
    temp_vec.push(2);
    temp_vec.push(3);
    temp_vec
}
```

Abbiamo definito una macro che può accettare qualsiasi numero di argomenti di qualsiasi tipo e può generare codice per creare un vettore contenente gli elementi specificati.

Per imparare di più su come scrivere macro, consulta la documentazione online o altre risorse, come ["The Little Book of Rust Macros"][tlborm] iniziato da Daniel Keep e continuato da Lukas Wirth.

### Macro procedurali per generare codice dagli attributi {#procedural-macros-for-generating-code-from-attributes}

La seconda forma di macro è la macro procedurale, che agisce più come una funzione (ed è un tipo di procedura). Le _macro procedurali_ accettano del codice come input, operano su quel codice e producono del codice come output piuttosto che confrontarsi con pattern e sostituire il codice con altro codice come fanno le macro dichiarative. I tre tipi di macro procedurali sono `derive` personalizzate, simili ad attributi e simili a funzioni, e tutti funzionano in modo simile.

Quando si creano macro procedurali, le definizioni devono risiedere nella loro propria crate con un tipo di crate speciale. Questo è per complesse ragioni tecniche che speriamo di eliminare in futuro. Nella Lista 20-36, mostriamo come definire una macro procedurale, dove `some_attribute` è un segnaposto per l'uso di una specifica varietà di macro.

<Listing number="20-36" file-name="src/lib.rs" caption="Un esempio di definizione di una macro procedurale">

```rust,ignore
use proc_macro::TokenStream;

#[some_attribute]
pub fn some_name(input: TokenStream) -> TokenStream {
}
```

</Listing>

La funzione che definisce una macro procedurale prende un `TokenStream` come input e produce un `TokenStream` come output. Il tipo `TokenStream` è definito dalla crate `proc_macro` che è inclusa con Rust e rappresenta una sequenza di token. Questo è il nucleo della macro: il codice sorgente su cui la macro opera costituisce l'input `TokenStream`, e il codice che la macro produce è l'output `TokenStream`. La funzione ha anche un attributo attaccato ad essa che specifica quale tipo di macro procedurale stiamo creando. Possiamo avere più tipi di macro procedurali nella stessa crate.

Diamo un'occhiata ai diversi tipi di macro procedurali. Inizieremo con una macro `derive` personalizzata e poi spiegheremo le piccole dissomiglianze che rendono le altre forme diverse.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="how-to-write-a-custom-derive-macro"></a>

### Macro `derive` personalizzate {#custom-derive-macros}

Creiamo una crate chiamata `hello_macro` che definisce una trait chiamata `HelloMacro` con una funzione associata chiamata `hello_macro`. Invece di far implementare ai nostri utenti la trait `HelloMacro` per ciascuno dei loro tipi, forniremo una macro procedurale in modo che gli utenti possano annotare il loro tipo con `#[derive(HelloMacro)]` per ottenere un'implementazione predefinita della funzione `hello_macro`. L'implementazione predefinita stamperà `Hello, Macro! My name is TypeName!` dove `TypeName` è il nome del tipo su cui questa trait è stata definita. In altre parole, scriveremo una crate che permette a un altro programmatore di scrivere codice come nella Lista 20-37 usando la nostra crate.

<Listing number="20-37" file-name="src/main.rs" caption="Il codice che un utente della nostra crate sarà in grado di scrivere quando usa la nostra macro procedurale">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-37/src/main.rs}}
```

</Listing>

Questo codice stamperà `Hello, Macro! My name is Pancakes!` quando avremo finito. Il primo passo è creare una nuova crate di libreria, così:

```console
$ cargo new hello_macro --lib
```

Poi, nella Lista 20-38, definiremo la trait `HelloMacro` e la sua funzione associata.

<Listing file-name="src/lib.rs" number="20-38" caption="Una trait semplice che useremo con la macro `derive`">

```rust,noplayground
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-38/hello_macro/src/lib.rs}}
```

</Listing>

Abbiamo una trait e la sua funzione. A questo punto, l'utente della nostra crate potrebbe implementare la trait per ottenere la funzionalità desiderata, come nella Lista 20-39.

<Listing number="20-39" file-name="src/main.rs" caption="Come apparirebbe se gli utenti scrivessero un'implementazione manuale della trait `HelloMacro`">

```rust,ignore
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-39/pancakes/src/main.rs}}
```

</Listing>

Tuttavia, dovrebbero scrivere il blocco di implementazione per ogni tipo che vogliono usare con `hello_macro`; vogliamo risparmiargli questo lavoro.

Inoltre, non possiamo ancora fornire alla funzione `hello_macro` un'implementazione predefinita che stamperà il nome del tipo su cui la trait è implementata: Rust non ha capacità di riflessione, quindi non può cercare il nome del tipo a runtime. Abbiamo bisogno di una macro per generare codice a tempo di compilazione.

Il passo successivo è definire la macro procedurale. Al momento della stesura di questo testo, le macro procedurali devono essere nella loro propria crate. Eventualmente, questa restrizione potrebbe essere rimossa. La convenzione per strutturare le crate e le crate delle macro è la seguente: per una crate chiamata `foo`, una crate di macro procedurale `derive` personalizzata si chiama `foo_derive`. Iniziamo una nuova crate chiamata `hello_macro_derive` dentro il nostro progetto `hello_macro`:

```console
$ cargo new hello_macro_derive --lib
```

Le nostre due crate sono strettamente correlate, quindi creiamo la crate della macro procedurale dentro la directory della nostra crate `hello_macro`. Se cambiamo la definizione della trait in `hello_macro`, dovremo cambiare anche l'implementazione della macro procedurale in `hello_macro_derive`. Le due crate dovranno essere pubblicate separatamente, e i programmatori che usano queste crate dovranno aggiungere entrambe come dipendenze e portarle entrambe nell'ambito. Potremmo invece far sì che la crate `hello_macro` usi `hello_macro_derive` come dipendenza e riesporti il codice della macro procedurale. Tuttavia, il modo in cui abbiamo strutturato il progetto rende possibile per i programmatori usare `hello_macro` anche se non vogliono la funzionalità `derive`.

Dobbiamo dichiarare la crate `hello_macro_derive` come una crate di macro procedurale. Avremo anche bisogno di funzionalità dalle crate `syn` e `quote`, come vedrai tra un momento, quindi dobbiamo aggiungerle come dipendenze. Aggiungi quanto segue al file _Cargo.toml_ per `hello_macro_derive`:

<Listing file-name="hello_macro_derive/Cargo.toml">

```toml
{{#include ../listings/ch20-advanced-features/listing-20-40/hello_macro/hello_macro_derive/Cargo.toml:6:12}}
```

</Listing>

Per iniziare a definire la macro procedurale, metti il codice nella Lista 20-40 nel tuo file _src/lib.rs_ per la crate `hello_macro_derive`. Nota che questo codice non compilerà finché non aggiungiamo una definizione per la funzione `impl_hello_macro`.

<Listing number="20-40" file-name="hello_macro_derive/src/lib.rs" caption="Codice che la maggior parte delle crate di macro procedurali richiederà per elaborare il codice Rust">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-40/hello_macro/hello_macro_derive/src/lib.rs}}
```

</Listing>

Nota che abbiamo diviso il codice nella funzione `hello_macro_derive`, che è responsabile dell'analisi del `TokenStream`, e la funzione `impl_hello_macro`, che è responsabile della trasformazione dell'albero sintattico: questo rende più comodo scrivere una macro procedurale. Il codice nella funzione esterna (`hello_macro_derive` in questo caso) sarà lo stesso per quasi ogni crate di macro procedurale che vedrai o creerai. Il codice che specifichi nel corpo della funzione interna (`impl_hello_macro` in questo caso) sarà diverso a seconda dello scopo della tua macro procedurale.

Abbiamo introdotto tre nuove crate: `proc_macro`, [`syn`][syn]<!-- ignore -->, e [`quote`][quote]<!-- ignore -->. La crate `proc_macro` viene con Rust, quindi non abbiamo dovuto aggiungerla alle dipendenze in _Cargo.toml_. La crate `proc_macro` è l'API del compiler che ci permette di leggere e manipolare il codice Rust dal nostro codice.

La crate `syn` analizza il codice Rust da una stringa in una struttura dati su cui possiamo eseguire operazioni. La crate `quote` trasforma le strutture dati `syn` di nuovo in codice Rust. Queste crate rendono molto più semplice analizzare qualsiasi tipo di codice Rust che potremmo voler gestire: scrivere un parser completo per il codice Rust non è un compito semplice.

La funzione `hello_macro_derive` verrà chiamata quando un utente della nostra libreria specifica `#[derive(HelloMacro)]` su un tipo. Questo è possibile perché abbiamo annotato la funzione `hello_macro_derive` qui con `proc_macro_derive` e specificato il nome `HelloMacro`, che corrisponde al nome della nostra trait; questa è la convenzione che la maggior parte delle macro procedurali segue.

La funzione `hello_macro_derive` converte prima l'`input` da un `TokenStream` a una struttura dati che possiamo poi interpretare ed eseguire operazioni su. È qui che entra in gioco `syn`. La funzione `parse` in `syn` prende un `TokenStream` e restituisce una struct `DeriveInput` che rappresenta il codice Rust analizzato. La Lista 20-41 mostra le parti rilevanti della struct `DeriveInput` che otteniamo dall'analisi della stringa `struct Pancakes;`.

<Listing number="20-41" caption="L'istanza `DeriveInput` che otteniamo quando analizziamo il codice che ha l'attributo della macro nella Lista 20-37">

```rust,ignore
DeriveInput {
    // --snip--

    ident: Ident {
        ident: "Pancakes",
        span: #0 bytes(95..103)
    },
    data: Struct(
        DataStruct {
            struct_token: Struct,
            fields: Unit,
            semi_token: Some(
                Semi
            )
        }
    )
}
```

</Listing>

I campi di questa struct mostrano che il codice Rust che abbiamo analizzato è una struct unit con l'`ident` (_identifier_, cioè il nome) di `Pancakes`. Ci sono più campi su questa struct per descrivere tutti i tipi di codice Rust; controlla la [documentazione di `syn` per `DeriveInput`][syn-docs] per più informazioni.

Presto definiremo la funzione `impl_hello_macro`, che è dove costruiremo il nuovo codice Rust che vogliamo includere. Ma prima di farlo, nota che l'output per la nostra macro `derive` è anche un `TokenStream`. Il `TokenStream` restituito viene aggiunto al codice che gli utenti della nostra crate scrivono, quindi quando compilano la loro crate, otterranno la funzionalità extra che forniamo nel `TokenStream` modificato.

Potresti aver notato che stiamo chiamando `unwrap` per causare un panic nella funzione `hello_macro_derive` se la chiamata alla funzione `syn::parse` fallisce qui. È necessario che la nostra macro procedurale vada in panic sugli errori perché le funzioni `proc_macro_derive` devono restituire `TokenStream` piuttosto che `Result` per conformarsi all'API delle macro procedurali. Abbiamo semplificato questo esempio usando `unwrap`; nel codice di produzione, dovresti fornire messaggi di errore più specifici su cosa è andato storto usando `panic!` o `expect`.

Ora che abbiamo il codice per trasformare il codice Rust annotato da un `TokenStream` in un'istanza `DeriveInput`, generiamo il codice che implementa la trait `HelloMacro` sul tipo annotato, come mostrato nella Lista 20-42.

<Listing number="20-42" file-name="hello_macro_derive/src/lib.rs" caption="Implementare la trait `HelloMacro` usando il codice Rust analizzato">

```rust,ignore
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-42/hello_macro/hello_macro_derive/src/lib.rs:here}}
```

</Listing>

Otteniamo un'istanza della struct `Ident` contenente il nome (identificatore) del tipo annotato usando `ast.ident`. La struct nella Lista 20-41 mostra che quando eseguiamo la funzione `impl_hello_macro` sul codice nella Lista 20-37, l'`ident` che otteniamo avrà il campo `ident` con un valore di `"Pancakes"`. Quindi, la variabile `name` nella Lista 20-42 conterrà un'istanza della struct `Ident` che, quando stampata, sarà la stringa `"Pancakes"`, il nome della struct nella Lista 20-37.

La macro `quote!` ci permette di definire il codice Rust che vogliamo restituire. Il compiler si aspetta qualcosa di diverso dal risultato diretto dell'esecuzione della macro `quote!`, quindi dobbiamo convertirlo in un `TokenStream`. Facciamo questo chiamando il metodo `into`, che consuma questa rappresentazione intermedia e restituisce un valore del tipo `TokenStream` richiesto.

La macro `quote!` fornisce anche alcune meccaniche di templating molto interessanti: possiamo inserire `#name`, e `quote!` lo sostituirà con il valore nella variabile `name`. Puoi anche fare alcune ripetizioni simili a come funzionano le macro regolari. Controlla [la documentazione della crate `quote`][quote-docs] per un'introduzione completa.

Vogliamo che la nostra macro procedurale generi un'implementazione della nostra trait `HelloMacro` per il tipo che l'utente ha annotato, che possiamo ottenere usando `#name`. L'implementazione della trait ha la funzione `hello_macro`, il cui corpo contiene la funzionalità che vogliamo fornire: stampare `Hello, Macro! My name is` e poi il nome del tipo annotato.

La macro `stringify!` usata qui è integrata in Rust. Prende un'espressione Rust, come `1 + 2`, e a tempo di compilazione trasforma l'espressione in una stringa letterale, come `"1 + 2"`. Questo è diverso da `format!` o `println!`, che sono macro che valutano l'espressione e poi trasformano il risultato in una `String`. C'è la possibilità che l'input `#name` possa essere un'espressione da stampare letteralmente, quindi usiamo `stringify!`. Usare `stringify!` risparmia anche un'allocazione convertendo `#name` in una stringa letterale a tempo di compilazione.

A questo punto, `cargo build` dovrebbe completarsi con successo sia in `hello_macro` che in `hello_macro_derive`. Colleghiamo queste crate al codice nella Lista 20-37 per vedere la macro procedurale in azione! Crea un nuovo progetto binario nella tua directory _projects_ usando `cargo new pancakes`. Dobbiamo aggiungere `hello_macro` e `hello_macro_derive` come dipendenze nel _Cargo.toml_ della crate `pancakes`. Se stai pubblicando le tue versioni di `hello_macro` e `hello_macro_derive` su [crates.io](https://crates.io/)<!-- ignore -->, sarebbero dipendenze regolari; se no, puoi specificarle come dipendenze `path` come segue:

```toml
{{#include ../listings/ch20-advanced-features/no-listing-21-pancakes/pancakes/Cargo.toml:6:8}}
```

Metti il codice nella Lista 20-37 in _src/main.rs_, ed esegui `cargo run`: dovrebbe stampare `Hello, Macro! My name is Pancakes!`. L'implementazione della trait `HelloMacro` dalla macro procedurale è stata inclusa senza che la crate `pancakes` dovesse implementarla; `#[derive(HelloMacro)]` ha aggiunto l'implementazione della trait.

Poi, esploriamo come gli altri tipi di macro procedurali differiscono dalle macro `derive` personalizzate.

### Macro simili ad attributi {#attribute-like-macros}

Le macro simili ad attributi sono simili alle macro `derive` personalizzate, ma invece di generare codice per l'attributo `derive`, ti permettono di creare nuovi attributi. Sono anche più flessibili: `derive` funziona solo per struct ed enum; gli attributi possono essere applicati ad altri item, come le funzioni. Ecco un esempio di uso di una macro simile ad attributo. Supponiamo che tu abbia un attributo chiamato `route` che annota le funzioni quando usi un framework per applicazioni web:

```rust,ignore
#[route(GET, "/")]
fn index() {
```

Questo attributo `#[route]` sarebbe definito dal framework come una macro procedurale. La firma della funzione di definizione della macro sarebbe simile a questa:

```rust,ignore
#[proc_macro_attribute]
pub fn route(attr: TokenStream, item: TokenStream) -> TokenStream {
```

Qui, abbiamo due parametri di tipo `TokenStream`. Il primo è per i contenuti dell'attributo: la parte `GET, "/"`. Il secondo è il corpo dell'item a cui l'attributo è attaccato: in questo caso, `fn index() {}` e il resto del corpo della funzione.

A parte questo, le macro simili ad attributi funzionano allo stesso modo delle macro `derive` personalizzate: crei una crate con il tipo di crate `proc-macro` e implementi una funzione che genera il codice che vuoi!

### Macro simili a funzioni {#function-like-macros}

Le macro simili a funzioni definiscono macro che sembrano chiamate a funzioni. Similmente alle macro `macro_rules!`, sono più flessibili delle funzioni; per esempio, possono prendere un numero sconosciuto di argomenti. Tuttavia, le macro `macro_rules!` possono essere definite solo usando la sintassi simile a match che abbiamo discusso nella sezione ["Macro dichiarative per la metaprogrammazione generale"][decl]<!-- ignore --> prima. Le macro simili a funzioni prendono un parametro `TokenStream`, e la loro definizione manipola quel `TokenStream` usando codice Rust come fanno gli altri due tipi di macro procedurali. Un esempio di macro simile a funzione è una macro `sql!` che potrebbe essere chiamata così:

```rust,ignore
let sql = sql!(SELECT * FROM posts WHERE id=1);
```

Questa macro analizzerebbe l'istruzione SQL al suo interno e controllerebbe che sia sintatticamente corretta, il che è un'elaborazione molto più complessa di quella che una macro `macro_rules!` può fare. La macro `sql!` sarebbe definita così:

```rust,ignore
#[proc_macro]
pub fn sql(input: TokenStream) -> TokenStream {
```

Questa definizione è simile alla firma della macro `derive` personalizzata: riceviamo i token che sono dentro le parentesi e restituiamo il codice che volevamo generare.

{{#quiz ../quizzes/ch19-06-macros.toml}}

## Riepilogo {#summary}

Uff! Ora hai alcune funzionalità Rust nella tua cassetta degli attrezzi che probabilmente non userai spesso, ma saprai che sono disponibili in circostanze molto particolari. Abbiamo introdotto diversi argomenti complessi in modo che quando li incontri nei suggerimenti dei messaggi di errore o nel codice di altre persone, sarai in grado di riconoscere questi concetti e sintassi. Usa questo capitolo come riferimento per guidarti verso le soluzioni.

Poi, metteremo in pratica tutto ciò che abbiamo discusso per tutto il libro e faremo un altro progetto!

[ref]: https://doc.rust-lang.org/reference/macros-by-example.html
[tlborm]: https://veykril.github.io/tlborm/
[syn]: https://crates.io/crates/syn
[quote]: https://crates.io/crates/quote
[syn-docs]: https://docs.rs/syn/2.0/syn/struct.DeriveInput.html
[quote-docs]: https://docs.rs/quote
[decl]: #declarative-macros-with-macro_rules-for-general-metaprogramming
