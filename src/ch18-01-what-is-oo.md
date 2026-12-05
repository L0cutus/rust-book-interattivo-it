## Caratteristiche dei linguaggi orientati agli oggetti {#characteristics-of-object-oriented-languages}

Nella comunità della programmazione non esiste un consenso su quali funzionalità un linguaggio debba avere per essere considerato orientato agli oggetti. Rust è influenzato da molti paradigmi di programmazione, tra cui l'OOP; ad esempio, nel Capitolo 13 abbiamo esplorato le funzionalità derivate dalla programmazione funzionale. Si può sostenere che i linguaggi OOP condividano alcune caratteristiche comuni, ovvero oggetti, incapsulamento ed ereditarietà. Vediamo cosa significa ciascuna di queste caratteristiche e se Rust le supporta.

### Gli oggetti contengono dati e comportamento {#objects-contain-data-and-behavior}

Il libro _Design Patterns: Elements of Reusable Object-Oriented Software_ di Erich Gamma, Richard Helm, Ralph Johnson e John Vlissides (Addison-Wesley, 1994), comunemente noto come il libro dei _Gang of Four_, è un catalogo di pattern di progettazione orientati agli oggetti. Esso definisce l'OOP in questo modo:

> I programmi orientati agli oggetti sono composti da oggetti. Un **oggetto** incapsula sia i dati sia le procedure che operano su quei dati. Le procedure sono tipicamente chiamate **metodi** o **operazioni**.

Utilizzando questa definizione, Rust è orientato agli oggetti: gli struct e gli enum hanno dati, e i blocchi `impl` forniscono metodi sugli struct e sugli enum. Sebbene gli struct e gli enum con metodi non vengano _chiamati_ oggetti, forniscono la stessa funzionalità, secondo la definizione di oggetto dei Gang of Four.

### Incapsulamento che nasconde i dettagli di implementazione {#encapsulation-that-hides-implementation-details}

Un altro aspetto comunemente associato all'OOP è l'idea di _incapsulamento_, che significa che i dettagli di implementazione di un oggetto non sono accessibili al codice che utilizza quell'oggetto. Pertanto, l'unico modo per interagire con un oggetto è attraverso la sua API pubblica; il codice che utilizza l'oggetto non dovrebbe essere in grado di accedere agli interni dell'oggetto e modificare direttamente i dati o il comportamento. Ciò consente al programmatore di modificare e refactorizzare gli interni di un oggetto senza dover modificare il codice che utilizza l'oggetto.

Abbiamo discusso come controllare l'incapsulamento nel Capitolo 7: possiamo usare la parola chiave `pub` per decidere quali moduli, tipi, funzioni e metodi nel nostro codice dovrebbero essere pubblici, e per impostazione predefinita tutto il resto è privato. Ad esempio, possiamo definire uno struct `AveragedCollection` che ha un campo contenente un vettore di valori `i32`. Lo struct può anche avere un campo che contiene la media dei valori nel vettore, il che significa che la media non deve essere calcolata su richiesta ogni volta che qualcuno ne ha bisogno. In altre parole, `AveragedCollection` memorizzerà nella cache la media calcolata per noi. La Listing 18-1 contiene la definizione dello struct `AveragedCollection`.

<Listing number="18-1" file-name="src/lib.rs" caption="Uno struct `AveragedCollection` che mantiene una lista di interi e la media degli elementi nella collezione">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-01/src/lib.rs}}
```

</Listing>

Lo struct è marcato `pub` in modo che altro codice possa usarlo, ma i campi all'interno dello struct rimangono privati. Questo è importante in questo caso perché vogliamo assicurarci che ogni volta che un valore viene aggiunto o rimosso dalla lista, anche la media venga aggiornata. Facciamo ciò implementando i metodi `add`, `remove` e `average` sullo struct, come mostrato nella Listing 18-2.

<Listing number="18-2" file-name="src/lib.rs" caption="Implementazioni dei metodi pubblici `add`, `remove` e `average` su `AveragedCollection`">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-02/src/lib.rs:here}}
```

</Listing>

I metodi pubblici `add`, `remove` e `average` sono gli unici modi per accedere o modificare i dati in un'istanza di `AveragedCollection`. Quando un elemento viene aggiunto a `list` usando il metodo `add` o rimosso usando il metodo `remove`, le implementazioni di ciascuno chiamano il metodo privato `update_average` che gestisce anche l'aggiornamento del campo `average`.

Lasciamo i campi `list` e `average` privati in modo che non ci sia modo per il codice esterno di aggiungere o rimuovere elementi dal campo `list` direttamente; altrimenti, il campo `average` potrebbe diventare non sincronizzato quando la `list` cambia. Il metodo `average` restituisce il valore nel campo `average`, consentendo al codice esterno di leggere la `average` ma non di modificarla.

