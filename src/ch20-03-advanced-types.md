## Tipi avanzati {#advanced-types}

Il sistema di tipi di Rust possiede alcune funzionalità che abbiamo menzionato finora ma che non abbiamo ancora approfondito. Inizieremo discutendo in generale dei newtype, esaminando perché sono utili come tipi. Poi passeremo agli alias di tipo, una funzionalità simile ai newtype ma con una semantica leggermente diversa. Discuteremo anche il tipo `!` e i tipi a dimensione dinamica.

<!-- Vecchie intestazioni. Non rimuovere o i link potrebbero rompersi. -->

<a id="using-the-newtype-pattern-for-type-safety-and-abstraction"></a>

### Sicurezza dei tipi e astrazione con il pattern Newtype {#type-safety-and-abstraction-with-the-newtype-pattern}

Questa sezione presuppone che tu abbia letto la sezione precedente [“Implementare trait esterni con il pattern Newtype”][newtype]<!-- ignore -->. Il pattern newtype è utile anche per compiti oltre a quelli discussi finora, inclusi l'imposizione statica che i valori non vengano mai confusi e l'indicazione delle unità di un valore. Hai visto un esempio dell'uso dei newtype per indicare le unità nella Lista 20-16: ricorda che le struct `Millimeters` e `Meters` incapsulavano valori `u32` in un newtype. Se avessimo scritto una funzione con un parametro di tipo `Millimeters`, non saremmo stati in grado di compilare un programma che tentasse accidentalmente di chiamare quella funzione con un valore di tipo `Meters` o un semplice `u32`.

Possiamo anche usare il pattern newtype per astrarre alcuni dettagli di implementazione di un tipo: il nuovo tipo può esporre un'API pubblica diversa dall'API del tipo interno privato.

I newtype possono anche nascondere l'implementazione interna. Ad esempio, potremmo fornire un tipo `People` che incapsula un `HashMap<i32, String>` che memorizza l'ID di una persona associato al suo nome. Il codice che usa `People` interagirebbe solo con l'API pubblica che forniamo, come un metodo per aggiungere una stringa di nome alla collezione `People`; quel codice non avrebbe bisogno di sapere che assegniamo internamente un ID `i32` ai nomi. Il pattern newtype è un modo leggero per ottenere l'incapsulamento per nascondere i dettagli di implementazione, di cui abbiamo parlato nella sezione [“Incapsulamento che nasconde i dettagli di implementazione”][encapsulation-that-hides-implementation-details]<!-- ignore --> nel Capitolo 18.

<!-- Vecchie intestazioni. Non rimuovere o i link potrebbero rompersi. -->

<a id="creating-type-synonyms-with-type-aliases"></a>

### Sinonimi di tipo e alias di tipo {#type-synonyms-and-type-aliases}

Rust fornisce la possibilità di dichiarare un _alias di tipo_ per dare a un tipo esistente un altro nome. Per questo usiamo la parola chiave `type`. Ad esempio, possiamo creare l'alias `Kilometers` per `i32` così:

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-04-kilometers-alias/src/main.rs:here}}
```

Ora l'alias `Kilometers` è un _sinonimo_ per `i32`; a differenza dei tipi `Millimeters` e `Meters` che abbiamo creato nella Lista 20-16, `Kilometers` non è un tipo nuovo e separato. I valori che hanno il tipo `Kilometers` saranno trattati allo stesso modo dei valori di tipo `i32`:

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-04-kilometers-alias/src/main.rs:there}}
```

Poiché `Kilometers` e `i32` sono lo stesso tipo, possiamo sommare valori di entrambi i tipi e possiamo passare valori `Kilometers` a funzioni che accettano parametri `i32`. Tuttavia, usando questo metodo, non otteniamo i benefici del controllo dei tipi che otteniamo dal pattern newtype discusso in precedenza. In altre parole, se confondiamo i valori `Kilometers` e `i32` da qualche parte, il compilatore non ci darà un errore.

