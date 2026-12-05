## Correzione degli errori di ownership {#fixing-ownership-errors}

Imparare a correggere un errore di ownership è una competenza fondamentale di Rust. Quando il borrow checker rifiuta il tuo codice, come dovresti reagire? In questa sezione discuteremo diversi casi studio di comuni errori di ownership. Ogni caso studio presenterà una funzione rifiutata dal compilatore. Poi spiegheremo perché Rust rifiuta la funzione e mostreremo diversi modi per correggerla.

Un tema comune sarà capire se una funzione è *effettivamente* sicura o insicura. Rust rifiuterà sempre un programma insicuro[^safe-subset]. Ma a volte, Rust rifiuterà anche un programma sicuro. Questi casi studio mostreranno come rispondere agli errori in entrambe le situazioni.

<!-- The last two sections have shown how a Rust program can be **unsafe** if it triggers undefined behavior. The ownership guarantee is that Rust will reject all unsafe programs. However, Rust will also reject *some* safe programs. Fixing an ownership error will depend on whether your program is *actually* safe or unsafe. -->

### Correzione di un programma insicuro: restituire un riferimento allo stack {#fixing-an-unsafe-program-returning-a-reference-to-the-stack}

Il nostro primo caso studio riguarda la restituzione di un riferimento allo stack, proprio come abbiamo discusso nella sezione precedente in ["I dati devono sopravvivere a tutti i loro riferimenti"](ch04-02-references-and-borrowing.html#data-must-outlive-all-of-its-references). Ecco la funzione che abbiamo esaminato:

```rust,ignore,does_not_compile
fn return_a_string() -> &String {
    let s = String::from("Hello world");
    &s
}
```

Quando si pensa a come correggere questa funzione, dobbiamo chiederci: **perché questo programma è insicuro?** Qui, il problema riguarda il lifetime dei dati referenziati. Se vuoi passare un riferimento a una stringa, devi assicurarti che la stringa sottostante viva abbastanza a lungo.

A seconda della situazione, ecco quattro modi per estendere il lifetime della stringa. Uno è spostare l'ownership della stringa fuori dalla funzione, cambiando `&String` in `String`:

```rust
fn return_a_string() -> String {
    let s = String::from("Hello world");
    s
}
```

Un'altra possibilità è restituire una stringa letterale, che vive per sempre (indicato da `'static`). Questa soluzione si applica se non abbiamo intenzione di modificare la stringa, e in tal caso un'allocazione sull'heap è inutile:

```rust
fn return_a_string() -> &'static str {
    "Hello world"    
}
```

Un'altra possibilità è rimandare il controllo dei prestiti al runtime utilizzando la garbage collection. Ad esempio, puoi usare un [puntatore a conteggio di riferimenti][rc]:

```rust
use std::rc::Rc;
fn return_a_string() -> Rc<String> {
    let s = Rc::new(String::from("Hello world"));
    Rc::clone(&s)
}
```

Discuteremo il conteggio dei riferimenti più approfonditamente nel Capitolo 15.4 ["`Rc<T>`, lo smart pointer a conteggio di riferimenti"](ch15-04-rc.html). In breve, `Rc::clone` clona solo un puntatore a `s` e non i dati stessi. Al runtime, l'`Rc` verifica quando l'ultimo `Rc` che punta ai dati è stato rilasciato, e poi dealloca i dati.

Un'ulteriore possibilità è far sì che il chiamante fornisca uno "slot" in cui inserire la stringa utilizzando un riferimento mutabile:

```rust
fn return_a_string(output: &mut String) {
    output.replace_range(.., "Hello world");
}
```

Con questa strategia, il chiamante è responsabile della creazione dello spazio per la stringa. Questo stile può essere verboso, ma può anche essere più efficiente in termini di memoria se il chiamante deve controllare attentamente quando avvengono le allocazioni.

Quale strategia sia la più appropriata dipenderà dalla tua applicazione. Ma l'idea chiave è riconoscere il problema radice sottostante l'errore di ownership superficiale. Quanto a lungo dovrebbe vivere la mia stringa? Chi dovrebbe essere responsabile della sua deallocazione? Una volta che hai una risposta chiara a queste domande, si tratta solo di modificare la tua API per adattarla.


### Correzione di un programma insicuro: permessi insufficienti {#fixing-an-unsafe-program-not-enough-permissions}

Un altro problema comune è tentare di modificare dati di sola lettura, o tentare di rilasciare dati dietro un riferimento. Ad esempio, supponiamo di aver provato a scrivere una funzione `stringify_name_with_title`. Questa funzione dovrebbe creare il nome completo di una persona da un vettore di parti del nome, includendo un titolo extra.

```aquascope,permissions,stepper,boundaries,shouldFail
fn stringify_name_with_title(name: &Vec<String>) -> String {
    name.push(String::from("Esq."));`{}`
    let full = name.join(" ");
    full
}

