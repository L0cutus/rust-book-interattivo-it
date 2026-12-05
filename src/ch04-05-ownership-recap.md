## Riepilogo dell'ownership {#ownership-recap}

Questo capitolo ha introdotto molti nuovi concetti come l'ownership, il prestito (borrowing) e gli slice.
Se non hai familiarità con la programmazione di sistema, questo capitolo ha anche introdotto concetti nuovi come l'allocazione di memoria, lo stack rispetto all'heap, i puntatori e il comportamento indefinito. Prima di procedere con il resto di Rust, facciamo una pausa e prendiamo un respiro. Rivedremo e faremo pratica con i concetti chiave di questo capitolo.

### Ownership rispetto alla Garbage Collection {#ownership-versus-garbage-collection}

Per contestualizzare l'ownership, dovremmo parlare della **garbage collection**.
La maggior parte dei linguaggi di programmazione utilizza un garbage collector per gestire la memoria, come in Python, JavaScript, Java e Go. Un garbage collector funziona a runtime accanto a un programma in esecuzione (almeno nel caso di un collector di tipo tracing). Il collector scansiona la memoria per trovare i dati che non sono più utilizzati &mdash; cioè, il programma in esecuzione non può più raggiungere quei dati da una variabile locale alla funzione. Quindi il collector dealloca la memoria inutilizzata per un uso successivo.

