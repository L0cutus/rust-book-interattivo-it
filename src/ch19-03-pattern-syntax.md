## Sintassi dei pattern {#pattern-syntax}

In questa sezione, raccogliamo tutta la sintassi valida nei pattern e discutiamo perché e quando potresti voler usare ciascuno di essi.

### Corrispondenza con i letterali {#matching-literals}

Come hai visto nel Capitolo 6, puoi confrontare i pattern direttamente con i letterali. Il seguente codice fornisce alcuni esempi:

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/no-listing-01-literals/src/main.rs:here}}
```

Questo codice stampa `one` perché il valore in `x` è `1`. Questa sintassi è utile quando vuoi che il tuo codice esegua un'azione se riceve un particolare valore concreto.

### Corrispondenza con variabili nominate {#matching-named-variables}

Le variabili nominate sono pattern irrefutabili che corrispondono a qualsiasi valore, e le abbiamo usate molte volte in questo libro. Tuttavia, c'è una complicazione quando si usano variabili nominate nelle espressioni `match`, `if let` o `while let`. Poiché ciascuno di questi tipi di espressioni inizia un nuovo ambito (scope), le variabili dichiarate come parte di un pattern all'interno di queste espressioni oscureranno (shadowing) quelle con lo stesso nome all'esterno delle costruzioni, come accade con tutte le variabili. Nella Lista 19-11, dichiariamo una variabile chiamata `x` con il valore `Some(5)` e una variabile `y` con il valore `10`. Creiamo quindi un'espressione `match` sul valore `x`. Guarda i pattern nei rami del match e la `println!` alla fine, e cerca di capire cosa stamperà il codice prima di eseguirlo o di leggere oltre.

<Listing number="19-11" file-name="src/main.rs" caption="Un'espressione `match` con un ramo che introduce una nuova variabile che oscura una variabile esistente `y`">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-11/src/main.rs:here}}
```

</Listing>

Analizziamo cosa succede quando l'espressione `match` viene eseguita. Il pattern nel primo ramo del match non corrisponde al valore definito di `x`, quindi il codice continua.

Il pattern nel secondo ramo del match introduce una nuova variabile chiamata `y` che corrisponderà a qualsiasi valore all'interno di un valore `Some`. Poiché ci troviamo in un nuovo ambito all'interno dell'espressione `match`, questa è una nuova variabile `y`, non la `y` che abbiamo dichiarato all'inizio con il valore `10`. Questo nuovo binding `y` corrisponderà a qualsiasi valore all'interno di un `Some`, che è ciò che abbiamo in `x`. Pertanto, questa nuova `y` si lega al valore interno del `Some` in `x`. Quel valore è `5`, quindi l'espressione per quel ramo viene eseguita e stampa `Matched, y = 5`.

Se `x` fosse stato un valore `None` invece di `Some(5)`, i pattern nei primi due rami non avrebbero corrisposto, quindi il valore avrebbe corrisposto al trattino basso. Non abbiamo introdotto la variabile `x` nel pattern del ramo con il trattino basso, quindi la `x` nell'espressione è ancora la `x` esterna che non è stata oscurata. In questo caso ipotetico, il `match` stamperebbe `Default case, x = None`.

Quando l'espressione `match` è terminata, il suo ambito finisce, e così anche l'ambito della `y` interna. L'ultima `println!` produce `at the end: x = Some(5), y = 10`.

Per creare un'espressione `match` che confronti i valori della `x` e della `y` esterne, invece di introdurre una nuova variabile che oscura la variabile `y` esistente, dovremmo usare invece una condizione di guardia del match (match guard). Parleremo delle guardie del match più avanti nella sezione ["Aggiungere condizioni con le guardie del match"](#adding-conditionals-with-match-guards)<!-- ignore -->.

<!-- Old headings. Do not remove or links may break. -->
<a id="multiple-patterns"></a>

### Corrispondenza con più pattern {#matching-multiple-patterns}

Nelle espressioni `match`, puoi confrontare più pattern usando la sintassi `|`, che è l'operatore _or_ dei pattern. Ad esempio, nel seguente codice, confrontiamo il valore di `x` con i rami del match, il primo dei quali ha un'opzione _or_, il che significa che se il valore di `x` corrisponde a uno dei valori in quel ramo, il codice di quel ramo verrà eseguito:


