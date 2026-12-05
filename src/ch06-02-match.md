<!-- Old headings. Do not remove or links may break. -->

<a id="the-match-control-flow-operator"></a>

## La struttura di controllo del flusso `match` {#the-match-control-flow-construct}

Rust possiede una struttura di controllo del flusso estremamente potente chiamata `match`, che ti consente di confrontare un valore con una serie di pattern e poi eseguire codice in base al pattern che corrisponde. I pattern possono essere composti da valori letterali, nomi di variabili, caratteri jolly e molte altre cose; il [Capitolo 19][ch19-00-patterns]<!-- ignore --> copre tutti i diversi tipi di pattern e cosa fanno. La potenza di `match` deriva dall'espressività dei pattern e dal fatto che il compilatore conferma che tutti i casi possibili siano gestiti.

Pensa a un'espressione `match` come a una macchina per ordinare le monete: le monete scivolano lungo una pista con fori di dimensioni diverse lungo il percorso, e ogni moneta cade attraverso il primo foro che incontra in cui si adatta. Allo stesso modo, i valori passano attraverso ogni pattern in un `match`, e al primo pattern in cui il valore "si adatta", il valore cade nel blocco di codice associato da utilizzare durante l'esecuzione.

Parlando di monete, usiamole come esempio con `match`! Possiamo scrivere una funzione che prende una moneta statunitense sconosciuta e, in modo simile alla macchina per contare, determina quale moneta è e restituisce il suo valore in centesimi, come mostrato nella Lista 6-3.

<Listing number="6-3" caption="Un enum e un'espressione `match` che ha le varianti dell'enum come suoi pattern">

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-03/src/main.rs:here}}
```

</Listing>

Analizziamo il `match` nella funzione `value_in_cents`. Per prima cosa, elenchiamo la parola chiave `match` seguita da un'espressione, che in questo caso è il valore `coin`. Questo sembra molto simile a un'espressione condizionale usata con `if`, ma c'è una grande differenza: con `if`, la condizione deve valutare a un valore booleano, ma qui può essere di qualsiasi tipo. Il tipo di `coin` in questo esempio è l'enum `Coin` che abbiamo definito nella prima riga.

Successivamente ci sono i rami del `match`. Un ramo ha due parti: un pattern e del codice. Il primo ramo qui ha un pattern che è il valore `Coin::Penny` e poi l'operatore `=>` che separa il pattern e il codice da eseguire. Il codice in questo caso è solo il valore `1`. Ogni ramo è separato dal successivo da una virgola.

Quando l'espressione `match` viene eseguita, confronta il valore risultante con il pattern di ogni ramo, in ordine. Se un pattern corrisponde al valore, viene eseguito il codice associato a quel pattern. Se quel pattern non corrisponde al valore, l'esecuzione continua al ramo successivo, proprio come in una macchina per ordinare le monete. Possiamo avere tutti i rami di cui abbiamo bisogno: nella Lista 6-3, il nostro `match` ha quattro rami.

Il codice associato a ogni ramo è un'espressione, e il valore risultante dell'espressione nel ramo corrispondente è il valore che viene restituito per l'intera espressione `match`.

In genere non usiamo le parentesi graffe se il codice del ramo match è breve, come nella Lista 6-3 dove ogni ramo restituisce semplicemente un valore. Se vuoi eseguire più righe di codice in un ramo match, devi usare le parentesi graffe, e la virgola che segue il ramo diventa opzionale. Ad esempio, il seguente codice stampa "Lucky penny!" ogni volta che il metodo viene chiamato con una `Coin::Penny`, ma restituisce comunque l'ultimo valore del blocco, `1`:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-08-match-arm-multiple-lines/src/main.rs:here}}
```

### Pattern che legano valori {#patterns-that-bind-to-values}

Un'altra caratteristica utile dei rami match è che possono legarsi alle parti dei valori che corrispondono al pattern. Questo è il modo in cui possiamo estrarre valori dalle varianti enum.

