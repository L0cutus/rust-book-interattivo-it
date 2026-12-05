## Elaborare una serie di elementi con gli iteratori {#processing-a-series-of-items-with-iterators}

Il pattern dell'iteratore ti consente di eseguire un'operazione su una sequenza di elementi, uno alla volta. L'iteratore è responsabile della logica per iterare su ogni elemento e determinare quando la sequenza è terminata. Quando usi gli iteratori, non devi reimplementare tu stesso quella logica.

In Rust, gli iteratori sono _pigri_ (lazy), il che significa che non hanno alcun effetto finché non chiami i metodi che consumano l'iteratore per esaurirlo. Ad esempio, il codice nella Lista 13-10 crea un iteratore sugli elementi del vettore `v1` chiamando il metodo `iter` definito su `Vec<T>`. Questo codice da solo non fa nulla di utile.

<Listing number="13-10" file-name="src/main.rs" caption="Creare un iteratore">

```rust
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-10/src/main.rs:here}}
```

</Listing>

L'iteratore è memorizzato nella variabile `v1_iter`. Una volta creato un iteratore, possiamo usarlo in vari modi. Nella Lista 3-5, abbiamo iterato su un array usando un ciclo `for` per eseguire del codice su ciascuno dei suoi elementi. Sotto il cofano, questo ha creato implicitamente e poi consumato un iteratore, ma abbiamo sorvolato su come funziona esattamente fino ad ora.

Nell'esempio della Lista 13-11, separiamo la creazione dell'iteratore dall'uso dell'iteratore nel ciclo `for`. Quando il ciclo `for` viene chiamato usando l'iteratore in `v1_iter`, ogni elemento dell'iteratore viene usato in una singola iterazione del ciclo, che stampa ogni valore.

<Listing number="13-11" file-name="src/main.rs" caption="Usare un iteratore in un ciclo `for`">

```rust
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-11/src/main.rs:here}}
```

</Listing>

Nei linguaggi che non forniscono iteratori nella loro libreria standard, probabilmente scriveresti la stessa funzionalità iniziando una variabile all'indice 0, usando quella variabile per indicizzare il vettore per ottenere un valore e incrementando il valore della variabile in un ciclo fino a raggiungere il numero totale di elementi nel vettore.

Gli iteratori gestiscono tutta quella logica per te, riducendo il codice ripetitivo che potresti potenzialmente sbagliare. Gli iteratori ti danno più flessibilità per usare la stessa logica con molti tipi diversi di sequenze, non solo strutture dati indicizzabili, come i vettori. Esaminiamo come gli iteratori fanno questo.

### Il trait `Iterator` e il metodo `next` {#the-iterator-trait-and-the-next-method}

Tutti gli iteratori implementano un trait chiamato `Iterator` che è definito nella libreria standard. La definizione del trait è simile a questa:

```rust
pub trait Iterator {
    type Item;

    fn next(&mut self) -> Option<Self::Item>;

    // methods with default implementations elided
}
```

Nota che questa definizione usa una nuova sintassi: `type Item` e `Self::Item`, che definiscono un tipo associato con questo trait. Parleremo dei tipi associati in dettaglio nel Capitolo 20. Per ora, tutto ciò che devi sapere è che questo codice dice che implementare il trait `Iterator` richiede anche di definire un tipo `Item`, e questo tipo `Item` è usato nel tipo di ritorno del metodo `next`. In altre parole, il tipo `Item` sarà il tipo restituito dall'iteratore.

Il trait `Iterator` richiede agli implementatori di definire solo un metodo: il metodo `next`, che restituisce un elemento dell'iteratore alla volta, racchiuso in `Some`, e, quando l'iterazione è finita, restituisce `None`.

Possiamo chiamare il metodo `next` direttamente sugli iteratori; la Lista 13-12 dimostra quali valori vengono restituiti dalle chiamate ripetute a `next` sull'iteratore creato dal vettore.

<Listing number="13-12" file-name="src/lib.rs" caption="Chiamare il metodo `next` su un iteratore">

```rust,noplayground
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-12/src/lib.rs:here}}
```

</Listing>

Nota che abbiamo dovuto rendere `v1_iter` mutabile: chiamare il metodo `next` su un iteratore cambia lo stato interno che l'iteratore usa per tenere traccia di dove si trova nella sequenza. In altre parole, questo codice _consuma_, o esaurisce, l'iteratore. Ogni chiamata a `next` consuma un elemento dall'iteratore. Non abbiamo dovuto rendere `v1_iter` mutabile quando abbiamo usato un ciclo `for`, perché il ciclo ha preso l'ownership di `v1_iter` e lo ha reso mutabile dietro le quinte.

Nota anche che i valori che otteniamo dalle chiamate a `next` sono riferimenti immutabili ai valori nel vettore. Il metodo `iter` produce un iteratore su riferimenti immutabili. Se vogliamo creare un iteratore che prende l'ownership di `v1` e restituisce valori posseduti, possiamo chiamare `into_iter` invece di `iter`. Allo stesso modo, se vogliamo iterare su riferimenti mutabili, possiamo chiamare `iter_mut` invece di `iter`.

### Metodi che consumano l'iteratore {#methods-that-consume-the-iterator}

Il trait `Iterator` ha un certo numero di metodi diversi con implementazioni predefinite fornite dalla libreria standard; puoi scoprire di questi metodi cercando nella documentazione API della libreria standard per il trait `Iterator`. Alcuni di questi metodi chiamano il metodo `next` nella loro definizione, ed è per questo che sei tenuto a implementare il metodo `next` quando implementi il trait `Iterator`.