// ideally: ["Ferris", "Jr."] => "Ferris Jr. Esq."
```

Questo programma viene rifiutato dal borrow checker perché `name` è un riferimento immutabile, ma `name.push(..)` richiede il permesso @Perm{write}. Questo programma è insicuro perché `push` potrebbe invalidare altri riferimenti a `name` al di fuori di `stringify_name_with_title`, come questo:

```aquascope,interpreter,shouldFail,horizontal
#fn stringify_name_with_title(name: &Vec<String>) -> String {
#    name.push(String::from("Esq."));
#    let full = name.join(" ");
#    full
#}
fn main() {
    let name = vec![String::from("Ferris")];
    let first = &name[0];`[]`
    stringify_name_with_title(&name);`[]`
    println!("{}", first);`[]`
}
```

In questo esempio, un riferimento `first` a `name[0]` viene creato prima di chiamare `stringify_name_with_title`. La funzione `name.push(..)` rialloca il contenuto di `name`, il che invalida `first`, causando la lettura di memoria deallocata da parte di `println`.

Quindi, come correggiamo questa API? Una soluzione diretta è cambiare il tipo di `name` da `&Vec<String>` a `&mut Vec<String>`:

```rust,ignore
fn stringify_name_with_title(name: &mut Vec<String>) -> String {
    name.push(String::from("Esq."));
    let full = name.join(" ");
    full
}
```

Ma questa non è una buona soluzione! **Le funzioni non dovrebbero modificare i loro input se il chiamante non se lo aspetta.** Una persona che chiama `stringify_name_with_title` probabilmente non si aspetta che il suo vettore venga modificato da questa funzione. Un'altra funzione come `add_title_to_name` potrebbe essere attesa per modificare il suo input, ma non la nostra funzione.

Un'altra opzione è prendere l'ownership del nome, cambiando `&Vec<String>` in `Vec<String>`:

```rust,ignore
fn stringify_name_with_title(mut name: Vec<String>) -> String {
    name.push(String::from("Esq."));
    let full = name.join(" ");
    full
}
```

Ma anche questa non è una buona soluzione! **È molto raro che le funzioni Rust prendano l'ownership di strutture dati che possiedono l'heap come `Vec` e `String`.** Questa versione di `stringify_name_with_title` renderebbe l'input `name` inutilizzabile, il che è molto fastidioso per un chiamante come abbiamo discusso all'inizio di ["Riferimenti e prestiti (borrowing)"](ch04-02-references-and-borrowing.html).

Quindi la scelta di `&Vec` è in realtà una buona scelta, che *non* vogliamo cambiare. Invece, possiamo modificare il corpo della funzione. Ci sono molte possibili correzioni che variano in base alla quantità di memoria che utilizzano. Una possibilità è clonare l'input `name`:

```rust,ignore
fn stringify_name_with_title(name: &Vec<String>) -> String {
    let mut name_clone = name.clone();
    name_clone.push(String::from("Esq."));
    let full = name_clone.join(" ");
    full
}
```

Clonando `name`, ci è permesso modificare la copia locale del vettore. Tuttavia, la clonazione copia ogni stringa nell'input. Possiamo evitare copie inutili aggiungendo il suffisso in seguito:

```rust,ignore
fn stringify_name_with_title(name: &Vec<String>) -> String {
    let mut full = name.join(" ");
    full.push_str(" Esq.");
    full
}
```

Questa soluzione funziona perché [`slice::join`] copia già i dati in `name` nella stringa `full`.

In generale, scrivere funzioni Rust è un attento equilibrio nel richiedere il livello *giusto* di permessi. Per questo esempio, è più idiomatico aspettarsi solo il permesso di lettura su `name`.

{{#quiz ../quizzes/ch04-03-fixing-ownership-errors-sec1-idioms.toml}}

### Correzione di un programma insicuro: aliasing e modifica di una struttura dati {#fixing-an-unsafe-program-aliasing-and-mutating-a-data-structure}

Un'altra operazione insicura è usare un riferimento a dati sull'heap che vengono deallocati da un altro alias. Ad esempio, ecco una funzione che ottiene un riferimento alla stringa più grande in un vettore, e poi lo usa mentre modifica il vettore:

```aquascope,permissions,stepper,boundaries,shouldFail
fn add_big_strings(dst: &mut Vec<String>, src: &[String]) {`(focus,paths:*dst)`
    let largest: &String = 
      dst.iter().max_by_key(|s| s.len()).unwrap();`(focus,paths:*dst)`
    for s in src {
        if s.len() > largest.len() {
            dst.push(s.clone());`{}`
        }
    }
}
```

> *Nota:* questo esempio usa [iteratori] e [closure] per trovare in modo conciso un riferimento alla stringa più grande. Discuteremo queste funzionalità in capitoli successivi, e per ora forniremo un'intuizione su come funzionano qui.

Questo programma viene rifiutato dal borrow checker perché `let largest = ..` rimuove i permessi @Perm{write} su `dst`. Tuttavia, `dst.push(..)` richiede il permesso @Perm{write}. Di nuovo, dovremmo chiederci: **perché questo programma è insicuro?** Perché `dst.push(..)` potrebbe deallocare il contenuto di `dst`, invalidando il riferimento `largest`.

Per correggere il programma, l'intuizione chiave è che dobbiamo accorciare il lifetime di `largest` in modo che non si sovrapponga a `dst.push(..)`. Una possibilità è clonare `largest`:

```rust
fn add_big_strings(dst: &mut Vec<String>, src: &[String]) {
    let largest: String = dst.iter().max_by_key(|s| s.len()).unwrap().clone();
    for s in src {
        if s.len() > largest.len() {
            dst.push(s.clone());
        }
    }
}
```

Tuttavia, ciò potrebbe causare un calo delle prestazioni per l'allocazione e la copia dei dati della stringa.

Un'altra possibilità è eseguire tutti i confronti di lunghezza prima, e poi modificare `dst` successivamente:

```rust
fn add_big_strings(dst: &mut Vec<String>, src: &[String]) {
    let largest: &String = dst.iter().max_by_key(|s| s.len()).unwrap();
    let to_add: Vec<String> = 
        src.iter().filter(|s| s.len() > largest.len()).cloned().collect();
    dst.extend(to_add);
}
```

Tuttavia, anche questo causa un calo delle prestazioni per l'allocazione del vettore `to_add`.

Una possibilità finale è copiare fuori la lunghezza di `largest`, poiché non abbiamo effettivamente bisogno del contenuto di `largest`, solo della sua lunghezza.
Questa soluzione è probabilmente la più idiomatica e la più performante:

```rust
fn add_big_strings(dst: &mut Vec<String>, src: &[String]) {
    let largest_len: usize = dst.iter().max_by_key(|s| s.len()).unwrap().len();
    for s in src {
        if s.len() > largest_len {
            dst.push(s.clone());
        }
    }
}
```

Queste soluzioni hanno tutte in comune l'idea chiave: accorciare il lifetime dei prestiti su `dst` in modo che non si sovrappongano a una modifica di `dst`.

### Correzione di un programma insicuro: copiare vs. spostare fuori da una collezione {#fixing-an-unsafe-program-copying-vs-moving-out-of-a-collection}

Una confusione comune per chi impara Rust accade quando si copiano dati fuori da una collezione, come un vettore. Ad esempio, ecco un programma sicuro che copia un numero fuori da un vettore:

```aquascope,permissions,stepper,boundaries
#fn main() {
let v: Vec<i32> = vec![0, 1, 2];
let n_ref: &i32 = &v[0];`(focus,paths:*n_ref)`
let n: i32 = *n_ref;`{}`
#}
```

L'operazione di dereferenziazione `*n_ref` si aspetta solo il permesso @Perm{read}, che il percorso `*n_ref` ha. Ma cosa succede se cambiamo il tipo degli elementi nel vettore da `i32` a `String`? Allora risulta che non abbiamo più i permessi necessari:

```aquascope,permissions,stepper,boundaries,shouldFail
#fn main() {
let v: Vec<String> = 
  vec![String::from("Hello world")];