Come esempio, cambiamo una delle nostre varianti enum per contenere dati al suo interno. Dal 1999 al 2008, gli Stati Uniti hanno coniato monete da 25 centesimi (quarters) con design diversi per ciascuno dei 50 stati su un lato. Nessun'altra moneta aveva design statali, quindi solo le monete da 25 centesimi hanno questo valore extra. Possiamo aggiungere queste informazioni al nostro `enum` modificando la variante `Quarter` per includere un valore `UsState` memorizzato al suo interno, come abbiamo fatto nella Lista 6-4.

<Listing number="6-4" caption="Un enum `Coin` in cui la variante `Quarter` contiene anche un valore `UsState`">

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-04/src/main.rs:here}}
```

</Listing>

Immaginiamo che un amico stia cercando di collezionare tutte le 50 monete da 25 centesimi degli stati. Mentre ordiniamo il nostro spicciolo per tipo di moneta, chiameremo anche il nome dello stato associato a ogni moneta da 25 centesimi, così che se è una che il nostro amico non ha, può aggiungerla alla sua collezione.

Nell'espressione match per questo codice, aggiungiamo una variabile chiamata `state` al pattern che corrisponde ai valori della variante `Coin::Quarter`. Quando una `Coin::Quarter` corrisponde, la variabile `state` si legherà al valore dello stato di quella moneta. Quindi, possiamo usare `state` nel codice per quel ramo, così:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-09-variable-in-pattern/src/main.rs:here}}
```

Se chiamassimo `value_in_cents(Coin::Quarter(UsState::Alaska))`, `coin` sarebbe `Coin::Quarter(UsState::Alaska)`. Quando confrontiamo quel valore con ciascuno dei rami match, nessuno corrisponde finché non raggiungiamo `Coin::Quarter(state)`. A quel punto, il legame per `state` sarà il valore `UsState::Alaska`. Possiamo quindi usare quel legame nell'espressione `println!`, ottenendo così il valore dello stato interno dalla variante enum `Coin` per `Quarter`.

<!-- Old headings. Do not remove or links may break. -->

<a id="matching-with-optiont"></a>

### Il pattern `match` per `Option<T>` {#the-optiont-match-pattern}

Nella sezione precedente, volevamo ottenere il valore `T` interno dal caso `Some` quando usavamo `Option<T>`; possiamo anche gestire `Option<T>` usando `match`, come abbiamo fatto con l'enum `Coin`! Invece di confrontare monete, confronteremo le varianti di `Option<T>`, ma il modo in cui funziona l'espressione `match` rimane lo stesso.

Diciamo che vogliamo scrivere una funzione che prende un `Option<i32>` e, se c'è un valore all'interno, aggiunge 1 a quel valore. Se non c'è un valore all'interno, la funzione dovrebbe restituire il valore `None` e non tentare di eseguire alcuna operazione.

Questa funzione è molto facile da scrivere, grazie a `match`, e assomiglierà alla Lista 6-5.

