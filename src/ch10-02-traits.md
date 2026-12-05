<!-- Old headings. Do not remove or links may break. -->

<a id="traits-defining-shared-behavior"></a>

## Definire comportamenti condivisi con i trait {#defining-shared-behavior-with-traits}

Un _trait_ definisce le funzionalità che un particolare tipo possiede e può condividere con altri tipi. Possiamo usare i trait per definire comportamenti condivisi in modo astratto. Possiamo usare i _trait bound_ per specificare che un tipo generico può essere qualsiasi tipo che abbia un certo comportamento.

> Nota: I trait sono simili a una funzionalità spesso chiamata _interfacce_ in altri linguaggi, sebbene con alcune differenze.

### Definire un trait {#defining-a-trait}

Il comportamento di un tipo consiste nei metodi che possiamo chiamare su quel tipo. Diversi tipi condividono lo stesso comportamento se possiamo chiamare gli stessi metodi su tutti quei tipi. Le definizioni dei trait sono un modo per raggruppare le firme dei metodi per definire un insieme di comportamenti necessari per raggiungere uno scopo.

Ad esempio, supponiamo di avere più struct che contengono vari tipi e quantità di testo: una struct `NewsArticle` che contiene una notizia pubblicata in una particolare località e una `SocialPost` che può avere, al massimo, 280 caratteri insieme ai metadati che indicano se era un nuovo post, un repost o una risposta a un altro post.

Vogliamo creare una libreria crate di aggregazione media chiamata `aggregator` che possa visualizzare riepiloghi di dati che potrebbero essere memorizzati in un'istanza di `NewsArticle` o `SocialPost`. Per fare ciò, abbiamo bisogno di un riepilogo da ciascun tipo e richiederemo quel riepilogo chiamando un metodo `summarize` su un'istanza. La Listing 10-12 mostra la definizione di un trait pubblico `Summary` che esprime questo comportamento.

<Listing number="10-12" file-name="src/lib.rs" caption="Un trait `Summary` che consiste nel comportamento fornito da un metodo `summarize`">

```rust,noplayground
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-12/src/lib.rs}}
```

</Listing>

Qui, dichiariamo un trait usando la parola chiave `trait` e poi il nome del trait, che in questo caso è `Summary`. Dichiariamo anche il trait come `pub` affinché le crate che dipendono da questa crate possano usare questo trait, come vedremo in alcuni esempi. All'interno delle parentesi graffe, dichiariamo le firme dei metodi che descrivono i comportamenti dei tipi che implementano questo trait, che in questo caso è `fn summarize(&self) -> String`.

Dopo la firma del metodo, invece di fornire un'implementazione all'interno delle parentesi graffe, usiamo un punto e virgola. Ogni tipo che implementa questo trait deve fornire il proprio comportamento personalizzato per il corpo del metodo. Il compiler farà rispettare che qualsiasi tipo che ha il trait `Summary` avrà il metodo `summarize` definito esattamente con questa firma.

Un trait può avere più metodi nel suo corpo: le firme dei metodi sono elencate una per riga e ogni riga termina con un punto e virgola.

### Implementare un trait su un tipo {#implementing-a-trait-on-a-type}

Ora che abbiamo definito le firme desiderate dei metodi del trait `Summary`, possiamo implementarlo sui tipi nella nostra aggregazione media. La Listing 10-13 mostra un'implementazione del trait `Summary` sulla struct `NewsArticle` che usa il titolo, l'autore e la località per creare il valore restituito di `summarize`. Per la struct `SocialPost`, definiamo `summarize` come il nome utente seguito dall'intero testo del post, assumendo che il contenuto del post sia già limitato a 280 caratteri.

<Listing number="10-13" file-name="src/lib.rs" caption="Implementare il trait `Summary` sui tipi `NewsArticle` e `SocialPost`">

```rust,noplayground
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-13/src/lib.rs:here}}
```

</Listing>