Il vantaggio principale di un garbage collector è che evita il comportamento indefinito (come l'uso di memoria già deallocata), che può verificarsi in C o C++. La garbage collection evita anche la necessità di un sistema di tipi complesso per verificare il comportamento indefinito, come in Rust. Tuttavia, ci sono alcuni svantaggi nella garbage collection. Uno svantaggio ovvio è le prestazioni, poiché la garbage collection comporta o frequenti piccoli sovraccarichi (per il conteggio dei riferimenti, come in Python e Swift) o rari grandi sovraccarichi (per il tracing, come in tutti gli altri linguaggi con GC).

Ma un altro svantaggio meno ovvio è che **la garbage collection può essere imprevedibile**. Per illustrare il punto, supponiamo di implementare un tipo `Document` che rappresenta una lista mutabile di parole. Potremmo implementare `Document` in un linguaggio con garbage collection come Python in questo modo:

```python
class Document:     
    def __init__(self, words: List[str]):
        """Create a new document"""
        self.words = words

    def add_word(self, word: str):
        """Add a word to the document"""
        self.words.append(word)
        
    def get_words(self) -> List[str]:  
        """Get a list of all the words in the document"""
        return self.words
```

Ecco un modo in cui potremmo usare questa classe `Document` che crea un documento `d`, lo copia in un nuovo documento `d2` e poi modifica `d2`.

```python
words = ["Hello"]
d = Document(words)

d2 = Document(d.get_words())
d2.add_word("world")
```

Considera due domande chiave su questo esempio:

1. **Quando viene deallocato l'array di parole?**
Questo programma ha creato tre puntatori allo stesso array. Le variabili `words`, `d` e `d2` contengono tutte un puntatore all'array di parole allocato sull'heap. Pertanto, Python deallocherà l'array di parole solo quando tutte e tre le variabili saranno fuori dall'ambito (scope). Più in generale, è spesso difficile prevedere dove i dati verranno raccolti dal garbage collector semplicemente leggendo il codice sorgente.

2. **Qual è il contenuto del documento `d`?**
Poiché `d2` contiene un puntatore allo stesso array di parole di `d`, allora `d2.add_word("world")` modifica anche il documento `d`. Quindi in questo esempio, le parole in `d` sono `["Hello", "world"]`. Questo accade perché `d.get_words()` restituisce un riferimento mutabile all'array di parole in `d`. Riferimenti mutabili pervasivi e impliciti possono facilmente portare a bug imprevedibili quando le strutture dati possono esporre i loro interni[^ownership-originally]. Qui, probabilmente non è un comportamento inteso che una modifica a `d2` possa cambiare `d`.

Questo problema non è esclusivo di Python &mdash; puoi incontrare un comportamento simile in C#, Java, JavaScript e così via. In effetti, la maggior parte dei linguaggi di programmazione ha effettivamente un concetto di puntatori. La questione è solo come il linguaggio espone i puntatori al programmatore. La garbage collection rende difficile vedere quale variabile punta a quali dati. Ad esempio, non era ovvio che `d.get_words()` producesse un puntatore ai dati all'interno di `d`.

Al contrario, il modello di ownership di Rust mette i puntatori al centro dell'attenzione. Possiamo vederlo traducendo il tipo `Document` in una struttura dati Rust. Normalmente useremmo una `struct`, ma non le abbiamo ancora trattate, quindi useremo semplicemente un alias di tipo:

```rust
type Document = Vec<String>;

fn new_document(words: Vec<String>) -> Document {
    words
}

fn add_word(this: &mut Document, word: String) {
    this.push(word);
}

fn get_words(this: &Document) -> &[String] {
    this.as_slice()
}
```

Questa API Rust differisce dall'API Python in alcuni modi chiave:

* La funzione `new_document` consuma l'ownership del vettore di input `words`. Questo significa che il `Document` *possiede* il vettore di parole. Il vettore di parole verrà deallocato in modo prevedibile quando il suo `Document` proprietario andrà fuori dall'ambito.

* La funzione `add_word` richiede un riferimento mutabile `&mut Document` per poter modificare un documento. Consuma anche l'ownership dell'input `word`, il che significa che nessun altro può modificare le singole parole del documento.

* La funzione `get_words` restituisce un riferimento esplicito immutabile alle stringhe all'interno del documento. L'unico modo per creare un nuovo documento da questo vettore di parole è copiare in profondità (deep-copy) il suo contenuto, come questo:

```rust,ignore
fn main() {
    let words = vec!["hello".to_string()];
    let d = new_document(words);

    // .to_vec() converts &[String] to Vec<String> by cloning each string
    let words_copy = get_words(&d).to_vec();
    let mut d2 = new_document(words_copy);
    add_word(&mut d2, "world".to_string());

    // The modification to `d2` does not affect `d`
    assert!(!get_words(&d).contains(&"world".into()));
}
```

Lo scopo di questo esempio è dire: se Rust non è il tuo primo linguaggio, hai già esperienza nel lavorare con la memoria e i puntatori! Rust rende semplicemente espliciti quei concetti. Questo ha il doppio vantaggio di (1) migliorare le prestazioni a runtime evitando la garbage collection e (2) migliorare la prevedibilità impedendo "perdite" accidentali di dati.

### I Concetti dell'Ownership {#the-concepts-of-ownership}

Successivamente, rivediamo i concetti dell'ownership. Questa revisione sarà rapida &mdash; l'obiettivo è ricordarti i concetti rilevanti. Se ti rendi conto di aver dimenticato o non aver capito un concetto, ti linkeremo ai capitoli rilevanti che puoi rivedere.

#### Ownership a Runtime {#ownership-at-runtime}

Inizieremo rivedendo come Rust usa la memoria a runtime:
* Rust alloca le variabili locali negli stack frame, che sono allocati quando una funzione viene chiamata e deallocati quando la chiamata termina.
* Le variabili locali possono contenere sia dati (come numeri, booleani, tuple, ecc.) che puntatori.
* I puntatori possono essere creati tramite box (puntatori che possiedono dati sull'heap) o riferimenti (puntatori non proprietari).

Questo diagramma illustra come appare ogni concetto a runtime:

```aquascope,interpreter,horizontal
fn main() {
  let mut a_num = 0;
  inner(&mut a_num);`[]`
}

fn inner(x: &mut i32) {
  let another_num = 1;
  let a_stack_ref = &another_num;

  let a_box = Box::new(2);  
  let a_box_stack_ref = &a_box;
  let a_box_heap_ref = &*a_box;`[]`

  *x += 5;
}
```

Rivedi questo diagramma e assicurati di capire ogni parte. Ad esempio, dovresti essere in grado di rispondere:
* Perché `a_box_stack_ref` punta allo stack, mentre `a_box_heap_ref` punta all'heap?
* Perché il valore `2` non è più sull'heap alla riga L2?
* Perché `a_num` ha il valore `5` alla riga L2?

Se vuoi rivedere i box, rileggi il [Capitolo 4.1][ch04-01]. Se vuoi rivedere i riferimenti, rileggi il [Capitolo 4.2][ch04-02]. Se vuoi vedere casi di studio che coinvolgono box e riferimenti, rileggi il [Capitolo 4.3][ch04-03].

Gli slice sono un tipo speciale di riferimento che si riferiscono a una sequenza contigua di dati in memoria. Questo diagramma illustra come uno slice si riferisce a una sottosequenza di caratteri in una stringa:

```aquascope,interpreter
fn main() {
  let s = String::from("abcdefg");
  let s_slice = &s[2..5];`[]`
}
```

Se vuoi rivedere gli slice, rileggi il [Capitolo 4.4][ch04-04].


#### Ownership a Compile-time {#ownership-at-compile-time}

Rust traccia le permessi @Perm{read} (lettura), @Perm{write} (scrittura) e @Perm{own} (possesso) su ogni variabile. Rust richiede che una variabile abbia le permessi appropriate per eseguire una determinata operazione. Come esempio di base, se una variabile non è dichiarata come `let mut`, le manca la permesso @Perm{write} e non può essere modificata:

```aquascope,permissions,stepper,boundaries,shouldFail
fn main() {
  let n = 0;
  n += 1;
}
```

Le permessi di una variabile possono essere cambiate se essa viene **spostata (moved)** o **prestata (borrowed)**. Uno spostamento di una variabile di tipo non copiabile (come `Box<T>` o `String`) richiede le permessi @Perm{read}@Perm{own}, e lo spostamento elimina tutte le permessi sulla variabile. Questa regola previene l'uso di variabili spostate:

```aquascope,permissions,stepper,boundaries,shouldFail
fn main() {
  let s = String::from("Hello world");
  consume_a_string(s);
  println!("{s}"); // can't read `s` after moving it
}

fn consume_a_string(_s: String) {
  // om nom nom
}
```

Se vuoi rivedere come funzionano gli spostamenti, rileggi il [Capitolo 4.1][ch04-01].

Prendere in prestito una variabile (creare un riferimento ad essa) rimuove temporaneamente alcune delle permessi della variabile. Un prestito immutabile crea un riferimento immutabile e disabilita anche la mutazione o lo spostamento dei dati prestati. Ad esempio, stampare un riferimento immutabile va bene:

```aquascope,permissions,stepper,boundaries
#fn main() {
let mut s = String::from("Hello");
let s_ref = &s;
println!("{s_ref}");
println!("{s}");
#}
```

Ma modificare un riferimento immutabile non va bene:

```aquascope,permissions,stepper,boundaries,shouldFail
#fn main() {
let mut s = String::from("Hello");
let s_ref = &s;`(focus,paths:*s_ref)`
s_ref.push_str(" world");
println!("{s}");
#}
```

E modificare i dati prestati in modo immutabile non va bene:

```aquascope,permissions,stepper,boundaries,shouldFail
#fn main() {
let mut s = String::from("Hello");`(focus)`
let s_ref = &s;`(focus,rxpaths:s$)`
s.push_str(" world");
println!("{s_ref}");
#}
```

E spostare i dati fuori dal riferimento non va bene:

```aquascope,permissions,stepper,boundaries,shouldFail
#fn main() {
let mut s = String::from("Hello");
let s_ref = &s;`(focus,paths:*s_ref)`
let s2 = *s_ref;
println!("{s}");
#}
```

Un prestito mutabile crea un riferimento mutabile, che disabilita la lettura, la scrittura o lo spostamento dei dati prestati. Ad esempio, modificare un riferimento mutabile va bene:

```aquascope,permissions,stepper,boundaries
#fn main() {
let mut s = String::from("Hello");
let s_ref = &mut s;
s_ref.push_str(" world");
println!("{s}");
#}
```

Ma accedere ai dati prestati in modo mutabile non va bene:

```aquascope,permissions,stepper,boundaries,shouldFail
#fn main() {
let mut s = String::from("Hello");
let s_ref = &mut s;`(focus,rxpaths:s$)`
println!("{s}");
s_ref.push_str(" world");
#}
```

Se vuoi rivedere le permessi e i riferimenti, rileggi il [Capitolo 4.2][ch04-02].

#### Collegare l'Ownership tra Compile-time e Runtime {#connecting-ownership-between-compile-time-and-runtime}

Le permessi di Rust sono progettate per prevenire il comportamento indefinito. Ad esempio, un tipo di comportamento indefinito è un **use-after-free** dove la memoria deallocata viene letta o scritta. I prestiti immutabili rimuovono la permesso @Perm{write} per evitare use-after-free, come in questo caso:

```aquascope,interpreter,shouldFail,horizontal
#fn main() {
let mut v = vec![1, 2, 3];
let n = &v[0];`[]`
v.push(4);`[]`
println!("{n}");`[]`
#}
```

Un altro tipo di comportamento indefinito è un **double-free** dove la memoria viene deallocata due volte. Le dereferenziazioni di riferimenti a dati non copiabili non hanno la permesso @Perm{own} per evitare double-free, come in questo caso:

```aquascope,interpreter,shouldFail,horizontal
#fn main() {
let v = vec![1, 2, 3];
let v_ref: &Vec<i32> = &v;
let v2 = *v_ref;`[]`
drop(v2);`[]`
drop(v);`[]`
#}
```

Se vuoi rivedere il comportamento indefinito, rileggi il [Capitolo 4.1][ch04-01] e il [Capitolo 4.3][ch04-03].


### Il Resto dell'Ownership {#the-rest-of-ownership}

Mentre introduciamo funzionalità aggiuntive come struct, enum e trait, quelle funzionalità avranno interazioni specifiche con l'ownership. Questo capitolo fornisce la base essenziale per comprendere quelle interazioni &mdash; i concetti di memoria, puntatori, comportamento indefinito e permessi ci aiuteranno a parlare delle parti più avanzate di Rust nei capitoli futuri.

E non dimenticare di fare i quiz se vuoi verificare la tua comprensione!

{{#quiz ../quizzes/ch04-05-ownership-recap.toml}}



[^ownership-originally]: In effetti, l'invenzione originale dei tipi di ownership non riguardava affatto la sicurezza della memoria. Riguardava la prevenzione delle perdite di riferimenti mutabili agli interni delle strutture dati nei linguaggi simili a Java. Se sei curioso di saperne di più sulla storia dei tipi di ownership, dai un'occhiata al paper ["Ownership Types for Flexible Alias Protection"](https://dl.acm.org/doi/abs/10.1145/286936.286947) (Clarke et al. 1998).

[ch04-01]: ch04-01-what-is-ownership.html
[ch04-02]: ch04-02-references-and-borrowing.html
[ch04-03]: ch04-03-fixing-ownership-errors.html
[ch04-04]: ch04-04-slices.html