let s_ref: &String = &v[0];`(focus,paths:*s_ref)`
let s: String = *s_ref;`[]``{}`
#}
```

Il primo programma verrà compilato, ma il secondo programma non verrà compilato. Rust dà il seguente messaggio di errore:

```text
error[E0507]: cannot move out of `*s_ref` which is behind a shared reference
 --> test.rs:4:9
  |
4 | let s = *s_ref;
  |         ^^^^^^
  |         |
  |         move occurs because `*s_ref` has type `String`, which does not implement the `Copy` trait
```

Il problema è che il vettore `v` possiede la stringa "Hello world". Quando dereferenziamo `s_ref`, questo tenta di prendere l'ownership della stringa dal vettore. Ma i riferimenti sono puntatori non proprietari &mdash; non possiamo prendere l'ownership *attraverso* un riferimento. Pertanto Rust si lamenta che "non possiamo spostare fuori \[...\] un riferimento condiviso".

Ma perché questo è insicuro? Possiamo illustrare il problema simulando il programma rifiutato:

```aquascope,interpreter,shouldFail,horizontal
#fn main() {
let v: Vec<String> = 
  vec![String::from("Hello world")];
let s_ref: &String = &v[0];`(focus,paths:*s_ref)`
let s: String = *s_ref;`[]``{}`