<Listing number="6-5" caption="A function that uses a `match` expression on an `Option<i32>`">

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-05/src/main.rs:here}}
```

</Listing>

Esaminiamo più in dettaglio la prima esecuzione di `plus_one`. Quando chiamiamo `plus_one(five)`, la variabile `x` nel corpo di `plus_one` avrà il valore `Some(5)`. Confrontiamo quindi questo valore con ogni ramo match:

```rust,ignore
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-05/src/main.rs:first_arm}}
```

Il valore `Some(5)` non corrisponde al pattern `None`, quindi continuiamo al ramo successivo:

```rust,ignore
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-05/src/main.rs:second_arm}}
```

`Some(5)` corrisponde a `Some(i)`? Sì! Abbiamo la stessa variante. `i` si lega al valore contenuto in `Some`, quindi `i` assume il valore `5`. Il codice nel ramo match viene quindi eseguito, quindi aggiungiamo 1 al valore di `i` e creiamo un nuovo valore `Some` con il nostro totale `6` all'interno.

Ora consideriamo la seconda chiamata di `plus_one` nella Lista 6-5, dove `x` è `None`. Entriamo nel `match` e confrontiamo con il primo ramo:

```rust,ignore
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-05/src/main.rs:first_arm}}
```

Corrisponde! Non c'è alcun valore a cui aggiungere, quindi il programma si ferma e restituisce il valore `None` sul lato destro di `=>`. Poiché il primo ramo ha corrisposto, nessun altro ramo viene confrontato.

Combinare `match` ed enum è utile in molte situazioni. Vedrai questo pattern spesso nel codice Rust: `match` contro un enum, lega una variabile ai dati interni, e poi esegui codice in base ad essi. È un po' complicato all'inizio, ma una volta che ci si abitua, si vorrà averlo in tutti i linguaggi. È costantemente un preferito dagli utenti.

### I match sono esaustivi {#matches-are-exhaustive}

C'è un altro aspetto di `match` di cui dobbiamo discutere: i pattern dei rami devono coprire tutte le possibilità. Considera questa versione della nostra funzione `plus_one`, che ha un bug e non compila:

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-10-non-exhaustive-match/src/main.rs:here}}
```

Non abbiamo gestito il caso `None`, quindi questo codice causerà un bug. Per fortuna, è un bug che Rust sa come catturare. Se proviamo a compilare questo codice, otterremo questo errore:

```console
{{#include ../listings/ch06-enums-and-pattern-matching/no-listing-10-non-exhaustive-match/output.txt}}
```

Rust sa che non abbiamo coperto ogni possibile caso e sa anche quale pattern abbiamo dimenticato! I match in Rust sono _esaustivi_: dobbiamo esaurire ogni ultima possibilità affinché il codice sia valido. Specialmente nel caso di `Option<T>`, quando Rust ci impedisce di dimenticare di gestire esplicitamente il caso `None`, ci protegge dall'assumere che abbiamo un valore quando potremmo avere null, rendendo così impossibile l'errore da un miliardo di dollari discusso in precedenza.

### Pattern catch-all e il segnaposto `_` {#catch-all-patterns-and-the-_-placeholder}

Usando gli enum, possiamo anche intraprendere azioni speciali per alcuni valori particolari, ma per tutti gli altri valori intraprendere un'azione predefinita. Immagina di implementare un gioco in cui, se ottieni un 3 al lancio dei dadi, il tuo giocatore non si muove ma ottiene invece un nuovo cappello elegante. Se ottieni un 7, il tuo giocatore perde un cappello elegante. Per tutti gli altri valori, il tuo giocatore si muove di quel numero di caselle sulla plancia di gioco. Ecco un `match` che implementa quella logica, con il risultato del lancio dei dadi codificato piuttosto che un valore casuale, e tutta l'altra logica rappresentata da funzioni senza corpi perché implementarle effettivamente è fuori dall'ambito (scope) di questo esempio:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-15-binding-catchall/src/main.rs:here}}
```

Per i primi due rami, i pattern sono i valori letterali `3` e `7`. Per l'ultimo ramo che copre ogni altro valore possibile, il pattern è la variabile che abbiamo scelto di chiamare `other`. Il codice che viene eseguito per il ramo `other` usa la variabile passandola alla funzione `move_player`.

Questo codice compila, anche se non abbiamo elencato tutti i valori possibili che un `u8` può avere, perché l'ultimo pattern corrisponderà a tutti i valori non specificati. Questo pattern catch-all soddisfa il requisito che `match` debba essere esaustivo. Nota che dobbiamo mettere il ramo catch-all per ultimo perché i pattern sono valutati in ordine. Se avessimo messo il ramo catch-all prima, gli altri rami non verrebbero mai eseguiti, quindi Rust ci avvertirà se aggiungiamo rami dopo un catch-all!

Rust ha anche un pattern che possiamo usare quando vogliamo un catch-all ma non vogliamo _usare_ il valore nel pattern catch-all: `_` è un pattern speciale che corrisponde a qualsiasi valore e non si lega a quel valore. Questo dice a Rust che non useremo il valore, quindi Rust non ci avvertirà su una variabile non utilizzata.

Cambiamo le regole del gioco: ora, se ottieni qualsiasi cosa diversa da un 3 o un 7, devi rilanciare. Non abbiamo più bisogno di usare il valore catch-all, quindi possiamo cambiare il nostro codice per usare `_` invece della variabile chiamata `other`:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-16-underscore-catchall/src/main.rs:here}}
```