Il caso d'uso principale per i sinonimi di tipo è ridurre la ripetizione. Ad esempio, potremmo avere un tipo lungo come questo:

```rust,ignore
Box<dyn Fn() + Send + 'static>
```

Scrivere questo tipo lungo nelle firme delle funzioni e come annotazioni di tipo in tutto il codice può essere noioso e soggetto a errori. Immagina di avere un progetto pieno di codice come quello nella Lista 20-25.

<Listing number="20-25" caption="Usare un tipo lungo in molti posti">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-25/src/main.rs:here}}
```

</Listing>

Un alias di tipo rende questo codice più gestibile riducendo la ripetizione. Nella Lista 20-26, abbiamo introdotto un alias chiamato `Thunk` per il tipo verboso e possiamo sostituire tutti gli usi del tipo con l'alias più corto `Thunk`.

<Listing number="20-26" caption="Introdurre un alias di tipo, `Thunk`, per ridurre la ripetizione">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-26/src/main.rs:here}}
```

</Listing>

Questo codice è molto più facile da leggere e scrivere! Scegliere un nome significativo per un alias di tipo può anche aiutare a comunicare la tua intenzione (_thunk_ è una parola per codice da valutare in un momento successivo, quindi è un nome appropriato per una closure che viene memorizzata).

Gli alias di tipo sono comunemente usati anche con il tipo `Result<T, E>` per ridurre la ripetizione. Considera il modulo `std::io` nella libreria standard. Le operazioni di I/O spesso restituiscono un `Result<T, E>` per gestire le situazioni in cui le operazioni falliscono. Questa libreria ha una struct `std::io::Error` che rappresenta tutti i possibili errori di I/O. Molte delle funzioni in `std::io` restituiranno `Result<T, E>` dove `E` è `std::io::Error`, come queste funzioni nel trait `Write`:

```rust,noplayground
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-05-write-trait/src/lib.rs}}
```

Il `Result<..., Error>` è ripetuto molto. Pertanto, `std::io` ha questa dichiarazione di alias di tipo:

```rust,noplayground
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-06-result-alias/src/lib.rs:here}}
```

Poiché questa dichiarazione è nel modulo `std::io`, possiamo usare l'alias completamente qualificato `std::io::Result<T>`; cioè, un `Result<T, E>` con `E` riempito come `std::io::Error`. Le firme delle funzioni del trait `Write` finiscono per sembrare così:

```rust,noplayground
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-06-result-alias/src/lib.rs:there}}
```

L'alias di tipo aiuta in due modi: rende il codice più facile da scrivere _e_ ci fornisce un'interfaccia coerente in tutto `std::io`. Poiché è un alias, è solo un altro `Result<T, E>`, il che significa che possiamo usare qualsiasi metodo che funziona su `Result<T, E>` con esso, così come sintassi speciale come l'operatore `?`.

### Il tipo Never che non restituisce mai {#the-never-type-that-never-returns}

Rust ha un tipo speciale chiamato `!` che è noto nel gergo della teoria dei tipi come _tipo vuoto_ perché non ha valori. Preferiamo chiamarlo _tipo never_ perché sta al posto del tipo di ritorno quando una funzione non restituirà mai. Ecco un esempio:

```rust,noplayground
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-07-never-type/src/lib.rs:here}}
```

Questo codice si legge come “la funzione `bar` restituisce never”. Le funzioni che restituiscono never sono chiamate _funzioni divergenti_. Non possiamo creare valori del tipo `!`, quindi `bar` non può mai restituire.

Ma a cosa serve un tipo per cui non puoi mai creare valori? Ricorda il codice della Lista 2-5, parte del gioco per indovinare il numero; ne abbiamo riprodotto una parte qui nella Lista 20-27.

<Listing number="20-27" caption="Un `match` con un ramo che termina in `continue`">

```rust,ignore
{{#rustdoc_include ../listings/ch02-guessing-game-tutorial/listing-02-05/src/main.rs:ch19}}
```

</Listing>