I metodi che chiamano `next` sono chiamati _adattatori consumatori_ (consuming adapters) perché chiamarli esaurisce l'iteratore. Un esempio è il metodo `sum`, che prende l'ownership dell'iteratore e itera sugli elementi chiamando ripetutamente `next`, consumando così l'iteratore. Mentre itera, aggiunge ogni elemento a un totale corrente e restituisce il totale quando l'iterazione è completa. La Lista 13-13 ha un test che illustra un uso del metodo `sum`.

<Listing number="13-13" file-name="src/lib.rs" caption="Chiamare il metodo `sum` per ottenere il totale di tutti gli elementi nell'iteratore">

```rust,noplayground
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-13/src/lib.rs:here}}
```

</Listing>

Non ci è permesso usare `v1_iter` dopo la chiamata a `sum`, perché `sum` prende l'ownership dell'iteratore su cui viene chiamato.

### Metodi che producono altri iteratori {#methods-that-produce-other-iterators}

Gli _adattatori di iteratori_ (iterator adapters) sono metodi definiti sul trait `Iterator` che non consumano l'iteratore. Invece, producono iteratori diversi modificando qualche aspetto dell'iteratore originale.

La Lista 13-14 mostra un esempio di chiamata al metodo adattatore di iteratore `map`, che accetta una closure da chiamare su ogni elemento mentre gli elementi vengono iterati. Il metodo `map` restituisce un nuovo iteratore che produce gli elementi modificati. La closure qui crea un nuovo iteratore in cui ogni elemento dal vettore sarà incrementato di 1.

<Listing number="13-14" file-name="src/main.rs" caption="Chiamare l'adattatore di iteratore `map` per creare un nuovo iteratore">

```rust,not_desired_behavior
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-14/src/main.rs:here}}
```

</Listing>

Tuttavia, questo codice produce un avvertimento:

```console
{{#include ../listings/ch13-functional-features/listing-13-14/output.txt}}
```

Il codice nella Lista 13-14 non fa nulla; la closure che abbiamo specificato non viene mai chiamata. L'avvertimento ci ricorda perché: gli adattatori di iteratori sono pigri, e dobbiamo consumare l'iteratore qui.

Per correggere questo avvertimento e consumare l'iteratore, useremo il metodo `collect`, che abbiamo usato con `env::args` nella Lista 12-1. Questo metodo consuma l'iteratore e raccoglie i valori risultanti in un tipo di dati di raccolta.

Nella Lista 13-15, raccogliamo i risultati dell'iterazione sull'iteratore restituito dalla chiamata a `map` in un vettore. Questo vettore finirà per contenere ogni elemento dal vettore originale, incrementato di 1.

<Listing number="13-15" file-name="src/main.rs" caption="Chiamare il metodo `map` per creare un nuovo iteratore, e poi chiamare il metodo `collect` per consumare il nuovo iteratore e creare un vettore">

```rust
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-15/src/main.rs:here}}
```

</Listing>

Poiché `map` accetta una closure, possiamo specificare qualsiasi operazione vogliamo eseguire su ogni elemento. Questo è un ottimo esempio di come le closure ti permettono di personalizzare un certo comportamento mentre riutilizzi il comportamento di iterazione fornito dal trait `Iterator`.

Puoi concatenare più chiamate agli adattatori di iteratori per eseguire azioni complesse in modo leggibile. Ma poiché tutti gli iteratori sono pigri, devi chiamare uno dei metodi adattatori consumatori per ottenere risultati dalle chiamate agli adattatori di iteratori.

<!-- Old headings. Do not remove or links may break. -->

<a id="using-closures-that-capture-their-environment"></a>

### Closure che catturano il loro ambiente {#closures-that-capture-their-environment}

Molti adattatori di iteratori accettano closure come argomenti, e comunemente le closure che specificheremo come argomenti agli adattatori di iteratori saranno closure che catturano il loro ambiente.

Per questo esempio, useremo il metodo `filter` che accetta una closure. La closure ottiene un elemento dall'iteratore e restituisce un `bool`. Se la closure restituisce `true`, il valore sarà incluso nell'iterazione prodotta da `filter`. Se la closure restituisce `false`, il valore non sarà incluso.

Nella Lista 13-16, usiamo `filter` con una closure che cattura la variabile `shoe_size` dal suo ambiente per iterare su una raccolta di istanze della struct `Shoe`. Restituirà solo le scarpe della dimensione specificata.

<Listing number="13-16" file-name="src/lib.rs" caption="Usare il metodo `filter` con una closure che cattura `shoe_size`">

```rust,noplayground
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-16/src/lib.rs}}
```

</Listing>

La funzione `shoes_in_size` prende l'ownership di un vettore di scarpe e una dimensione della scarpa come parametri. Restituisce un vettore contenente solo le scarpe della dimensione specificata.

Nel corpo di `shoes_in_size`, chiamiamo `into_iter` per creare un iteratore che prende l'ownership del vettore. Poi, chiamiamo `filter` per adattare quell'iteratore in un nuovo iteratore che contiene solo gli elementi per i quali la closure restituisce `true`.

La closure cattura il parametro `shoe_size` dall'ambiente e confronta il valore con la dimensione di ogni scarpa, mantenendo solo le scarpe della dimensione specificata. Infine, chiamare `collect` raccoglie i valori restituiti dall'iteratore adattato in un vettore che viene restituito dalla funzione.

Il test mostra che quando chiamiamo `shoes_in_size`, otteniamo indietro solo le scarpe che hanno la stessa dimensione del valore che abbiamo specificato.

{{#quiz ../quizzes/ch13-02-iterators.toml}}
