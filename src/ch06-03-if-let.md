## Controllo di flusso conciso con `if let` e `let...else` {#concise-control-flow-with-if-let-and-letelse}

La sintassi `if let` ti consente di combinare `if` e `let` in un modo meno verboso per gestire i valori che corrispondono a un solo pattern, ignorando tutti gli altri. Considera il programma nella Lista 6-6 che effettua un match su un valore `Option<u8>` nella variabile `config_max`, ma vuole eseguire il codice solo se il valore è la variante `Some`.

<Listing number="6-6" caption="Un `match` che si preoccupa solo di eseguire il codice quando il valore è `Some`">

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-06/src/main.rs:here}}
```

</Listing>

Se il valore è `Some`, stampiamo il valore contenuto nella variante `Some` associandolo alla variabile `max` nel pattern. Non vogliamo fare nulla con il valore `None`. Per soddisfare l'espressione `match`, dobbiamo aggiungere `_ => ()` dopo aver elaborato solo una variante, il che rappresenta un codice boilerplate fastidioso da aggiungere.

In alternativa, potremmo scrivere questo in modo più breve usando `if let`. Il seguente codice si comporta esattamente come il `match` nella Lista 6-6:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-12-if-let/src/main.rs:here}}
```

La sintassi `if let` accetta un pattern e un'espressione separati da un segno di uguale. Funziona allo stesso modo di un `match`, dove l'espressione viene passata al `match` e il pattern è il suo primo ramo. In questo caso, il pattern è `Some(max)`, e `max` si associa al valore interno a `Some`. Possiamo quindi usare `max` nel corpo del blocco `if let` nello stesso modo in cui abbiamo usato `max` nel ramo `match` corrispondente. Il codice nel blocco `if let` viene eseguito solo se il valore corrisponde al pattern.

Usare `if let` significa scrivere meno codice, avere meno indentazione e meno codice boilerplate. Tuttavia, si perde il controllo esaustivo imposto da `match`, che garantisce di non dimenticare di gestire alcun caso. La scelta tra `match` e `if let` dipende da ciò che stai facendo nella tua situazione specifica e se guadagnare in concisione è un compromesso appropriato per perdere il controllo esaustivo.

In altre parole, puoi pensare a `if let` come a una sintassi zuccherata per un `match` che esegue il codice quando il valore corrisponde a un pattern e poi ignora tutti gli altri valori.

Possiamo includere un `else` con un `if let`. Il blocco di codice associato all'`else` è lo stesso che andrebbe associato al caso `_` nell'espressione `match` equivalente a `if let` e `else`. Ricorda la definizione dell'enum `Coin` nella Lista 6-4, dove la variante `Quarter` conteneva anche un valore `UsState`. Se volessimo contare tutte le monete diverse da una quarter mentre annunciamo anche lo stato delle quarters, potremmo farlo con un'espressione `match`, così:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-13-count-and-announce-match/src/main.rs:here}}
```

Oppure potremmo usare un'espressione `if let` e `else`, così:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-14-count-and-announce-if-let-else/src/main.rs:here}}
```

## Rimanere sul "percorso felice" con `let...else` {#staying-on-the-happy-path-with-letelse}

Il pattern comune è eseguire un certo calcolo quando un valore è presente e restituire un valore predefinito in caso contrario. Continuando con il nostro esempio delle monete con un valore `UsState`, se volessimo dire qualcosa di divertente a seconda di quanto fosse antico lo stato sulla quarter, potremmo introdurre un metodo su `UsState` per controllare l'età di uno stato, così:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-07/src/main.rs:state}}
```

Quindi, potremmo usare `if let` per fare il match sul tipo di moneta, introducendo una variabile `state` all'interno del corpo della condizione, come nella Lista 6-7.

<Listing number="6-7" caption="Verificare se uno stato esisteva nel 1900 usando condizionali annidati dentro un `if let`">

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-07/src/main.rs:describe}}
```

</Listing>

Questo fa il suo lavoro, ma ha spinto il lavoro all'interno del corpo dell'istruzione `if let`, e se il lavoro da fare è più complicato, potrebbe essere difficile seguire esattamente come i rami di primo livello si relazionano tra loro. Potremmo anche sfruttare il fatto che le espressioni producono un valore, sia per produrre `state` dall'`if let` sia per uscire in anticipo, come nella Lista 6-8. (Potresti fare qualcosa di simile anche con un `match`.)

<Listing number="6-8" caption="Usare `if let` per produrre un valore o uscire in anticipo">

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-08/src/main.rs:describe}}
```

</Listing>

Anche questo è un po' fastidioso da seguire a suo modo! Un ramo dell'`if let` produce un valore, e l'altro esce completamente dalla funzione.

Per rendere questo pattern comune più gradevole da esprimere, Rust ha `let...else`. La sintassi `let...else` accetta un pattern sul lato sinistro e un'espressione sul lato destro, molto simile a `if let`, ma non ha un ramo `if`, solo un ramo `else`. Se il pattern corrisponde, assocerà il valore dal pattern nell'ambito (scope) esterno. Se il pattern _non_ corrisponde, il programma confluirà nel ramo `else`, che deve uscire dalla funzione.

Nella Lista 6-9, puoi vedere come appare la Lista 6-8 quando si usa `let...else` al posto di `if let`.

<Listing number="6-9" caption="Usare `let...else` per chiarire il flusso attraverso la funzione">

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-09/src/main.rs:describe}}
```

</Listing>

Nota che in questo modo si rimane sul "percorso felice" nel corpo principale della funzione, senza avere un flusso di controllo significativamente diverso per due rami come faceva l'`if let`.

Se hai una situazione in cui la logica del tuo programma è troppo verbosa da esprimere usando un `match`, ricorda che `if let` e `let...else` sono anch'essi nella tua cassetta degli attrezzi Rust.

{{#quiz ../quizzes/ch06-03-if-let.toml}}

## Riepilogo {#summary}

Abbiamo ora trattato come usare gli enum per creare tipi personalizzati che possono essere uno di un insieme di valori enumerati. Abbiamo mostrato come il tipo `Option<T>` della libreria standard ti aiuti a usare il sistema dei tipi per prevenire errori. Quando i valori degli enum contengono dati al loro interno, puoi usare `match` o `if let` per estrarre e usare quei valori, a seconda di quanti casi devi gestire.

I tuoi programmi Rust possono ora esprimere concetti del tuo dominio usando struct ed enum. Creare tipi personalizzati da usare nella tua API garantisce la sicurezza dei tipi: il compilatore si assicurerà che le tue funzioni ricevano solo valori del tipo che ogni funzione si aspetta.

Per fornire ai tuoi utenti un'API ben organizzata, semplice da usare e che esponga esattamente ciò di cui gli utenti hanno bisogno, rivolgiamoci ora ai moduli di Rust.