// These drops are normally implicit, but we've added them for clarity.
drop(s);`[]`
drop(v);`[]`
#}
```

Quello che succede qui è un **double-free** (doppio rilascio). Dopo l'esecuzione di `let s = *s_ref`, sia `v` che `s` pensano di possedere "Hello world". Dopo che `s` viene rilasciato, "Hello world" viene deallocato. Poi `v` viene rilasciato, e si verifica un comportamento indefinito quando la stringa viene liberata una seconda volta.

> *Nota:* dopo l'esecuzione di `s = *s_ref`, non dobbiamo nemmeno usare `v` o `s` per causare un comportamento indefinito attraverso il double-free. Non appena spostiamo la stringa fuori da `s_ref`, si verificherà un comportamento indefinito una volta che gli elementi vengono rilasciati.

Tuttavia, questo comportamento indefinito non accade quando il vettore contiene elementi `i32`. La differenza è che copiare una `String` copia un puntatore ai dati sull'heap. Copiare un `i32` no.
In termini tecnici, Rust dice che il tipo `i32` implementa il trait `Copy`, mentre `String` non implementa `Copy` (discuteremo i trait in un capitolo successivo).

In sintesi, **se un valore non possiede dati sull'heap, allora può essere copiato senza uno spostamento.** Ad esempio:

* Un `i32` **non** possiede dati sull'heap, quindi **può** essere copiato senza uno spostamento. 
* Una `String` **possiede** dati sull'heap, quindi **non può** essere copiata senza uno spostamento.
* Un `&String` **non** possiede dati sull'heap, quindi **può** essere copiato senza uno spostamento.

> *Nota:* Un'eccezione a questa regola sono i riferimenti mutabili. Ad esempio, `&mut i32` non è un tipo copiabile. Quindi se fai qualcosa come:
> ```rust,ignore
> let mut n = 0;
> let a = &mut n;
> let b = a;
> ```
> Allora `a` non può essere usato dopo essere stato assegnato a `b`. Questo impedisce che due riferimenti mutabili agli stessi dati vengano usati contemporaneamente.

Quindi, se abbiamo un vettore di tipi non-`Copy` come `String`, come facciamo ad accedere in modo sicuro a un elemento del vettore? Ecco alcuni modi diversi per farlo in modo sicuro. Primo, puoi evitare di prendere l'ownership della stringa e usare semplicemente un riferimento immutabile:

```rust,ignore
# fn main() {
let v: Vec<String> = vec![String::from("Hello world")];
let s_ref: &String = &v[0];
println!("{s_ref}!");
# }
```

Secondo, puoi clonare i dati se vuoi ottenere l'ownership della stringa lasciando invariato il vettore:

```rust,ignore
# fn main() {
let v: Vec<String> = vec![String::from("Hello world")];
let mut s: String = v[0].clone();
s.push('!');
println!("{s}");
# }
```

Infine, puoi usare un metodo come [`Vec::remove`] per spostare la stringa fuori dal vettore:

```rust,ignore
# fn main() {
let mut v: Vec<String> = vec![String::from("Hello world")];
let mut s: String = v.remove(0);
s.push('!');
println!("{s}");
assert!(v.len() == 0);
# }
```


### Correzione di un programma sicuro: modificare campi diversi di una tupla {#fixing-a-safe-program-mutating-different-tuple-fields}

Gli esempi sopra sono casi in cui un programma è insicuro. Rust può anche rifiutare programmi sicuri. Un problema comune è che Rust cerca di tracciare i permessi a un livello granulare. Tuttavia, Rust può confondere due posti diversi come lo stesso posto.
 
Diamo prima un'occhiata a un esempio di tracciamento granulare dei permessi che supera il borrow checker. Questo programma mostra come puoi prendere in prestito un campo di una tupla e scrivere su un campo diverso della stessa tupla:

```aquascope,permissions,stepper,boundaries
#fn main() {
let mut name = (
    String::from("Ferris"), 
    String::from("Rustacean")
);`(focus,paths:name)`
let first = &name.0;`(focus,paths:name)`
name.1.push_str(", Esq.");`{}`
println!("{first} {}", name.1);
#}
```

L'istruzione `let first = &name.0` prende in prestito `name.0`. Questo prestito rimuove i permessi @Perm{write}@Perm{own} da `name.0`. Rimuove anche i permessi @Perm{write}@Perm{own} da `name`. (Ad esempio, non si potrebbe passare `name` a una funzione che accetta come input un valore di tipo `(String, String)`.) Ma `name.1` mantiene ancora il permesso @Perm{write}, quindi fare `name.1.push_str(...)` è un'operazione valida.

Tuttavia, Rust può perdere traccia esattamente di quali posti sono presi in prestito. Ad esempio, supponiamo di refattorizzare l'espressione `&name.0` in una funzione `get_first`. Nota come dopo aver chiamato `get_first(&name)`, Rust ora rimuove il permesso @Perm{write} su `name.1`:

```aquascope,permissions,stepper,boundaries,shouldFail
fn get_first(name: &(String, String)) -> &String {
    &name.0
}