```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/no-listing-02-multiple-patterns/src/main.rs:here}}
```

Questo codice stampa `one or two`.

### Corrispondenza con intervalli di valori con `..=` {#matching-ranges-of-values-with-}

La sintassi `..=` ci permette di corrispondere a un intervallo inclusivo di valori. Nel seguente codice, quando un pattern corrisponde a uno qualsiasi dei valori all'interno dell'intervallo dato, quel ramo verrà eseguito:

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/no-listing-03-ranges/src/main.rs:here}}
```

Se `x` è `1`, `2`, `3`, `4` o `5`, il primo ramo corrisponderà. Questa sintassi è più comoda per più valori di match rispetto all'uso dell'operatore `|` per esprimere la stessa idea; se dovessimo usare `|`, dovremmo specificare `1 | 2 | 3 | 4 | 5`. Specificare un intervallo è molto più breve, soprattutto se vogliamo corrispondere, ad esempio, a qualsiasi numero tra 1 e 1.000!

Il compilatore verifica che l'intervallo non sia vuoto al momento della compilazione, e poiché gli unici tipi per i quali Rust può determinare se un intervallo è vuoto o meno sono `char` e i valori numerici, gli intervalli sono consentiti solo con valori numerici o `char`.

Ecco un esempio che utilizza intervalli di valori `char`:

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/no-listing-04-ranges-of-char/src/main.rs:here}}
```

Rust può stabilire che `'c'` è all'interno dell'intervallo del primo pattern e stampa `early ASCII letter`.

### Destrutturazione per scomporre i valori {#destructuring-to-break-apart-values}

Possiamo anche usare i pattern per destrutturare struct, enum e tuple per usare diverse parti di questi valori. Analizziamo ogni valore.

<!-- Old headings. Do not remove or links may break. -->

<a id="destructuring-structs"></a>

#### Struct {#structs}

La Lista 19-12 mostra una struct `Point` con due campi, `x` e `y`, che possiamo scomporre usando un pattern con un'istruzione `let`.

<Listing number="19-12" file-name="src/main.rs" caption="Destrutturare i campi di una struct in variabili separate">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-12/src/main.rs}}
```

</Listing>

Questo codice crea le variabili `a` e `b` che corrispondono ai valori dei campi `x` e `y` della struct `p`. Questo esempio mostra che i nomi delle variabili nel pattern non devono necessariamente corrispondere ai nomi dei campi della struct. Tuttavia, è comune far corrispondere i nomi delle variabili ai nomi dei campi per ricordare più facilmente quali variabili provenivano da quali campi. A causa di questo uso comune, e perché scrivere `let Point { x: x, y: y } = p;` contiene molta duplicazione, Rust ha una scorciatoia per i pattern che corrispondono ai campi della struct: devi solo elencare il nome del campo della struct, e le variabili create dal pattern avranno gli stessi nomi. La Lista 19-13 si comporta allo stesso modo del codice nella Lista 19-12, ma le variabili create nel pattern `let` sono `x` e `y` invece di `a` e `b`.

<Listing number="19-13" file-name="src/main.rs" caption="Destrutturare i campi della struct usando la scorciatoia dei campi della struct">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-13/src/main.rs}}
```

</Listing>

Questo codice crea le variabili `x` e `y` che corrispondono ai campi `x` e `y` della variabile `p`. Il risultato è che le variabili `x` e `y` contengono i valori dalla struct `p`.

Possiamo anche destrutturare con valori letterali come parte del pattern della struct piuttosto che creare variabili per tutti i campi. Facendo ciò, ci permette di testare alcuni dei campi per valori particolari mentre creiamo variabili per destrutturare gli altri campi.

Nella Lista 19-14, abbiamo un'espressione `match` che separa i valori `Point` in tre casi: punti che giacciono direttamente sull'asse `x` (vero quando `y = 0`), sull'asse `y` (`x = 0`), o su nessuno degli assi.