Implementare un trait su un tipo è simile all'implementazione di metodi regolari. La differenza è che dopo `impl`, mettiamo il nome del trait che vogliamo implementare, poi usiamo la parola chiave `for`, e poi specifichiamo il nome del tipo su cui vogliamo implementare il trait. All'interno del blocco `impl`, mettiamo le firme dei metodi che la definizione del trait ha definito. Invece di aggiungere un punto e virgola dopo ogni firma, usiamo le parentesi graffe e riempiamo il corpo del metodo con il comportamento specifico che vogliamo che i metodi del trait abbiano per il particolare tipo.

Ora che la libreria ha implementato il trait `Summary` su `NewsArticle` e `SocialPost`, gli utenti della crate possono chiamare i metodi del trait sulle istanze di `NewsArticle` e `SocialPost` nello stesso modo in cui chiamiamo i metodi regolari. L'unica differenza è che l'utente deve portare il trait nell'ambito (scope) così come i tipi. Ecco un esempio di come una crate binaria potrebbe usare la nostra crate libreria `aggregator`:

```rust,ignore
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-01-calling-trait-method/src/main.rs}}
```

Questo codice stampa `1 new post: horse_ebooks: of course, as you probably already know, people`.

Altre crate che dipendono dalla crate `aggregator` possono anche portare il trait `Summary` nell'ambito per implementare `Summary` sui propri tipi. Una restrizione da notare è che possiamo implementare un trait su un tipo solo se il trait o il tipo, o entrambi, sono locali alla nostra crate. Ad esempio, possiamo implementare trait della libreria standard come `Display` su un tipo personalizzato come `SocialPost` come parte della funzionalità della nostra crate `aggregator` perché il tipo `SocialPost` è locale alla nostra crate `aggregator`. Possiamo anche implementare `Summary` su `Vec<T>` nella nostra crate `aggregator` perché il trait `Summary` è locale alla nostra crate `aggregator`.

Ma non possiamo implementare trait esterni su tipi esterni. Ad esempio, non possiamo implementare il trait `Display` su `Vec<T>` all'interno della nostra crate `aggregator`, perché `Display` e `Vec<T>` sono entrambi definiti nella libreria standard e non sono locali alla nostra crate `aggregator`. Questa restrizione fa parte di una proprietà chiamata _coerenza_, e più specificamente la _regola dell'orfano_, così chiamata perché il tipo genitore non è presente. Questa regola assicura che il codice di altre persone non possa rompere il tuo codice e viceversa. Senza la regola, due crate potrebbero implementare lo stesso trait per lo stesso tipo, e Rust non saprebbe quale implementazione usare.

<!-- Old headings. Do not remove or links may break. -->

<a id="default-implementations"></a>

### Usare implementazioni predefinite {#using-default-implementations}

A volte è utile avere un comportamento predefinito per alcuni o tutti i metodi in un trait invece di richiedere implementazioni per tutti i metodi su ogni tipo. Poi, quando implementiamo il trait su un particolare tipo, possiamo mantenere o sovrascrivere il comportamento predefinito di ogni metodo.

Nella Listing 10-14, specifichiamo una stringa predefinita per il metodo `summarize` del trait `Summary` invece di definire solo la firma del metodo, come abbiamo fatto nella Listing 10-12.

<Listing number="10-14" file-name="src/lib.rs" caption="Definire un trait `Summary` con un'implementazione predefinita del metodo `summarize`">

```rust,noplayground
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-14/src/lib.rs:here}}
```

</Listing>

Per usare un'implementazione predefinita per riassumere le istanze di `NewsArticle`, specifichiamo un blocco `impl` vuoto con `impl Summary for NewsArticle {}`.

Anche se non stiamo più definendo direttamente il metodo `summarize` su `NewsArticle`, abbiamo fornito un'implementazione predefinita e specificato che `NewsArticle` implementa il trait `Summary`. Di conseguenza, possiamo ancora chiamare il metodo `summarize` su un'istanza di `NewsArticle`, così:

```rust,ignore
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-02-calling-default-impl/src/main.rs:here}}
```