fn main() {
    let mut name = (
        String::from("Ferris"), 
        String::from("Rustacean")
    );
    let first = get_first(&name);`(focus,paths:name)`
    name.1.push_str(", Esq.");`{}`
    println!("{first} {}", name.1);
}
```

Ora non possiamo fare `name.1.push_str(..)`! Rust restituirà questo errore:

```text
error[E0502]: cannot borrow `name.1` as mutable because it is also borrowed as immutable
  --> test.rs:11:5
   |
10 |     let first = get_first(&name);
   |                           ----- immutable borrow occurs here
11 |     name.1.push_str(", Esq.");
   |     ^^^^^^^^^^^^^^^^^^^^^^^^^ mutable borrow occurs here
12 |     println!("{first} {}", name.1);
   |                ----- immutable borrow later used here
```

È strano, dato che il programma era sicuro prima che lo modificassimo. La modifica che abbiamo apportato non cambia significativamente il comportamento a runtime. Quindi perché conta che abbiamo messo `&name.0` in una funzione?

Il problema è che Rust non guarda l'implementazione di `get_first` quando decide cosa `get_first(&name)` dovrebbe prendere in prestito. Rust guarda solo la firma del tipo, che dice semplicemente "qualche `String` nell'input viene preso in prestito". Rust decide quindi in modo conservativo che sia `name.0` che `name.1` vengono presi in prestito, ed elimina i permessi di scrittura e ownership su entrambi.

Ricorda, l'idea chiave è che **il programma sopra è sicuro.** Non ha alcun comportamento indefinito! Una versione futura di Rust potrebbe essere abbastanza intelligente da permettergli di compilare, ma per oggi, viene rifiutato. Quindi come dovremmo aggirare il borrow checker oggi? Una possibilità è inlineare l'espressione `&name.0`, come nel programma originale. Un'altra possibilità è rimandare il controllo dei prestiti al runtime con [cell], che discuteremo in capitoli futuri.

### Correzione di un programma sicuro: modificare elementi diversi di un array {#fixing-a-safe-program-mutating-different-array-elements}

Un problema simile sorge quando prendiamo in prestito elementi di un array. Ad esempio, osserva quali posti vengono presi in prestito quando prendiamo un riferimento mutabile a un array:

```aquascope,permissions,stepper,boundaries
#fn main() {
let mut a = [0, 1, 2, 3];
let x = &mut a[1];`(focus,paths:a[_])`
*x += 1;`(focus,paths:a[_])`
println!("{a:?}");
#}
```

Il borrow checker di Rust non contiene posti diversi per `a[0]`, `a[1]`, e così via. Usa un singolo posto `a[_]` che rappresenta *tutti* gli indici di `a`. Rust fa questo perché non può sempre determinare il valore di un indice. Ad esempio, immagina uno scenario più complesso come questo:

```rust,ignore
let idx = a_complex_function();
let x = &mut a[idx];
```

Qual è il valore di `idx`? Rust non farà supposizioni, quindi assume che `idx` potrebbe essere qualsiasi cosa. Ad esempio, supponiamo di provare a leggere da un indice dell'array mentre si scrive su un altro:

```aquascope,permissions,boundaries,stepper,shouldFail
#fn main() {
let mut a = [0, 1, 2, 3];
let x = &mut a[1];`(focus,paths:a[_])`
let y = &a[2];`{}`
*x += *y;
#}
```

Tuttavia, Rust rifiuterà questo programma perché `a` ha dato il suo permesso di lettura a `x`. Il messaggio di errore del compilatore dice la stessa cosa:

```text
error[E0502]: cannot borrow `a[_]` as immutable because it is also borrowed as mutable
 --> test.rs:4:9
  |