<Listing number="19-14" file-name="src/main.rs" caption="Destrutturare e corrispondere a valori letterali in un unico pattern">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-14/src/main.rs:here}}
```

</Listing>

Il primo ramo corrisponderà a qualsiasi punto che giace sull'asse `x` specificando che il campo `y` corrisponde se il suo valore corrisponde al letterale `0`. Il pattern crea comunque una variabile `x` che possiamo usare nel codice per questo ramo.

Allo stesso modo, il secondo ramo corrisponde a qualsiasi punto sull'asse `y` specificando che il campo `x` corrisponde se il suo valore è `0` e crea una variabile `y` per il valore del campo `y`. Il terzo ramo non specifica alcun letterale, quindi corrisponde a qualsiasi altra `Point` e crea variabili per entrambi i campi `x` e `y`.

In questo esempio, il valore `p` corrisponde al secondo ramo in virtù del fatto che `x` contiene uno `0`, quindi questo codice stamperà `On the y axis at 7`.

Ricorda che un'espressione `match` smette di controllare i rami una volta trovato il primo pattern corrispondente, quindi anche se `Point { x: 0, y: 0 }` è sull'asse `x` e sull'asse `y`, questo codice stamperebbe solo `On the x axis at 0`.

<!-- Old headings. Do not remove or links may break. -->

<a id="destructuring-enums"></a>

#### Enum {#enums}

Abbiamo destrutturato gli enum in questo libro (ad esempio, la Lista 6-5 nel Capitolo 6), ma non abbiamo ancora discusso esplicitamente che il pattern per destrutturare un enum corrisponde al modo in cui i dati memorizzati all'interno dell'enum sono definiti. Come esempio, nella Lista 19-15, usiamo l'enum `Message` dalla Lista 6-2 e scriviamo un `match` con pattern che destruttureranno ogni valore interno.

<Listing number="19-15" file-name="src/main.rs" caption="Destrutturare varianti di enum che contengono diversi tipi di valori">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-15/src/main.rs}}
```

</Listing>

Questo codice stamperà `Change color to red 0, green 160, and blue 255`. Prova a cambiare il valore di `msg` per vedere il codice degli altri rami eseguito.

Per le varianti di enum senza dati, come `Message::Quit`, non possiamo destrutturare ulteriormente il valore. Possiamo solo corrispondere al valore letterale `Message::Quit`, e non ci sono variabili in quel pattern.

Per le varianti di enum simili a struct, come `Message::Move`, possiamo usare un pattern simile al pattern che specifichiamo per corrispondere alle struct. Dopo il nome della variante, mettiamo le parentesi graffe e poi elenchiamo i campi con variabili in modo da scomporre i pezzi da usare nel codice per questo ramo. Qui usiamo la forma abbreviata come abbiamo fatto nella Lista 19-13.

Per le varianti di enum simili a tuple, come `Message::Write` che contiene una tupla con un elemento e `Message::ChangeColor` che contiene una tupla con tre elementi, il pattern è simile al pattern che specifichiamo per corrispondere alle tuple. Il numero di variabili nel pattern deve corrispondere al numero di elementi nella variante che stiamo corrispondendo.

<!-- Old headings. Do not remove or links may break. -->

<a id="destructuring-nested-structs-and-enums"></a>

#### Struct ed enum annidati {#nested-structs-and-enums}

Finora, i nostri esempi hanno tutti corrisposto a struct o enum di un livello di profondità, ma la corrispondenza può funzionare anche su elementi annidati! Ad esempio, possiamo rifattorizzare il codice nella Lista 19-15 per supportare i colori RGB e HSV nel messaggio `ChangeColor`, come mostrato nella Lista 19-16.

<Listing number="19-16" caption="Corrispondenza con enum annidati">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-16/src/main.rs}}
```

</Listing>

Il pattern del primo ramo nell'espressione `match` corrisponde a una variante di enum `Message::ChangeColor` che contiene una variante `Color::Rgb`; poi, il pattern si lega ai tre valori `i32` interni. Il pattern del secondo ramo corrisponde anche a una variante di enum `Message::ChangeColor`, ma l'enum interno corrisponde a `Color::Hsv` invece. Possiamo specificare queste condizioni complesse in un'unica espressione `match`, anche se sono coinvolti due enum.

<!-- Old headings. Do not remove or links may break. -->

<a id="destructuring-structs-and-tuples"></a>

#### Struct e tuple {#structs-and-tuples}

Possiamo mescolare, confrontare e annidare i pattern di destrutturazione in modi ancora più complessi. Il seguente esempio mostra una destrutturazione complicata in cui annidiamo struct e tuple dentro una tupla e destrutturiamo tutti i valori primitivi:

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/no-listing-05-destructuring-structs-and-tuples/src/main.rs:here}}
```

