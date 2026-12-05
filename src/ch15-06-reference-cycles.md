## I cicli di riferimenti possono causare perdite di memoria {#reference-cycles-can-leak-memory}

Le garanzie di sicurezza della memoria di Rust rendono difficile, ma non impossibile, creare accidentalmente memoria che non viene mai liberata (nota come _memory leak_). Prevenire completamente le perdite di memoria non è una delle garanzie di Rust, il che significa che le perdite di memoria sono sicure per la memoria in Rust. Possiamo vedere che Rust consente le perdite di memoria utilizzando `Rc<T>` e `RefCell<T>`: è possibile creare riferimenti in cui gli elementi si riferiscono l'uno all'altro in un ciclo. Questo crea perdite di memoria perché il conteggio dei riferimenti di ogni elemento nel ciclo non raggiungerà mai 0 e i valori non verranno mai eliminati.

### Creare un ciclo di riferimenti {#creating-a-reference-cycle}

Diamo un'occhiata a come potrebbe verificarsi un ciclo di riferimenti e come prevenirlo, partendo dalla definizione dell'enum `List` e di un metodo `tail` nel Listato 15-25.

<Listing number="15-25" file-name="src/main.rs" caption="A cons list definition that holds a `RefCell<T>` in modo da poter modificare ciò a cui fa riferimento una variante `Cons`">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-25/src/main.rs:here}}
```

</Listing>

Stiamo usando un'altra variante della definizione di `List` del Listato 15-5. Il secondo elemento nella variante `Cons` è ora `RefCell<Rc<List>>`, il che significa che invece di avere la possibilità di modificare il valore `i32` come abbiamo fatto nel Listato 15-24, vogliamo modificare il valore `List` a cui punta una variante `Cons`. Stiamo anche aggiungendo un metodo `tail` per renderci comodo accedere al secondo elemento se abbiamo una variante `Cons`.

Nel Listato 15-26, stiamo aggiungendo una funzione `main` che utilizza le definizioni del Listato 15-25. Questo codice crea una lista in `a` e una lista in `b` che punta alla lista in `a`. Quindi, modifica la lista in `a` per farla puntare a `b`, creando un ciclo di riferimenti. Ci sono istruzioni `println!` lungo il percorso per mostrare quali sono i conteggi dei riferimenti in vari punti di questo processo.

<Listing number="15-26" file-name="src/main.rs" caption="Creare un ciclo di riferimenti di due valori `List` che si puntano a vicenda">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-26/src/main.rs:here}}
```

</Listing>

Creiamo un'istanza `Rc<List>` che contiene un valore `List` nella variabile `a` con una lista iniziale di `5, Nil`. Quindi creiamo un'istanza `Rc<List>` che contiene un altro valore `List` nella variabile `b` che contiene il valore `10` e punta alla lista in `a`.

Modifichiamo `a` in modo che punti a `b` invece che a `Nil`, creando un ciclo. Lo facciamo usando il metodo `tail` per ottenere un riferimento al `RefCell<Rc<List>>` in `a`, che mettiamo nella variabile `link`. Quindi, usiamo il metodo `borrow_mut` sul `RefCell<Rc<List>>` per cambiare il valore interno da un `Rc<List>` che contiene un valore `Nil` all'`Rc<List>` in `b`.

Quando eseguiamo questo codice, mantenendo l'ultima `println!` commentata per il momento, otterremo questo output:

```console
{{#include ../listings/ch15-smart-pointers/listing-15-26/output.txt}}
```

Il conteggio dei riferimenti delle istanze `Rc<List>` sia in `a` che in `b` è 2 dopo aver cambiato la lista in `a` per farla puntare a `b`. Alla fine di `main`, Rust elimina la variabile `b`, il che diminuisce il conteggio dei riferimenti dell'istanza `Rc<List>` di `b` da 2 a 1. La memoria che `Rc<List>` ha sull'heap non verrà eliminata a questo punto perché il suo conteggio dei riferimenti è 1, non 0. Quindi, Rust elimina `a`, il che diminuisce anche il conteggio dei riferimenti dell'istanza `Rc<List>` di `a` da 2 a 1. Anche la memoria di questa istanza non può essere eliminata, perché l'altra istanza `Rc<List>` fa ancora riferimento ad essa. La memoria allocata per la lista rimarrà non raccolta per sempre. Per visualizzare questo ciclo di riferimenti, abbiamo creato il diagramma nella Figura 15-4.

<img alt="Un rettangolo etichettato 'a' che punta a un rettangolo contenente l'intero 5. Un rettangolo etichettato 'b' che punta a un rettangolo contenente l'intero 10. Il rettangolo contenente 5 punta al rettangolo contenente 10, e il rettangolo contenente 10 punta di nuovo al rettangolo contenente 5, creando un ciclo." src="img/trpl15-04.svg" class="center" />