A quel tempo, abbiamo saltato alcuni dettagli in questo codice. Nella sezione [“La struttura di controllo `match`”][the-match-control-flow-construct]<!-- ignore --> nel Capitolo 6, abbiamo discusso che i rami di `match` devono tutti restituire lo stesso tipo. Quindi, ad esempio, il seguente codice non funziona:

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-08-match-arms-different-types/src/main.rs:here}}
```

Il tipo di `guess` in questo codice dovrebbe essere un intero _e_ una stringa, e Rust richiede che `guess` abbia solo un tipo. Quindi, cosa restituisce `continue`? Come ci è stato permesso di restituire un `u32` da un ramo e avere un altro ramo che termina con `continue` nella Lista 20-27?

Come potresti aver intuito, `continue` ha un valore `!`. Cioè, quando Rust calcola il tipo di `guess`, guarda entrambi i rami del match, il primo con un valore `u32` e il secondo con un valore `!`. Poiché `!` non può mai avere un valore, Rust decide che il tipo di `guess` è `u32`.

Il modo formale di descrivere questo comportamento è che le espressioni di tipo `!` possono essere coerite in qualsiasi altro tipo. Ci è permesso terminare questo ramo `match` con `continue` perché `continue` non restituisce un valore; invece, sposta il controllo all'inizio del ciclo, quindi nel caso `Err`, non assegniamo mai un valore a `guess`.

Il tipo never è utile anche con la macro `panic!`. Ricorda la funzione `unwrap` che chiamiamo sui valori `Option<T>` per produrre un valore o andare in panico con questa definizione:

```rust,ignore
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-09-unwrap-definition/src/lib.rs:here}}
```

In questo codice, succede la stessa cosa che nel `match` della Lista 20-27: Rust vede che `val` ha il tipo `T` e `panic!` ha il tipo `!`, quindi il risultato dell'intera espressione `match` è `T`. Questo codice funziona perché `panic!` non produce un valore; termina il programma. Nel caso `None`, non staremo restituendo un valore da `unwrap`, quindi questo codice è valido.

Un'ultima espressione che ha il tipo `!` è un loop:

```rust,ignore
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-10-loop-returns-never/src/main.rs:here}}
```

Qui, il loop non finisce mai, quindi `!` è il valore dell'espressione. Tuttavia, questo non sarebbe vero se includessimo un `break`, perché il loop terminerebbe quando arrivasse al `break`.

### Tipi a dimensione dinamica e il trait `Sized` {#dynamically-sized-types-and-the-sized-trait}

Rust deve conoscere alcuni dettagli sui suoi tipi, come quanto spazio allocare per un valore di un particolare tipo. Questo lascia un angolo del suo sistema di tipi un po' confuso all'inizio: il concetto di _tipi a dimensione dinamica_. A volte indicati come _DST_ o _tipi non dimensionati_, questi tipi ci permettono di scrivere codice usando valori la cui dimensione possiamo conoscere solo a runtime.

Analizziamo i dettagli di un tipo a dimensione dinamica chiamato `str`, che abbiamo usato per tutto il libro. Esatto, non `&str`, ma `str` da solo, è un DST. In molti casi, come quando si memorizza il testo inserito da un utente, non possiamo sapere quanto è lunga la stringa fino al runtime. Questo significa che non possiamo creare una variabile di tipo `str`, né possiamo accettare un argomento di tipo `str`. Considera il seguente codice, che non funziona:

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-11-cant-create-str/src/main.rs:here}}
```

Rust deve sapere quanta memoria allocare per qualsiasi valore di un particolare tipo, e tutti i valori di un tipo devono usare la stessa quantità di memoria. Se Rust ci permettesse di scrivere questo codice, questi due valori `str` dovrebbero occupare la stessa quantità di spazio. Ma hanno lunghezze diverse: `s1` ha bisogno di 12 byte di archiviazione e `s2` ne ha bisogno di 15. Ecco perché non è possibile creare una variabile che contiene un tipo a dimensione dinamica.