Questo codice ci permette di scomporre tipi complessi nelle loro parti componenti in modo da poter usare i valori che ci interessano separatamente.

La destrutturazione con i pattern è un modo comodo per usare pezzi di valori, come il valore da ogni campo in una struct, separatamente l'uno dall'altro.

### Ignorare i valori in un pattern {#ignoring-values-in-a-pattern}

Hai visto che a volte è utile ignorare i valori in un pattern, come nell'ultimo ramo di un `match`, per ottenere un catch-all che non fa effettivamente nulla ma tiene conto di tutti i valori rimanenti possibili. Ci sono alcuni modi per ignorare interi valori o parti di valori in un pattern: usando il pattern `_` (che hai visto), usando il pattern `_` all'interno di un altro pattern, usando un nome che inizia con un trattino basso, o usando `..` per ignorare le parti rimanenti di un valore. Esploriamo come e perché usare ciascuno di questi pattern.

<!-- Old headings. Do not remove or links may break. -->

<a id="ignoring-an-entire-value-with-_"></a>

#### Un intero valore con `_` {#an-entire-value-with-_}

Abbiamo usato il trattino basso come pattern jolly che corrisponderà a qualsiasi valore ma non si legherà al valore. Questo è particolarmente utile come ultimo ramo in un'espressione `match`, ma possiamo anche usarlo in qualsiasi pattern, inclusi i parametri della funzione, come mostrato nella Lista 19-17.

<Listing number="19-17" file-name="src/main.rs" caption="Usare `_` nella firma di una funzione">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-17/src/main.rs}}
```

</Listing>

Questo codice ignorerà completamente il valore `3` passato come primo argomento, e stamperà `This code only uses the y parameter: 4`.

Nella maggior parte dei casi, quando non hai più bisogno di un particolare parametro della funzione, cambieresti la firma in modo che non includa il parametro inutilizzato. Ignorare un parametro della funzione può essere particolarmente utile nei casi in cui, ad esempio, stai implementando un trait quando hai bisogno di una certa firma di tipo ma il corpo della funzione nella tua implementazione non ha bisogno di uno dei parametri. Eviti così di ottenere un avvertimento del compilatore sui parametri della funzione inutilizzati, come accadrebbe se usassi un nome invece.

<!-- Old headings. Do not remove or links may break. -->

<a id="ignoring-parts-of-a-value-with-a-nested-_"></a>

#### Parti di un valore con un `_` annidato {#parts-of-a-value-with-a-nested-_}

Possiamo anche usare `_` all'interno di un altro pattern per ignorare solo una parte di un valore, ad esempio, quando vogliamo testare solo una parte di un valore ma non abbiamo uso per le altre parti nel codice corrispondente che vogliamo eseguire. La Lista 19-18 mostra il codice responsabile della gestione del valore di un'impostazione. I requisiti aziendali sono che l'utente non dovrebbe essere autorizzato a sovrascrivere una personalizzazione esistente di un'impostazione, ma può annullare l'impostazione e darle un valore se è attualmente annullata.

<Listing number="19-18" caption="Usare un trattino basso nei pattern che corrispondono alle varianti `Some` quando non abbiamo bisogno di usare il valore dentro il `Some`">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-18/src/main.rs:here}}
```

</Listing>

Questo codice stamperà `Can't overwrite an existing customized value` e poi `setting is Some(5)`. Nel primo ramo del match, non abbiamo bisogno di corrispondere o usare i valori dentro entrambe le varianti `Some`, ma abbiamo bisogno di testare il caso in cui `setting_value` e `new_setting_value` sono la variante `Some`. In quel caso, stampiamo la ragione per non cambiare `setting_value`, e questo non viene cambiato.

In tutti gli altri casi (se `setting_value` o `new_setting_value` è `None`) espressi dal pattern `_` nel secondo ramo, vogliamo permettere che `setting_value` venga impostato su `new_setting_value`.

Possiamo anche usare i trattini bassi in più punti all'interno di un pattern per ignorare valori particolari. La Lista 19-19 mostra un esempio di ignorare il secondo e il quarto valore in una tupla di cinque elementi.