Questo esempio soddisfa anche il requisito di esaustività perché stiamo ignorando esplicitamente tutti gli altri valori nell'ultimo ramo; non abbiamo dimenticato nulla.

Infine, cambiamo di nuovo le regole del gioco in modo che non accada nient'altro al tuo turno se ottieni qualsiasi cosa diversa da un 3 o un 7. Possiamo esprimerlo usando il valore unit (il tipo di tupla vuota che abbiamo menzionato nella sezione ["Il tipo Tuple"][tuples]<!-- ignore -->) come codice che va con il ramo `_`:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-17-underscore-unit/src/main.rs:here}}
```

Qui, stiamo dicendo esplicitamente a Rust che non useremo nessun altro valore che non corrisponda a un pattern in un ramo precedente, e non vogliamo eseguire alcun codice in questo caso.

C'è altro sui pattern e sul matching che tratteremo nel [Capitolo 19][ch19-00-patterns]<!-- ignore -->.

<!-- BEGIN INTERVENTION: 1e4f082c-ffa4-4d33-8726-2dbcd72e1aa2 -->
### Come i match interagiscono con l'ownership {#how-matches-interact-with-ownership}

Se un enum contiene dati non copiabili come una String, dovresti fare attenzione a se un match sposterà o presterà (borrow) quei dati. Ad esempio, questo programma che usa un `Option<String>` compila:

```aquascope,permissions,stepper,boundaries
# fn main() {
let opt: Option<String> = 
    Some(String::from("Hello world"));

match opt {
    Some(_) => println!("Some!"),
    None => println!("None!")
};

println!("{:?}", opt);
# }
```

Ma se sostituiamo il segnaposto in `Some(_)` con un nome di variabile, come `Some(s)`, allora il programma NON compila:

```aquascope,permissions,stepper,boundaries,shouldFail
#fn main() {
let opt: Option<String> = 
    Some(String::from("Hello world"));

match opt {
    // _ became s
    Some(s) => println!("Some: {}", s),
    None => println!("None!")
};

println!("{:?}", opt);`{}`
#}
```


`opt` è un enum semplice &mdash; il suo tipo è `Option<String>` e non un riferimento come `&Option<String>`. Pertanto, un match su `opt` sposterà i campi non ignorati come `s`. Nota come `opt` perde i permessi di lettura e proprietà prima nel secondo programma rispetto al primo. Dopo l'espressione match, i dati all'interno di `opt` sono stati spostati, quindi è illegale leggere `opt` nella `println`.

Se vogliamo dare un'occhiata a `opt` senza spostarne i contenuti, la soluzione idiomatica è fare il match su un riferimento:

```aquascope,permissions,stepper,boundaries
#fn main() {
let opt: Option<String> = 
    Some(String::from("Hello world"));

// opt became &opt
match &opt {
    Some(s) => println!("Some: {}", s),
    None => println!("None!")
};

println!("{:?}", opt);
#}
```

Rust "spingerà verso il basso" il riferimento dall'enum esterno, `&Option<String>`, al campo interno, `&String`. Pertanto `s` ha tipo `&String`, e `opt` può essere usato dopo il match. Per capire meglio questo meccanismo di "spinta verso il basso", vedi la sezione sulle [modalità di binding](https://doc.rust-lang.org/reference/patterns.html#binding-modes) nella Rust Reference.
<!-- END INTERVENTION -->

{{#quiz ../quizzes/ch06-02-match.toml}}

[tuples]: ch03-02-data-types.html#the-tuple-type

[ch19-00-patterns]: ch19-00-patterns.html
