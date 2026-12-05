## Usare `Box<T>` per puntare ai dati sull'heap {#using-boxt-to-point-to-data-on-the-heap}

Il puntatore intelligente più semplice è la box, il cui tipo è scritto come
`Box<T>`. Le _box_ ti permettono di memorizzare i dati sull'heap anziché sullo
stack. Ciò che rimane sullo stack è il puntatore ai dati sull'heap. Fai
riferimento al Capitolo 4 per ripassare la differenza tra stack e heap.

Le box non hanno un sovraccarico di prestazioni, a parte il fatto di memorizzare
i loro dati sull'heap invece che sullo stack. Ma non hanno nemmeno molte
capacità aggiuntive. Le userai più spesso in queste situazioni:

- Quando hai un tipo la cui dimensione non può essere nota in fase di compilazione, e vuoi
  usare un valore di quel tipo in un contesto che richiede una dimensione esatta
- Quando hai una grande quantità di dati, e vuoi trasferirne l'ownership ma
  assicurarti che i dati non vengano copiati quando lo fai
- Quando vuoi possedere un valore, e ti interessa solo che sia un tipo che
  implementa un particolare trait piuttosto che essere di un tipo specifico

Dimostreremo la prima situazione in ["Abilitare tipi ricorsivi con le
box"](#enabling-recursive-types-with-boxes)<!-- ignore -->. Nel secondo
caso, il trasferimento dell'ownership di una grande quantità di dati può richiedere
molto tempo perché i dati vengono copiati sullo stack. Per migliorare le prestazioni in questa
situazione, possiamo memorizzare la grande quantità di dati sull'heap in una box. Quindi,
solo la piccola quantità di dati del puntatore viene copiata sullo stack, mentre i
dati a cui fa riferimento rimangono in un unico punto sull'heap. Il terzo caso è noto come
_trait object_, e ["Usare i trait object per astrarsi sul comportamento
condiviso"][trait-objects]<!-- ignore --> nel Capitolo 18 è dedicato a quell'
argomento. Quindi, ciò che impari qui lo applicherai di nuovo in quella sezione!

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="using-boxt-to-store-data-on-the-heap"></a>

### Memorizzare dati sull'heap {#storing-data-on-the-heap}

Prima di discutere il caso d'uso dell'archiviazione sull'heap per `Box<T>`, tratteremo la
sintassi e come interagire con i valori memorizzati all'interno di una `Box<T>`.

La Listing 15-1 mostra come usare una box per memorizzare un valore `i32` sull'heap.

<Listing number="15-1" file-name="src/main.rs" caption="Memorizzare un valore `i32` sull'heap usando una box">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-01/src/main.rs}}
```

</Listing>

Definiamo la variabile `b` con il valore di una `Box` che punta al
valore `5`, che è allocato sull'heap. Questo programma stamperà `b = 5`; in
questo caso, possiamo accedere ai dati nella box in modo simile a come faremmo se questi
dati fossero sullo stack. Proprio come qualsiasi valore posseduto, quando una box esce dall'
ambito (scope), come fa `b` alla fine di `main`, verrà deallocata. La
deallocazione avviene sia per la box (memorizzata sullo stack) che per i dati a cui
punta (memorizzati sull'heap).

Mettere un singolo valore sull'heap non è molto utile, quindi non userai le box da sole
in questo modo molto spesso. Avere valori come un singolo `i32` sullo
stack, dove sono memorizzati per impostazione predefinita, è più appropriato nella maggior parte delle
situazioni. Diamo un'occhiata a un caso in cui le box ci permettono di definire tipi che
non ci sarebbe permesso definire se non avessimo le box.

### Abilitare tipi ricorsivi con le box {#enabling-recursive-types-with-boxes}

Un valore di un _tipo ricorsivo_ può avere un altro valore dello stesso tipo come parte di
sé stesso. I tipi ricorsivi pongono un problema perché Rust deve sapere in fase di compilazione
quanto spazio occupa un tipo. Tuttavia, l'annidamento di valori di tipi
ricorsivi potrebbe teoricamente continuare all'infinito, quindi Rust non può sapere quanto spazio
il valore richiede. Poiché le box hanno una dimensione nota, possiamo abilitare i tipi ricorsivi
inserendo una box nella definizione del tipo ricorsivo.

Come esempio di tipo ricorsivo, esploriamo la cons list. Questo è un tipo di dato
comune nei linguaggi di programmazione funzionali. Il tipo di cons list
che definiremo è semplice tranne che per la ricorsione; quindi, i
concetti nell'esempio con cui lavoreremo saranno utili ogni volta che ti troverai in
situazioni più complesse che coinvolgono tipi ricorsivi.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="more-information-about-the-cons-list"></a>

#### Capire la cons list {#understanding-the-cons-list}

Una _cons list_ è una struttura dati che proviene dal linguaggio di programmazione Lisp
e dai suoi dialetti, è composta da coppie annidate ed è la versione Lisp di una
lista collegata. Il suo nome deriva dalla funzione `cons` (abbreviazione di _construct
function_) in Lisp che costruisce una nuova coppia dai suoi due argomenti.
Chiamando `cons` su una coppia composta da un valore e un'altra coppia, possiamo
costruire cons list composte da coppie ricorsive.

Ad esempio, ecco una rappresentazione in pseudocodice di una cons list contenente la
lista `1, 2, 3` con ogni coppia tra parentesi:

```text
(1, (2, (3, Nil)))
```

Ogni elemento in una cons list contiene due elementi: il valore dell'elemento corrente
e quello dell'elemento successivo. L'ultimo elemento nella lista contiene solo un valore chiamato
`Nil` senza un elemento successivo. Una cons list è prodotta chiamando ricorsivamente la
funzione `cons`. Il nome canonico per denotare il caso base della ricorsione è
`Nil`. Nota che questo non è lo stesso concetto di "null" o "nil" discusso
nel Capitolo 6, che è un valore non valido o assente.

La cons list non è una struttura dati comunemente usata in Rust. La maggior parte delle volte
quando hai una lista di elementi in Rust, `Vec<T>` è una scelta migliore da usare.
Altri tipi di dati ricorsivi più complessi _sono_ utili in varie situazioni,
ma iniziando con la cons list in questo capitolo, possiamo esplorare come le box
ci permettono di definire un tipo di dati ricorsivo senza troppe distrazioni.

La Listing 15-2 contiene una definizione di enum per una cons list. Nota che questo codice
non compilerà ancora, perché il tipo `List` non ha una dimensione nota, cosa che
dimostreremo.

<Listing number="15-2" file-name="src/main.rs" caption="Il primo tentativo di definire un enum per rappresentare una struttura dati di cons list di valori `i32`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-02/src/main.rs:here}}
```