<span class="caption">Figura 15-4: Un ciclo di riferimenti delle liste `a` e `b` che si puntano a vicenda</span>

Se si rimuove il commento dall'ultima `println!` e si esegue il programma, Rust cercherà di stampare questo ciclo con `a` che punta a `b` che punta ad `a` e così via fino a quando non sovraccaricherà lo stack.

Rispetto a un programma del mondo reale, le conseguenze della creazione di un ciclo di riferimenti in questo esempio non sono molto gravi: subito dopo aver creato il ciclo di riferimenti, il programma termina. Tuttavia, se un programma più complesso avesse allocato molta memoria in un ciclo e l'avesse mantenuta per molto tempo, il programma utilizzerebbe più memoria del necessario e potrebbe sopraffare il sistema, esaurendo la memoria disponibile.

Creare cicli di riferimenti non è facile, ma non è nemmeno impossibile. Se si hanno valori `RefCell<T>` che contengono valori `Rc<T>` o combinazioni nidificate simili di tipi con mutabilità interna e conteggio dei riferimenti, è necessario assicurarsi di non creare cicli; non ci si può affidare a Rust per individuarli. La creazione di un ciclo di riferimenti sarebbe un bug logico nel proprio programma che si dovrebbe minimizzare utilizzando test automatizzati, revisioni del codice e altre pratiche di sviluppo software.

Un'altra soluzione per evitare i cicli di riferimenti è riorganizzare le proprie strutture dati in modo che alcuni riferimenti esprimano l'ownership e altri no. Di conseguenza, si possono avere cicli composti da alcune relazioni di ownership e alcune relazioni di non-ownership, e solo le relazioni di ownership influenzano se un valore può essere eliminato o meno. Nel Listato 15-25, vogliamo sempre che le varianti `Cons` possiedano la loro lista, quindi riorganizzare la struttura dati non è possibile. Diamo un'occhiata a un esempio utilizzando grafi composti da nodi genitore e nodi figlio per vedere quando le relazioni di non-ownership sono un modo appropriato per prevenire i cicli di riferimenti.

<!-- Old headings. Do not remove or links may break. -->

<a id="preventing-reference-cycles-turning-an-rct-into-a-weakt"></a>

### Prevenire i cicli di riferimenti usando `Weak<T>` {#preventing-reference-cycles-using-weakt}

Finora, abbiamo dimostrato che chiamare `Rc::clone` aumenta il `strong_count` di un'istanza `Rc<T>`, e un'istanza `Rc<T>` viene pulita solo se il suo `strong_count` è 0. È possibile creare anche un riferimento debole al valore all'interno di un'istanza `Rc<T>` chiamando `Rc::downgrade` e passando un riferimento all'`Rc<T>`. I *riferimenti forti* sono il modo in cui si può condividere l'ownership di un'istanza `Rc<T>`. I *riferimenti deboli* non esprimono una relazione di ownership e il loro conteggio non influenza quando un'istanza `Rc<T>` viene pulita. Non causeranno un ciclo di riferimenti, perché qualsiasi ciclo che coinvolge alcuni riferimenti deboli verrà interrotto una volta che il conteggio dei riferimenti forti dei valori coinvolti è 0.

Quando si chiama `Rc::downgrade`, si ottiene un puntatore intelligente di tipo `Weak<T>`. Invece di aumentare il `strong_count` nell'istanza `Rc<T>` di 1, chiamare `Rc::downgrade` aumenta il `weak_count` di 1. Il tipo `Rc<T>` usa `weak_count` per tenere traccia di quanti riferimenti `Weak<T>` esistono, simile a `strong_count`. La differenza è che il `weak_count` non deve essere 0 affinché l'istanza `Rc<T>` venga pulita.

Poiché il valore a cui `Weak<T>` fa riferimento potrebbe essere stato eliminato, per fare qualsiasi cosa con il valore a cui un `Weak<T>` sta puntando, si deve assicurarsi che il valore esista ancora. Si fa ciò chiamando il metodo `upgrade` su un'istanza `Weak<T>`, che restituirà un `Option<Rc<T>>`. Si otterrà un risultato `Some` se il valore `Rc<T>` non è stato ancora eliminato e un risultato `None` se il valore `Rc<T>` è stato eliminato. Poiché `upgrade` restituisce un `Option<Rc<T>>`, Rust si assicurerà che i casi `Some` e `None` siano gestiti, e non ci sarà un puntatore non valido.

Come esempio, invece di usare una lista i cui elementi conoscono solo l'elemento successivo, creeremo un albero i cui elementi conoscono i loro elementi figli _e_ i loro elementi genitore.

<!-- Old headings. Do not remove or links may break. -->

<a id="creating-a-tree-data-structure-a-node-with-child-nodes"></a>