Quindi, cosa facciamo? In questo caso, conosci già la risposta: rendiamo il tipo di `s1` e `s2` una slice di stringa (`&str`) piuttosto che `str`. Ricorda dalla sezione [“Slice di stringa”][string-slices]<!-- ignore --> nel Capitolo 4 che la struttura dati slice memorizza solo la posizione iniziale e la lunghezza della slice. Quindi, sebbene `&T` sia un singolo valore che memorizza l'indirizzo di memoria dove si trova `T`, una slice di stringa è _due_ valori: l'indirizzo del `str` e la sua lunghezza. Come tale, possiamo conoscere la dimensione di un valore slice di stringa al momento della compilazione: è il doppio della lunghezza di un `usize`. Cioè, conosciamo sempre la dimensione di una slice di stringa, indipendentemente da quanto sia lunga la stringa a cui si riferisce. In generale, questo è il modo in cui i tipi a dimensione dinamica sono usati in Rust: hanno un bit extra di metadati che memorizza la dimensione delle informazioni dinamiche. La regola d'oro dei tipi a dimensione dinamica è che dobbiamo sempre mettere i valori dei tipi a dimensione dinamica dietro un puntatore di qualche tipo.

Possiamo combinare `str` con tutti i tipi di puntatori: ad esempio, `Box<str>` o `Rc<str>`. In effetti, hai già visto questo prima ma con un diverso tipo a dimensione dinamica: i trait. Ogni trait è un tipo a dimensione dinamica a cui possiamo riferirci usando il nome del trait. Nella sezione [“Usare gli oggetti trait per astrarre sul comportamento condiviso”][using-trait-objects-to-abstract-over-shared-behavior]<!-- ignore --> nel Capitolo 18, abbiamo menzionato che per usare i trait come oggetti trait, dobbiamo metterli dietro un puntatore, come `&dyn Trait` o `Box<dyn
Trait>` (`Rc<dyn Trait>` funzionerebbe anche).

Per lavorare con i DST, Rust fornisce il trait `Sized` per determinare se la dimensione di un tipo è nota al momento della compilazione. Questo trait è implementato automaticamente per tutto ciò la cui dimensione è nota al momento della compilazione. Inoltre, Rust aggiunge implicitamente un vincolo su `Sized` a ogni funzione generica. Cioè, una definizione di funzione generica come questa:

```rust,ignore
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-12-generic-fn-definition/src/lib.rs}}
```

è in realtà trattata come se avessimo scritto questa:

```rust,ignore
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-13-generic-implicit-sized-bound/src/lib.rs}}
```

Per impostazione predefinita, le funzioni generiche funzioneranno solo su tipi che hanno una dimensione nota al momento della compilazione. Tuttavia, puoi usare la seguente sintassi speciale per rilassare questa restrizione:

```rust,ignore
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-14-generic-maybe-sized/src/lib.rs}}
```

Un vincolo di trait su `?Sized` significa “`T` può essere o meno `Sized`”, e questa notazione sovrascrive il default che i tipi generici devono avere una dimensione nota al momento della compilazione. La sintassi `?Trait` con questo significato è disponibile solo per `Sized`, non per qualsiasi altro trait.

Nota anche che abbiamo cambiato il tipo del parametro `t` da `T` a `&T`. Poiché il tipo potrebbe non essere `Sized`, dobbiamo usarlo dietro un qualche tipo di puntatore. In questo caso, abbiamo scelto un riferimento.

Successivamente, parleremo di funzioni e closure!

{{#quiz ../quizzes/ch19-04-advanced-types.toml}}

[encapsulation-that-hides-implementation-details]: ch18-01-what-is-oo.html#encapsulation-that-hides-implementation-details
[string-slices]: ch04-04-slices.html#string-slices
[the-match-control-flow-construct]: ch06-02-match.html#the-match-control-flow-construct
[using-trait-objects-to-abstract-over-shared-behavior]: ch18-02-trait-objects.html#using-trait-objects-to-abstract-over-shared-behavior
[newtype]: ch20-02-advanced-traits.html#implementing-external-traits-with-the-newtype-pattern