Questo codice stampa `New article available! (Read more...)`.

Creare un'implementazione predefinita non richiede di cambiare nulla sull'implementazione di `Summary` su `SocialPost` nella Listing 10-13. La ragione è che la sintassi per sovrascrivere un'implementazione predefinita è la stessa della sintassi per implementare un metodo del trait che non ha un'implementazione predefinita.

Le implementazioni predefinite possono chiamare altri metodi nello stesso trait, anche se quegli altri metodi non hanno un'implementazione predefinita. In questo modo, un trait può fornire molta funzionalità utile e richiedere agli implementatori di specificare solo una piccola parte di essa. Ad esempio, potremmo definire il trait `Summary` per avere un metodo `summarize_author` la cui implementazione è obbligatoria, e poi definire un metodo `summarize` che ha un'implementazione predefinita che chiama il metodo `summarize_author`:

```rust,noplayground
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-03-default-impl-calls-other-methods/src/lib.rs:here}}
```

Per usare questa versione di `Summary`, dobbiamo solo definire `summarize_author` quando implementiamo il trait su un tipo:

```rust,ignore
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-03-default-impl-calls-other-methods/src/lib.rs:impl}}
```

Dopo aver definito `summarize_author`, possiamo chiamare `summarize` sulle istanze della struct `SocialPost`, e l'implementazione predefinita di `summarize` chiamerà la definizione di `summarize_author` che abbiamo fornito. Poiché abbiamo implementato `summarize_author`, il trait `Summary` ci ha dato il comportamento del metodo `summarize` senza richiederci di scrivere altro codice. Ecco come appare:

```rust,ignore
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-03-default-impl-calls-other-methods/src/main.rs:here}}
```

Questo codice stampa `1 new post: (Read more from @horse_ebooks...)`.

Nota che non è possibile chiamare l'implementazione predefinita da un'implementazione che sovrascrive quello stesso metodo.