Poiché abbiamo incapsulato i dettagli di implementazione dello struct `AveragedCollection`, possiamo facilmente cambiare aspetti, come la struttura dei dati, in futuro. Ad esempio, potremmo usare un `HashSet<i32>` invece di un `Vec<i32>` per il campo `list`. Finché le firme dei metodi pubblici `add`, `remove` e `average` rimangono le stesse, il codice che usa `AveragedCollection` non avrebbe bisogno di cambiare. Se rendessimo `list` pubblico invece, questo non sarebbe necessariamente il caso: `HashSet<i32>` e `Vec<i32>` hanno metodi diversi per aggiungere e rimuovere elementi, quindi il codice esterno probabilmente dovrebbe cambiare se stesse modificando `list` direttamente.

Se l'incapsulamento è un aspetto richiesto affinché un linguaggio sia considerato orientato agli oggetti, allora Rust soddisfa questo requisito. L'opzione di usare o meno `pub` per diverse parti del codice consente l'incapsulamento dei dettagli di implementazione.

### Ereditarietà come sistema di tipi e come condivisione del codice {#inheritance-as-a-type-system-and-as-code-sharing}

L'_ereditarietà_ è un meccanismo mediante il quale un oggetto può ereditare elementi dalla definizione di un altro oggetto, acquisendo così i dati e il comportamento dell'oggetto genitore senza che tu debba definirli di nuovo.

Se un linguaggio deve avere l'ereditarietà per essere orientato agli oggetti, allora Rust non è tale linguaggio. Non c'è modo di definire uno struct che erediti i campi e le implementazioni dei metodi dello struct genitore senza usare una macro.

Tuttavia, se sei abituato ad avere l'ereditarietà nel tuo toolbox di programmazione, puoi usare altre soluzioni in Rust, a seconda del motivo per cui ti sei rivolto all'ereditarietà in primo luogo.

Sceglieresti l'ereditarietà per due motivi principali. Uno è per il riutilizzo del codice: puoi implementare un particolare comportamento per un tipo, e l'ereditarietà ti consente di riutilizzare quell'implementazione per un tipo diverso. Puoi farlo in modo limitato nel codice Rust usando le implementazioni di default dei metodi dei trait, che hai visto nella Listing 10-14 quando abbiamo aggiunto un'implementazione di default del metodo `summarize` sul trait `Summary`. Qualsiasi tipo che implementa il trait `Summary` avrebbe il metodo `summarize` disponibile su di esso senza ulteriore codice. Questo è simile a una classe genitore che ha un'implementazione di un metodo e una classe figlia che eredita ha anche l'implementazione del metodo. Possiamo anche sovrascrivere l'implementazione di default del metodo `summarize` quando implementiamo il trait `Summary`, il che è simile a una classe figlia che sovrascrive l'implementazione di un metodo ereditato da una classe genitore.

L'altro motivo per usare l'ereditarietà riguarda il sistema di tipi: per consentire a un tipo figlio di essere usato negli stessi posti del tipo genitore. Questo è anche chiamato _polimorfismo_, che significa che puoi sostituire più oggetti l'uno con l'altro a runtime se condividono certe caratteristiche.

> ### Polimorfismo {#polymorphism}
>
> Per molte persone, il polimorfismo è sinonimo di ereditarietà. Ma è in realtà un concetto più generale che si riferisce al codice che può funzionare con dati di più tipi. Per l'ereditarietà, quei tipi sono generalmente sottoclassi.
>
> Rust invece usa i generics per astrarsi su diversi possibili tipi e i vincoli dei trait per imporre vincoli su ciò che quei tipi devono fornire. Questo è talvolta chiamato _polimorfismo parametrico vincolato_.

Rust ha scelto un diverso insieme di compromessi non offrendo l'ereditarietà. L'ereditarietà è spesso a rischio di condividere più codice del necessario. Le sottoclassi non dovrebbero sempre condividere tutte le caratteristiche della loro classe genitore, ma lo faranno con l'ereditarietà. Questo può rendere il design di un programma meno flessibile. Introduce anche la possibilità di chiamare metodi sulle sottoclassi che non hanno senso o che causano errori perché i metodi non si applicano alla sottoclasse. Inoltre, alcuni linguaggi permetteranno solo l'_ereditarietà singola_ (il che significa che una sottoclasse può ereditare solo da una classe), limitando ulteriormente la flessibilità del design di un programma.

Per queste ragioni, Rust adotta l'approccio diverso di usare gli oggetti trait invece dell'ereditarietà per ottenere il polimorfismo a runtime. Vediamo come funzionano gli oggetti trait.

{{#quiz ../quizzes/ch17-01-what-is-oo.toml}}