#### Creare una struttura dati ad albero {#creating-a-tree-data-structure}

Per iniziare, costruiremo un albero con nodi che conoscono i loro nodi figli. Creeremo una struct chiamata `Node` che contiene il proprio valore `i32` così come i riferimenti ai suoi valori `Node` figli:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-27/src/main.rs:here}}
```

Vogliamo che un `Node` possieda i suoi figli, e vogliamo condividere quell'ownership con le variabili in modo da poter accedere a ogni `Node` nell'albero direttamente. Per fare ciò, definiamo gli elementi `Vec<T>` come valori di tipo `Rc<Node>`. Vogliamo anche modificare quali nodi sono figli di un altro nodo, quindi abbiamo un `RefCell<T>` in `children` attorno al `Vec<Rc<Node>>`.

Successivamente, useremo la nostra definizione di struct e creeremo un'istanza `Node` chiamata `leaf` con il valore `3` e senza figli, e un'altra istanza chiamata `branch` con il valore `5` e `leaf` come uno dei suoi figli, come mostrato nel Listato 15-27.

<Listing number="15-27" file-name="src/main.rs" caption="Creare un nodo `leaf` senza figli e un nodo `branch` con `leaf` come uno dei suoi figli">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-27/src/main.rs:there}}
```

</Listing>

Cloniamo l'`Rc<Node>` in `leaf` e lo memorizziamo in `branch`, il che significa che il `Node` in `leaf` ha ora due proprietari: `leaf` e `branch`. Possiamo passare da `branch` a `leaf` attraverso `branch.children`, ma non c'è modo di passare da `leaf` a `branch`. Il motivo è che `leaf` non ha un riferimento a `branch` e non sa che sono correlati. Vogliamo che `leaf` sappia che `branch` è il suo genitore. Lo faremo dopo.

#### Aggiungere un riferimento da un figlio al suo genitore {#adding-a-reference-from-a-child-to-its-parent}

Per rendere il nodo figlio consapevole del suo genitore, dobbiamo aggiungere un campo `parent` alla nostra definizione di struct `Node`. Il problema sta nel decidere quale dovrebbe essere il tipo di `parent`. Sappiamo che non può contenere un `Rc<T>`, perché ciò creerebbe un ciclo di riferimenti con `leaf.parent` che punta a `branch` e `branch.children` che punta a `leaf`, il che causerebbe che i loro valori `strong_count` non siano mai 0.

Pensando alle relazioni in un altro modo, un nodo genitore dovrebbe possedere i suoi figli: se un nodo genitore viene eliminato, i suoi nodi figli dovrebbero essere eliminati anche loro. Tuttavia, un figlio non dovrebbe possedere il suo genitore: se eliminiamo un nodo figlio, il genitore dovrebbe ancora esistere. Questo è un caso per i riferimenti deboli!

Quindi, invece di `Rc<T>`, faremo in modo che il tipo di `parent` usi `Weak<T>`, specificamente un `RefCell<Weak<Node>>`. Ora la nostra definizione di struct `Node` assomiglia a questa:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-28/src/main.rs:here}}
```

Un nodo sarà in grado di riferirsi al suo nodo genitore ma non ne possiede il genitore. Nel Listato 15-28, aggiorniamo `main` per usare questa nuova definizione in modo che il nodo `leaf` abbia un modo per riferirsi al suo genitore, `branch`.

<Listing number="15-28" file-name="src/main.rs" caption="Un nodo `leaf` con un riferimento debole al suo nodo genitore, `branch`">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-28/src/main.rs:there}}
```

</Listing>

La creazione del nodo `leaf` è simile al Listato 15-27 con l'eccezione del campo `parent`: `leaf` inizia senza un genitore, quindi creiamo una nuova istanza di riferimento `Weak<Node>` vuota.

A questo punto, quando proviamo a ottenere un riferimento al genitore di `leaf` usando il metodo `upgrade`, otteniamo un valore `None`. Lo vediamo nell'output della prima istruzione `println!`:

```text
leaf parent = None
```

Quando creiamo il nodo `branch`, avrà anche un nuovo riferimento `Weak<Node>` nel campo `parent` perché `branch` non ha un nodo genitore. Abbiamo ancora `leaf` come uno dei figli di `branch`. Una volta che abbiamo l'istanza `Node` in `branch`, possiamo modificare `leaf` per dargli un riferimento `Weak<Node>` al suo genitore. Usiamo il metodo `borrow_mut` sul `RefCell<Weak<Node>>` nel campo `parent` di `leaf`, e poi usiamo la funzione `Rc::downgrade` per creare un riferimento `Weak<Node>` a `branch` dall'`Rc<Node>` in `branch`.