<Listing number="19-19" caption="Ignorare più parti di una tupla">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-19/src/main.rs:here}}
```

</Listing>

Questo codice stamperà `Some numbers: 2, 8, 32`, e i valori `4` e `16` verranno ignorati.

<!-- Old headings. Do not remove or links may break. -->

<a id="ignoring-an-unused-variable-by-starting-its-name-with-_"></a>

#### Una variabile inutilizzata iniziando il suo nome con `_` {#an-unused-variable-by-starting-its-name-with-_}

Se crei una variabile ma non la usi da nessuna parte, Rust di solito emetterà un avvertimento perché una variabile inutilizzata potrebbe essere un bug. Tuttavia, a volte è utile poter creare una variabile che non userai ancora, ad esempio quando stai facendo un prototipo o stai appena iniziando un progetto. In questa situazione, puoi dire a Rust di non avvisarti sulla variabile inutilizzata iniziando il nome della variabile con un trattino basso. Nella Lista 19-20, creiamo due variabili inutilizzate, ma quando compiliamo questo codice, dovremmo ottenere un avvertimento solo su una di esse.

<Listing number="19-20" file-name="src/main.rs" caption="Iniziare il nome di una variabile con un trattino basso per evitare avvertimenti di variabili inutilizzate">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-20/src/main.rs}}
```

</Listing>

Qui, otteniamo un avvertimento sul non usare la variabile `y`, ma non otteniamo un avvertimento sul non usare `_x`.

Nota che c'è una sottile differenza tra usare solo `_` e usare un nome che inizia con un trattino basso. La sintassi `_x` lega comunque il valore alla variabile, mentre `_` non lega affatto. Per mostrare un caso in cui questa distinzione conta, la Lista 19-21 ci fornirà un errore.

<Listing number="19-21" caption="Una variabile inutilizzata che inizia con un trattino basso lega comunque il valore, il che potrebbe prendere l'ownership del valore.">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-21/src/main.rs:here}}
```

</Listing>

Riceveremo un errore perché il valore `s` sarà comunque spostato in `_s`, il che ci impedisce di usare `s` di nuovo. Tuttavia, usare il trattino basso da solo non si lega mai al valore. La Lista 19-22 compilerà senza errori perché `s` non viene spostato in `_`.

<Listing number="19-22" caption="Usare un trattino basso non lega il valore.">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-22/src/main.rs:here}}
```

</Listing>

Questo codice funziona perfettamente perché non leghiamo mai `s` a nulla; non viene spostato.

<a id="ignoring-remaining-parts-of-a-value-with-"></a>

#### Parti rimanenti di un valore con `..` {#remaining-parts-of-a-value-with-}

Con valori che hanno molte parti, possiamo usare la sintassi `..` per usare parti specifiche e ignorare il resto, evitando la necessità di elencare trattini bassi per ogni valore ignorato. Il pattern `..` ignora qualsiasi parte di un valore che non abbiamo esplicitamente corrisposto nel resto del pattern. Nella Lista 19-23, abbiamo una struct `Point` che contiene una coordinata nello spazio tridimensionale. Nell'espressione `match`, vogliamo operare solo sulla coordinata `x` e ignorare i valori nei campi `y` e `z`.

<Listing number="19-23" caption="Ignorare tutti i campi di una `Point` tranne `x` usando `..`">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-23/src/main.rs:here}}
```

</Listing>

Elenciamo il valore `x` e poi includiamo semplicemente il pattern `..`. Questo è più veloce che dover elencare `y: _` e `z: _`, particolarmente quando lavoriamo con struct che hanno molti campi in situazioni in cui solo uno o due campi sono rilevanti.

La sintassi `..` si espanderà a quanti valori sono necessari. La Lista 19-24 mostra come usare `..` con una tupla.

<Listing number="19-24" file-name="src/main.rs" caption="Corrispondere solo al primo e all'ultimo valore in una tupla e ignorare tutti gli altri valori">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-24/src/main.rs}}
```

</Listing>

In questo codice, il primo e l'ultimo valore sono corrisposti con `first` e `last`. Il `..` corrisponderà e ignorerà tutto nel mezzo.

Tuttavia, usare `..` deve essere non ambiguo. Se non è chiaro quali valori sono destinati alla corrispondenza e quali dovrebbero essere ignorati, Rust ci darà un errore. La Lista 19-25 mostra un esempio di uso ambiguo di `..`, quindi non compilerà.