{{#quiz ../quizzes/ch10-02-traits-sec1.toml}}

<!-- Old headings. Do not remove or links may break. -->

<a id="traits-as-parameters"></a>

### Usare i trait come parametri {#using-traits-as-parameters}

Ora che sai come definire e implementare i trait, possiamo esplorare come usare i trait per definire funzioni che accettano molti tipi diversi. Useremo il trait `Summary` che abbiamo implementato sui tipi `NewsArticle` e `SocialPost` nella Listing 10-13 per definire una funzione `notify` che chiama il metodo `summarize` sul suo parametro `item`, che è di un certo tipo che implementa il trait `Summary`. Per fare ciò, usiamo la sintassi `impl Trait`, così:

```rust,ignore
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-04-traits-as-parameters/src/lib.rs:here}}
```

Invece di un tipo concreto per il parametro `item`, specifichiamo la parola chiave `impl` e il nome del trait. Questo parametro accetta qualsiasi tipo che implementa il trait specificato. Nel corpo di `notify`, possiamo chiamare qualsiasi metodo su `item` che proviene dal trait `Summary`, come `summarize`. Possiamo chiamare `notify` e passare qualsiasi istanza di `NewsArticle` o `SocialPost`. Il codice che chiama la funzione con qualsiasi altro tipo, come una `String` o un `i32`, non compilerà, perché quei tipi non implementano `Summary`.

<!-- Old headings. Do not remove or links may break. -->

<a id="fixing-the-largest-function-with-trait-bounds"></a>

#### Sintassi dei trait bound {#trait-bound-syntax}

La sintassi `impl Trait` funziona per casi semplici ma è in realtà una sintassi zuccherata per una forma più lunga nota come _trait bound_; assomiglia a questo:

```rust,ignore
pub fn notify<T: Summary>(item: &T) {
    println!("Breaking news! {}", item.summarize());
}
```

Questa forma più lunga è equivalente all'esempio nella sezione precedente ma è più prolissa. Mettiamo i trait bound con la dichiarazione del parametro di tipo generico dopo i due punti e dentro le parentesi angolari.

La sintassi `impl Trait` è comoda e rende il codice più conciso nei casi semplici, mentre la sintassi completa dei trait bound può esprimere più complessità in altri casi. Ad esempio, possiamo avere due parametri che implementano `Summary`. Farlo con la sintassi `impl Trait` sembra così:

```rust,ignore
pub fn notify(item1: &impl Summary, item2: &impl Summary) {
```

Usare `impl Trait` è appropriato se vogliamo che questa funzione permetta a `item1` e `item2` di avere tipi diversi (purché entrambi i tipi implementino `Summary`). Se vogliamo forzare entrambi i parametri ad avere lo stesso tipo, tuttavia, dobbiamo usare un trait bound, così:

```rust,ignore
pub fn notify<T: Summary>(item1: &T, item2: &T) {
```

Il tipo generico `T` specificato come tipo dei parametri `item1` e `item2` vincola la funzione in modo che il tipo concreto del valore passato come argomento per `item1` e `item2` debba essere lo stesso.

<!-- Old headings. Do not remove or links may break. -->

<a id="specifying-multiple-trait-bounds-with-the--syntax"></a>

#### Più trait bound con la sintassi `+` {#multiple-trait-bounds-with-the--syntax}

Possiamo anche specificare più di un trait bound. Supponiamo che volessimo che `notify` usasse la formattazione di visualizzazione così come `summarize` su `item`: specifichiamo nella definizione di `notify` che `item` deve implementare sia `Display` che `Summary`. Possiamo farlo usando la sintassi `+`:

```rust,ignore
pub fn notify(item: &(impl Summary + Display)) {
```

La sintassi `+` è valida anche con i trait bound sui tipi generici:

```rust,ignore
pub fn notify<T: Summary + Display>(item: &T) {
```

Con i due trait bound specificati, il corpo di `notify` può chiamare `summarize` e usare `{}` per formattare `item`.

#### Trait bound più chiari con le clausole `where` {#clearer-trait-bounds-with-where-clauses}

Usare troppi trait bound ha i suoi svantaggi. Ogni generico ha i suoi trait bound, quindi le funzioni con più parametri di tipo generico possono contenere molte informazioni sui trait bound tra il nome della funzione e la sua lista di parametri, rendendo la firma della funzione difficile da leggere. Per questo motivo, Rust ha una sintassi alternativa per specificare i trait bound dentro una clausola `where` dopo la firma della funzione. Quindi, invece di scrivere questo:

```rust,ignore
fn some_function<T: Display + Clone, U: Clone + Debug>(t: &T, u: &U) -> i32 {
```

possiamo usare una clausola `where`, così:

```rust,ignore
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-07-where-clause/src/lib.rs:here}}
```

La firma di questa funzione è meno affollata: il nome della funzione, la lista dei parametri e il tipo restituito sono vicini, simile a una funzione senza molti trait bound.

### Restituire tipi che implementano i trait {#returning-types-that-implement-traits}

Possiamo anche usare la sintassi `impl Trait` nella posizione di restituzione per restituire un valore di un certo tipo che implementa un trait, come mostrato qui:

```rust,ignore
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-05-returning-impl-trait/src/lib.rs:here}}
```

Usando `impl Summary` per il tipo restituito, specifichiamo che la funzione `returns_summarizable` restituisce un certo tipo che implementa il trait `Summary` senza nominare il tipo concreto. In questo caso, `returns_summarizable` restituisce un `SocialPost`, ma il codice che chiama questa funzione non ha bisogno di saperlo.

La capacità di specificare un tipo restituito solo dal trait che implementa è particolarmente utile nel contesto delle closure e degli iteratori, che trattiamo nel Capitolo 13. Le closure e gli iteratori creano tipi che solo il compiler conosce o tipi che sono molto lunghi da specificare. La sintassi `impl Trait` ti permette di specificare concisamente che una funzione restituisce un certo tipo che implementa il trait `Iterator` senza dover scrivere un tipo molto lungo.

Tuttavia, puoi usare `impl Trait` solo se stai restituendo un singolo tipo. Ad esempio, questo codice che restituisce o un `NewsArticle` o un `SocialPost` con il tipo restituito specificato come `impl Summary` non funzionerebbe:

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-06-impl-trait-returns-one-type/src/lib.rs:here}}
```

Restituire o un `NewsArticle` o un `SocialPost` non è permesso a causa delle restrizioni su come la sintassi `impl Trait` è implementata nel compiler. Tratteremo come scrivere una funzione con questo comportamento nella sezione ["Usare gli oggetti trait per astrarsi sul comportamento condiviso"][trait-objects]<!-- ignore --> del Capitolo 18.

### Usare i trait bound per implementare metodi condizionalmente {#using-trait-bounds-to-conditionally-implement-methods}

Usando un trait bound con un blocco `impl` che usa parametri di tipo generico, possiamo implementare metodi condizionalmente per i tipi che implementano i trait specificati. Ad esempio, il tipo `Pair<T>` nella Listing 10-15 implementa sempre la funzione `new` per restituire una nuova istanza di `Pair<T>` (ricorda dalla sezione ["Sintassi dei metodi"][methods]<!-- ignore --> del Capitolo 5 che `Self` è un alias di tipo per il tipo del blocco `impl`, che in questo caso è `Pair<T>`). Ma nel prossimo blocco `impl`, `Pair<T>` implementa il metodo `cmp_display` solo se il suo tipo interno `T` implementa il trait `PartialOrd` che abilita il confronto _e_ il trait `Display` che abilita la stampa.

<Listing number="10-15" file-name="src/lib.rs" caption="Implementare metodi condizionalmente su un tipo generico a seconda dei trait bound">

```rust,noplayground
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-15/src/lib.rs}}
```

</Listing>

Possiamo anche implementare condizionalmente un trait per qualsiasi tipo che implementa un altro trait. Le implementazioni di un trait su qualsiasi tipo che soddisfa i trait bound sono chiamate _implementazioni blanket_ e sono usate estesamente nella libreria standard Rust. Ad esempio, la libreria standard implementa il trait `ToString` su qualsiasi tipo che implementa il trait `Display`. Il blocco `impl` nella libreria standard sembra simile a questo codice:

```rust,ignore
impl<T: Display> ToString for T {
    // --snip--
}
```

Poiché la libreria standard ha questa implementazione blanket, possiamo chiamare il metodo `to_string` definito dal trait `ToString` su qualsiasi tipo che implementa il trait `Display`. Ad esempio, possiamo trasformare gli interi nei loro corrispondenti valori `String` così perché gli interi implementano `Display`:

```rust
let s = 3.to_string();
```

Le implementazioni blanket appaiono nella documentazione del trait nella sezione "Implementors".

I trait e i trait bound ci permettono di scrivere codice che usa parametri di tipo generico per ridurre la duplicazione ma anche specificare al compiler che vogliamo che il tipo generico abbia un particolare comportamento. Il compiler può poi usare le informazioni dei trait bound per verificare che tutti i tipi concreti usati con il nostro codice forniscano il comportamento corretto. Nei linguaggi tipati dinamicamente, otterremmo un errore a runtime se chiamassimo un metodo su un tipo che non definiva il metodo. Ma Rust sposta questi errori al tempo di compilazione così che siamo costretti a risolvere i problemi prima che il nostro codice possa anche essere eseguito. Inoltre, non dobbiamo scrivere codice che controlli il comportamento a runtime, perché abbiamo già controllato al tempo di compilazione. Farlo migliora le prestazioni senza dover rinunciare alla flessibilità dei generici.

{{#quiz ../quizzes/ch10-02-traits-sec2.toml}}

[trait-objects]: ch18-02-trait-objects.html#using-trait-objects-to-abstract-over-shared-behavior
[methods]: ch05-03-method-syntax.html#method-syntax