Quando stampiamo di nuovo il genitore di `leaf`, questa volta otterremo una variante `Some` che contiene `branch`: ora `leaf` può accedere al suo genitore! Quando stampiamo `leaf`, evitiamo anche il ciclo che alla fine è terminato con un overflow dello stack come avevamo nel Listato 15-26; i riferimenti `Weak<Node>` sono stampati come `(Weak)`:

```text
leaf parent = Some(Node { value: 5, parent: RefCell { value: (Weak) },
children: RefCell { value: [Node { value: 3, parent: RefCell { value: (Weak) },
children: RefCell { value: [] } }] } })
```

La mancanza di output infinito indica che questo codice non ha creato un ciclo di riferimenti. Possiamo anche capirlo guardando i valori che otteniamo chiamando `Rc::strong_count` e `Rc::weak_count`.

#### Visualizzare le modifiche a `strong_count` e `weak_count` {#visualizing-changes-to-strong_count-and-weak_count}

Diamo un'occhiata a come i valori `strong_count` e `weak_count` delle istanze `Rc<Node>` cambiano creando un nuovo ambito (scope) interno e spostando la creazione di `branch` in quell'ambito. Facendo così, possiamo vedere cosa succede quando `branch` viene creato e poi eliminato quando esce dall'ambito. Le modifiche sono mostrate nel Listato 15-29.

<Listing number="15-29" file-name="src/main.rs" caption="Creare `branch` in un ambito interno ed esaminare i conteggi dei riferimenti forti e deboli">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-29/src/main.rs:here}}
```

</Listing>

Dopo che `leaf` è stato creato, il suo `Rc<Node>` ha un conteggio forte di 1 e un conteggio debole di 0. Nell'ambito interno, creiamo `branch` e lo associamo a `leaf`, a quel punto quando stampiamo i conteggi, l'`Rc<Node>` in `branch` avrà un conteggio forte di 1 e un conteggio debole di 1 (per `leaf.parent` che punta a `branch` con un `Weak<Node>`). Quando stampiamo i conteggi in `leaf`, vedremo che avrà un conteggio forte di 2 perché `branch` ha ora un clone dell'`Rc<Node>` di `leaf` memorizzato in `branch.children` ma avrà ancora un conteggio debole di 0.

Quando l'ambito interno termina, `branch` esce dall'ambito e il conteggio forte dell'`Rc<Node>` diminuisce a 0, quindi il suo `Node` viene eliminato. Il conteggio debole di 1 da `leaf.parent` non ha alcuna influenza sul fatto che il `Node` venga eliminato o meno, quindi non otteniamo alcuna perdita di memoria!

Se proviamo ad accedere al genitore di `leaf` dopo la fine dell'ambito, otterremo di nuovo `None`. Alla fine del programma, l'`Rc<Node>` in `leaf` ha un conteggio forte di 1 e un conteggio debole di 0 perché la variabile `leaf` è ora di nuovo l'unico riferimento all'`Rc<Node>`.

Tutta la logica che gestisce i conteggi e l'eliminazione dei valori è integrata in `Rc<T>` e `Weak<T>` e nelle loro implementazioni del trait `Drop`. Specificando che la relazione da un figlio al suo genitore dovrebbe essere un riferimento `Weak<T>` nella definizione di `Node`, si è in grado di avere nodi genitore che puntano a nodi figlio e viceversa senza creare un ciclo di riferimenti e perdite di memoria.

## Riepilogo {#summary}

Questo capitolo ha trattato come utilizzare i puntatori intelligenti per fare diverse garanzie e compromessi rispetto a quelli che Rust fa per impostazione predefinita con i riferimenti regolari. Il tipo `Box<T>` ha una dimensione nota e punta ai dati allocati sull'heap. Il tipo `Rc<T>` tiene traccia del numero di riferimenti ai dati sull'heap in modo che i dati possano avere più proprietari. Il tipo `RefCell<T>` con la sua mutabilità interna ci dà un tipo che possiamo usare quando abbiamo bisogno di un tipo immutabile ma dobbiamo cambiare un valore interno di quel tipo; applica anche le regole del prestito (borrowing) a runtime invece che a tempo di compilazione.

Sono stati discussi anche i trait `Deref` e `Drop`, che abilitano gran parte della funzionalità dei puntatori intelligenti. Abbiamo esplorato i cicli di riferimenti che possono causare perdite di memoria e come prevenirli usando `Weak<T>`.

Se questo capitolo ha stuzzicato il tuo interesse e vuoi implementare i tuoi puntatori intelligenti, dai un'occhiata a [“The Rustonomicon”][nomicon] per ulteriori informazioni utili.

Successivamente, parleremo della concorrenza in Rust. Imparerai anche alcuni nuovi puntatori intelligenti.

{{#quiz ../quizzes/ch15-06-reference-cycles.toml}}

[nomicon]: https://doc.rust-lang.org/nomicon/index.html