<Listing number="19-25" file-name="src/main.rs" caption="Un tentativo di usare `..` in modo ambiguo">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-25/src/main.rs}}
```

</Listing>

Quando compiliamo questo esempio, otteniamo questo errore:

```console
{{#include ../listings/ch19-patterns-and-matching/listing-19-25/output.txt}}
```

È impossibile per Rust determinare quanti valori nella tupla ignorare prima di corrispondere un valore con `second` e poi quanti ulteriori valori ignorare successivamente. Questo codice potrebbe significare che vogliamo ignorare `2`, legare `second` a `4`, e poi ignorare `8`, `16` e `32`; oppure che vogliamo ignorare `2` e `4`, legare `second` a `8`, e poi ignorare `16` e `32`; e così via. Il nome della variabile `second` non ha nulla di speciale per Rust, quindi otteniamo un errore del compilatore perché usare `..` in due posti come questo è ambiguo.

<!-- Old headings. Do not remove or links may break. -->

<a id="extra-conditionals-with-match-guards"></a>

### Aggiungere condizioni con le guardie del match {#adding-conditionals-with-match-guards}

Una _guardia del match_ (match guard) è una condizione `if` aggiuntiva, specificata dopo il pattern in un ramo `match`, che deve anche corrispondere affinché quel ramo venga scelto. Le guardie del match sono utili per esprimere idee più complesse di quanto un pattern da solo permetta. Nota, tuttavia, che sono disponibili solo nelle espressioni `match`, non nelle espressioni `if let` o `while let`.

La condizione può usare variabili create nel pattern. La Lista 19-26 mostra un `match` dove il primo ramo ha il pattern `Some(x)` e ha anche una guardia del match di `if x % 2 == 0` (che sarà `true` se il numero è pari).

<Listing number="19-26" caption="Aggiungere una guardia del match a un pattern">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-26/src/main.rs:here}}
```

</Listing>

Questo esempio stamperà `The number 4 is even`. Quando `num` viene confrontato con il pattern nel primo ramo, corrisponde perché `Some(4)` corrisponde a `Some(x)`. Poi, la guardia del match controlla se il resto della divisione di `x` per 2 è uguale a 0, e poiché lo è, il primo ramo viene selezionato.

Se `num` fosse stato `Some(5)` invece, la guardia del match nel primo ramo sarebbe stata `false` perché il resto di 5 diviso per 2 è 1, che non è uguale a 0. Rust andrebbe poi al secondo ramo, che corrisponderebbe perché il secondo ramo non ha una guardia del match e quindi corrisponde a qualsiasi variante `Some`.

Non c'è modo di esprimere la condizione `if x % 2 == 0` all'interno di un pattern, quindi la guardia del match ci dà la possibilità di esprimere questa logica. Lo svantaggio di questa espressività aggiuntiva è che il compilatore non cerca di verificare l'esaurimento quando sono coinvolte espressioni di guardia del match.

Quando abbiamo discusso la Lista 19-11, abbiamo menzionato che potremmo usare le guardie del match per risolvere il nostro problema di oscuramento del pattern. Ricorda che abbiamo creato una nuova variabile all'interno del pattern nell'espressione `match` invece di usare la variabile all'esterno del `match`. Quella nuova variabile significava che non potevamo testare contro il valore della variabile esterna. La Lista 19-27 mostra come possiamo usare una guardia del match per risolvere questo problema.

<Listing number="19-27" file-name="src/main.rs" caption="Usare una guardia del match per testare l'uguaglianza con una variabile esterna">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-27/src/main.rs}}
```

</Listing>

Questo codice ora stamperà `Default case, x = Some(5)`. Il pattern nel secondo ramo del match non introduce una nuova variabile `y` che oscurerebbe la `y` esterna, il che significa che possiamo usare la `y` esterna nella guardia del match. Invece di specificare il pattern come `Some(y)`, che avrebbe oscurato la `y` esterna, specifichiamo `Some(n)`. Questo crea una nuova variabile `n` che non oscura nulla perché non c'è una variabile `n` all'esterno del `match`.

La guardia del match `if n == y` non è un pattern e quindi non introduce nuove variabili. Questa `y` _è_ la `y` esterna piuttosto che una nuova `y` che la oscura, e possiamo cercare un valore che ha lo stesso valore della `y` esterna confrontando `n` con `y`.

Puoi anche usare l'operatore _or_ `|` in una guardia del match per specificare più pattern; la condizione della guardia del match si applicherà a tutti i pattern. La Lista 19-28 mostra la precedenza quando si combina un pattern che usa `|` con una guardia del match. La parte importante di questo esempio è che la guardia del match `if y` si applica a `4`, `5` _e_ `6`, anche se potrebbe sembrare che `if y` si applichi solo a `6`.

<Listing number="19-28" caption="Combinare più pattern con una guardia del match">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-28/src/main.rs:here}}
```