3 | let x = &mut a[1];
  |         --------- mutable borrow occurs here
4 | let y = &a[2];
  |         ^^^^^ immutable borrow occurs here
5 | *x += *y;
  | -------- mutable borrow later used here
```

<!-- However, Rust will reject this program because `a` gave its read permission to `x`. -->


Di nuovo, **questo programma è sicuro.** Per casi come questi, Rust spesso fornisce una funzione nella libreria standard che può aggirare il borrow checker. Ad esempio, potremmo usare [`slice::split_at_mut`][split_at_mut]:

```rust,ignore
# fn main() {
let mut a = [0, 1, 2, 3];
let (a_l, a_r) = a.split_at_mut(2);
let x = &mut a_l[1];
let y = &a_r[0];
*x += *y;
# }
```

Potresti chiederti, ma come è implementato `split_at_mut`? In alcune librerie Rust, specialmente nei tipi core come `Vec` o `slice`, troverai spesso **blocchi `unsafe`**. I blocchi `unsafe` permettono l'uso di puntatori "raw", che non vengono controllati per la sicurezza dal borrow checker. Ad esempio, potremmo usare un blocco unsafe per svolgere il nostro compito:

```rust,ignore
# fn main() {
let mut a = [0, 1, 2, 3];
let x = &mut a[1] as *mut i32;
let y = &a[2] as *const i32;
unsafe { *x += *y; } // DO NOT DO THIS unless you know what you're doing!
# }
```

Il codice unsafe è a volte necessario per aggirare i limiti del borrow checker. Come strategia generale, supponiamo che il borrow checker rifiuti un programma che pensi sia effettivamente sicuro. Allora dovresti cercare funzioni della libreria standard (come `split_at_mut`) che contengono blocchi `unsafe` che risolvono il tuo problema. Discuteremo il codice unsafe più approfonditamente nel [Capitolo 20][unsafe]. Per ora, tieni solo presente che il codice unsafe è il modo in cui Rust implementa certi pattern altrimenti impossibili.

{{#quiz ../quizzes/ch04-03-fixing-ownership-errors-sec2-safety.toml}}

### Riepilogo {#summary}

Quando correggi un errore di ownership, dovresti chiederti: il mio programma è effettivamente insicuro? Se sì, allora devi capire la causa radice dell'insicurezza. Se no, allora devi capire i limiti del borrow checker per aggirarli.

[rc]: https://doc.rust-lang.org/std/rc/index.html
[cells]: https://doc.rust-lang.org/std/cell/index.html
[split_at_mut]: https://doc.rust-lang.org/std/primitive.slice.html#method.split_at_mut
[unsafe]: ch19-01-unsafe-rust.html
[`Vec::remove`]: https://doc.rust-lang.org/std/vec/struct.Vec.html#method.remove
[`slice::join`]: https://doc.rust-lang.org/std/primitive.slice.html#method.join
[iterators]: ch13-02-iterators.html
[closures]: ch13-01-closures.html

[^safe-subset]: Questa garanzia si applica ai programmi scritti nel "sottoinsieme sicuro" di Rust. Se usi codice `unsafe` o invochi componenti unsafe (come chiamare una libreria C), allora devi prestare particolare attenzione per evitare il comportamento indefinito.