</Listing>

> Nota: Stiamo implementando una cons list che contiene solo valori `i32` per gli
> scopi di questo esempio. Avremmo potuto implementarla usando i generics, come abbiamo
> discusso nel Capitolo 10, per definire un tipo di cons list che potesse memorizzare valori di
> qualsiasi tipo.

Usare il tipo `List` per memorizzare la lista `1, 2, 3` sembrerebbe il codice nella
Listing 15-3.

<Listing number="15-3" file-name="src/main.rs" caption="Usare l'enum `List` per memorizzare la lista `1, 2, 3`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-03/src/main.rs:here}}
```

</Listing>

Il primo valore `Cons` contiene `1` e un altro valore `List`. Questo valore `List` è
un altro valore `Cons` che contiene `2` e un altro valore `List`. Questo valore `List`
è un altro valore `Cons` che contiene `3` e un valore `List`, che è infine
`Nil`, la variante non ricorsiva che segnala la fine della lista.

Se proviamo a compilare il codice nella Listing 15-3, otteniamo l'errore mostrato nella
Listing 15-4.

<Listing number="15-4" caption="L'errore che otteniamo quando tentiamo di definire un enum ricorsivo">

```console
{{#include ../listings/ch15-smart-pointers/listing-15-03/output.txt}}
```

</Listing>

L'errore mostra che questo tipo "ha dimensione infinita". Il motivo è che abbiamo definito
`List` con una variante che è ricorsiva: contiene un altro valore di sé stesso
direttamente. Di conseguenza, Rust non può capire quanto spazio gli serve per memorizzare un
valore `List`. Analizziamo perché otteniamo questo errore. Prima, guarderemo come
Rust decide quanto spazio gli serve per memorizzare un valore di un tipo non ricorsivo.

#### Calcolare la dimensione di un tipo non ricorsivo {#computing-the-size-of-a-non-recursive-type}

Ricorda l'enum `Message` che abbiamo definito nella Listing 6-2 quando abbiamo discusso le definizioni di enum
nel Capitolo 6:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-02/src/main.rs:here}}
```

Per determinare quanto spazio allocare per un valore `Message`, Rust passa
in rassegna ogni variante per vedere quale variante richiede più spazio. Rust
vede che `Message::Quit` non richiede spazio, `Message::Move` richiede abbastanza
spazio per memorizzare due valori `i32`, e così via. Poiché verrà usata solo una variante, lo spazio massimo che un valore `Message`
richiederà è lo spazio che servirebbe per memorizzare la più grande delle sue varianti.

Confronta questo con ciò che accade quando Rust cerca di determinare quanto spazio richiede un
tipo ricorsivo come l'enum `List` nella Listing 15-2. Il compilatore inizia
guardando la variante `Cons`, che contiene un valore di tipo `i32` e un valore
di tipo `List`. Quindi, `Cons` richiede una quantità di spazio pari alla dimensione di
un `i32` più la dimensione di un `List`. Per capire quanta memoria richiede il tipo `List`,
il compilatore guarda le varianti, iniziando con la variante `Cons`.
La variante `Cons` contiene un valore di tipo `i32` e un valore di tipo
`List`, e questo processo continua all'infinito, come mostrato nella Figura 15-1.

<img alt="Una cons list infinita: un rettangolo etichettato 'Cons' diviso in due rettangoli più piccoli. Il primo rettangolo più piccolo contiene l'etichetta 'i32', e il secondo rettangolo più piccolo contiene l'etichetta 'Cons' e una versione più piccola del rettangolo 'Cons' esterno. I rettangoli 'Cons' continuano a contenere versioni sempre più piccole di sé stessi fino a quando il rettangolo più piccolo di dimensioni comode contiene un simbolo di infinito, indicando che questa ripetizione continua per sempre." src="img/trpl15-01.svg" class="center" style="width: 50%;" />

<span class="caption">Figura 15-1: Una `List` infinita composta da infinite
varianti `Cons`</span>

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="using-boxt-to-get-a-recursive-type-with-a-known-size"></a>

#### Ottenere un tipo ricorsivo con una dimensione nota {#getting-a-recursive-type-with-a-known-size}

Poiché Rust non può capire quanto spazio allocare per tipi definiti ricorsivamente,
il compilatore dà un errore con questo utile suggerimento:

<!-- manual-regeneration
after doing automatic regeneration, look at listings/ch15-smart-pointers/listing-15-03/output.txt and copy the relevant line
-->

```text
help: insert some indirection (e.g., a `Box`, `Rc`, or `&`) to break the cycle
  |
2 |     Cons(i32, Box<List>),
  |               ++++    +
```

In questo suggerimento, _indirection_ significa che invece di memorizzare un valore
direttamente, dovremmo cambiare la struttura dati per memorizzare il valore indirettamente
memorizzando un puntatore al valore invece.

Poiché una `Box<T>` è un puntatore, Rust sa sempre quanto spazio richiede una `Box<T>`:
la dimensione di un puntatore non cambia in base alla quantità di dati a cui
punta. Questo significa che possiamo mettere una `Box<T>` dentro la variante `Cons` invece
di un altro valore `List` direttamente. La `Box<T>` punterà al prossimo valore `List`
che sarà sull'heap piuttosto che dentro la variante `Cons`.
Concettualmente, abbiamo ancora una lista, creata con liste che contengono altre liste, ma
questa implementazione è ora più simile a mettere gli elementi uno accanto all'altro
piuttosto che uno dentro l'altro.

Possiamo cambiare la definizione dell'enum `List` nella Listing 15-2 e l'uso
del `List` nella Listing 15-3 con il codice nella Listing 15-5, che compilerà.

<Listing number="15-5" file-name="src/main.rs" caption="The definition of `List` that uses `Box<T>` per avere una dimensione nota">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-05/src/main.rs}}
```

</Listing>

La variante `Cons` richiede la dimensione di un `i32` più lo spazio per memorizzare i dati del puntatore della box.
La variante `Nil` non memorizza valori, quindi richiede meno spazio sullo
stack rispetto alla variante `Cons`. Ora sappiamo che qualsiasi valore `List`
occuperà la dimensione di un `i32` più la dimensione dei dati del puntatore della box. Usando una box,
abbiamo interrotto la catena ricorsiva infinita, quindi il compilatore può capire la
dimensione che gli serve per memorizzare un valore `List`. La Figura 15-2 mostra come appare ora la variante `Cons`.

<img alt="Un rettangolo etichettato 'Cons' diviso in due rettangoli più piccoli. Il primo rettangolo più piccolo contiene l'etichetta 'i32', e il secondo rettangolo più piccolo contiene l'etichetta 'Box' con un rettangolo interno che contiene l'etichetta 'usize', rappresentando la dimensione finita del puntatore della box." src="img/trpl15-02.svg" class="center" />

<span class="caption">Figura 15-2: Una `List` che non ha dimensione infinita,
perché `Cons` contiene una `Box`</span>

Le box forniscono solo l'indirection e l'allocazione sull'heap; non hanno altre
capacità speciali, come quelle che vedremo con gli altri tipi di puntatori intelligenti.
Non hanno nemmeno il sovraccarico di prestazioni che queste capacità speciali comportano, quindi
possono essere utili in casi come la cons list dove l'indirection è l'unica caratteristica di cui abbiamo bisogno.
Esamineremo altri casi d'uso per le box nel Capitolo 18.

Il tipo `Box<T>` è un puntatore intelligente perché implementa il trait `Deref`,
che permette ai valori `Box<T>` di essere trattati come riferimenti. Quando un valore `Box<T>`
esce dall'ambito (scope), i dati sull'heap a cui la box punta vengono puliti anche loro
grazie all'implementazione del trait `Drop`. Questi due trait saranno
ancora più importanti per la funzionalità fornita dagli altri tipi di puntatori intelligenti
di cui discuteremo nel resto di questo capitolo. Esploriamo questi due trait
in maggiore dettaglio.

{{#quiz ../quizzes/ch15-01-box.toml}}

[trait-objects]: ch18-02-trait-objects.html#using-trait-objects-to-abstract-over-shared-behavior