</Listing>

La condizione del match afferma che il ramo corrisponde solo se il valore di `x` è uguale a `4`, `5` o `6` _e_ se `y` è `true`. Quando questo codice viene eseguito, il pattern del primo ramo corrisponde perché `x` è `4`, ma la guardia del match `if y` è `false`, quindi il primo ramo non viene scelto. Il codice passa al secondo ramo, che corrisponde, e questo programma stampa `no`. La ragione è che la condizione `if` si applica all'intero pattern `4 | 5 | 6`, non solo all'ultimo valore `6`. In altre parole, la precedenza di una guardia del match rispetto a un pattern si comporta così:

```text
(4 | 5 | 6) if y => ...
```

invece di così:

```text
4 | 5 | (6 if y) => ...
```

Dopo aver eseguito il codice, il comportamento della precedenza è evidente: se la guardia del match fosse applicata solo all'ultimo valore nell'elenco dei valori specificati usando l'operatore `|`, il ramo avrebbe corrisposto, e il programma avrebbe stampato `yes`.

<!-- Old headings. Do not remove or links may break. -->

<a id="-bindings"></a>

### Usare i binding `@` {#using--bindings}

L'operatore _at_ `@` ci permette di creare una variabile che contiene un valore nello stesso momento in cui testiamo quel valore per una corrispondenza di pattern. Nella Lista 19-29, vogliamo testare che un campo `id` di `Message::Hello` sia nell'intervallo `3..=7`. Vogliamo anche legare il valore alla variabile `id` in modo da poterlo usare nel codice associato al ramo.

<Listing number="19-29" caption="Usare `@` per legare a un valore in un pattern mentre lo si testa anche">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-29/src/main.rs:here}}
```

</Listing>

Questo esempio stamperà `Found an id in range: 5`. Specificando `id @` prima dell'intervallo `3..=7`, catturiamo qualsiasi valore che corrisponda all'intervallo in una variabile chiamata `id` testando anche che il valore corrisponda al pattern dell'intervallo.

Nel secondo ramo, dove abbiamo solo un intervallo specificato nel pattern, il codice associato al ramo non ha una variabile che contiene il valore effettivo del campo `id`. Il valore del campo `id` potrebbe essere stato 10, 11 o 12, ma il codice che va con quel pattern non sa quale sia. Il codice del pattern non è in grado di usare il valore dal campo `id` perché non abbiamo salvato il valore `id` in una variabile.

Nell'ultimo ramo, dove abbiamo specificato una variabile senza un intervallo, abbiamo il valore disponibile per l'uso nel codice del ramo in una variabile chiamata `id`. La ragione è che abbiamo usato la sintassi abbreviata dei campi della struct. Ma non abbiamo applicato alcun test al valore nel campo `id` in questo ramo, come abbiamo fatto con i primi due rami: qualsiasi valore corrisponderebbe a questo pattern.

Usare `@` ci permette di testare un valore e salvarlo in una variabile all'interno di un unico pattern.

{{#quiz ../quizzes/ch18-03-pattern-syntax.toml}}

## Riepilogo {#summary}

I pattern di Rust sono molto utili nel distinguere tra diversi tipi di dati. Quando usati nelle espressioni `match`, Rust assicura che i tuoi pattern coprano ogni possibile valore, altrimenti il tuo programma non compilerà. I pattern nelle istruzioni `let` e nei parametri della funzione rendono quelle costruzioni più utili, permettendo la destrutturazione dei valori in parti più piccole e l'assegnazione di quelle parti alle variabili. Possiamo creare pattern semplici o complessi per adattarsi alle nostre esigenze.

Successivamente, per il penultimo capitolo del libro, esamineremo alcuni aspetti avanzati di una varietà di funzionalità di Rust.
