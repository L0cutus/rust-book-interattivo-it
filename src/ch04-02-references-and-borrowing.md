## Riferimenti e Prestito (Borrowing) {#references-and-borrowing}

L'ownership, le box e gli spostamenti (move) forniscono le basi per programmare in modo sicuro con l'heap. Tuttavia, le API basate esclusivamente sugli spostamenti possono risultare scomode da usare. Ad esempio, supponiamo di voler leggere alcune stringhe due volte:

```aquascope,interpreter,shouldFail,horizontal
fn main() {
    let m1 = String::from("Hello");
    let m2 = String::from("world");
    greet(m1, m2);`[]`
    let s = format!("{} {}", m1, m2);`[]` // Error: m1 and m2 are moved
}

fn greet(g1: String, g2: String) {
    println!("{} {}!", g1, g2);`[]`
}
```

In questo esempio, chiamare `greet` sposta i dati da `m1` e `m2` nei parametri di `greet`. Entrambe le stringhe vengono eliminate (dropped) alla fine di `greet` e, di conseguenza, non possono essere utilizzate all'interno di `main`. Se provassimo a leggerle come nell'operazione `format!(..)`, si verificherebbe un comportamento indefinito. Il compilatore Rust rifiuta quindi questo programma con lo stesso errore visto nella sezione precedente:

```text
error[E0382]: borrow of moved value: `m1`
 --> test.rs:5:30
 (...rest of the error...)
```

Questo comportamento di spostamento è estremamente scomodo. I programmi spesso hanno bisogno di usare una stringa più di una volta. Una `greet` alternativa potrebbe restituire l'ownership delle stringhe, in questo modo:

```aquascope,interpreter,horizontal
fn main() {
    let m1 = String::from("Hello");
    let m2 = String::from("world");`[]`
    let (m1_again, m2_again) = greet(m1, m2);
    let s = format!("{} {}", m1_again, m2_again);`[]`
}

fn greet(g1: String, g2: String) -> (String, String) {
    println!("{} {}!", g1, g2);
    (g1, g2)
}
```

Tuttavia, questo stile di programmazione è piuttosto verboso. Rust fornisce uno stile conciso per leggere e scrivere senza spostamenti, tramite i riferimenti.

### I Riferimenti sono Puntatori Non Proprietari {#references-are-non-owning-pointers}

Un **riferimento** è una specie di puntatore. Ecco un esempio di riferimento che riscrive il nostro programma `greet` in modo più conveniente:

```aquascope,interpreter,horizontal
fn main() {
    let m1 = String::from("Hello");
    let m2 = String::from("world");`[]`
    greet(&m1, &m2);`[]` // note the ampersands
    let s = format!("{} {}", m1, m2);
}

fn greet(g1: &String, g2: &String) { // note the ampersands
    `[]`println!("{} {}!", g1, g2);
}
```

L'espressione `&m1` usa l'operatore ampersand per creare un riferimento a (o "prestito" di) `m1`. Il tipo del parametro `g1` di `greet` viene cambiato in `&String`, che significa "un riferimento a una `String`".

<!-- At runtime, the references look like this:

<img src="img/experiment/ch04-02-stack1.jpg" class="center" width="350" /> -->

Osserva alla riga L2 che ci sono due passaggi da `g1` alla stringa "Hello". `g1` è un riferimento che punta a `m1` sullo stack, e `m1` è una String contenente una box che punta a "Hello" sull'heap.

Mentre `m1` possiede i dati sull'heap "Hello", `g1` _non_ possiede né `m1` né "Hello". Pertanto, dopo che `greet` termina e il programma raggiunge la riga L3, nessun dato sull'heap è stato deallocato. Scompare solo lo stack frame di `greet`. Questo fatto è coerente con il nostro *Principio di Deallocazione delle Box*. Poiché `g1` non possedeva "Hello", Rust non ha deallocato "Hello" per conto di `g1`.

I riferimenti sono **puntatori non proprietari**, perché non possiedono i dati a cui puntano.

### Dereferenziare un Puntatore Accede ai Suoi Dati {#dereferencing-a-pointer-accesses-its-data}

Gli esempi precedenti che utilizzavano box e stringhe non hanno mostrato come Rust "segua" un puntatore fino ai suoi dati. Ad esempio, la macro `println!` ha funzionato misteriosamente sia per le stringhe possedute di tipo `String`, sia per i riferimenti a stringhe di tipo `&String`. Il meccanismo sottostante è l'operatore di **derefenziazione**, scritto con un asterisco (`*`). Ecco un programma che usa le dereferenziazioni in diversi modi:

```aquascope,interpreter
# fn main() {
let mut x: Box<i32> = Box::new(1);
let a: i32 = *x;         // *x reads the heap value, so a = 1
*x += 1;                 // *x on the left-side modifies the heap value,
                         //     so x points to the value 2

let r1: &Box<i32> = &x;  // r1 points to x on the stack
let b: i32 = **r1;       // two dereferences get us to the heap value

let r2: &i32 = &*x;      // r2 points to the heap value directly
let c: i32 = *r2;`[]`    // so only one dereference is needed to read it
# }
```

Osserva la differenza tra `r1` che punta a `x` sullo stack e `r2` che punta direttamente al valore `2` sull'heap.

Probabilmente non vedrai spesso l'operatore di dereferenziazione quando leggerai codice Rust. Rust inserisce implicitamente dereferenziazioni e riferimenti in certi casi, come quando si chiama un metodo con l'operatore punto. Ad esempio, questo programma mostra due modi equivalenti di chiamare le funzioni [`i32::abs`](https://doc.rust-lang.org/std/primitive.i32.html#method.abs) (valore assoluto) e [`str::len`](https://doc.rust-lang.org/std/primitive.str.html#method.len) (lunghezza della stringa):

```rust,ignore
# fn main()  {
let x: Box<i32> = Box::new(-1);
let x_abs1 = i32::abs(*x); // explicit dereference
let x_abs2 = x.abs();      // implicit dereference
assert_eq!(x_abs1, x_abs2);

let r: &Box<i32> = &x;
let r_abs1 = i32::abs(**r); // explicit dereference (twice)
let r_abs2 = r.abs();       // implicit dereference (twice)
assert_eq!(r_abs1, r_abs2);

let s = String::from("Hello");
let s_len1 = str::len(&s); // explicit reference
let s_len2 = s.len();      // implicit reference
assert_eq!(s_len1, s_len2);
# }
```

Questo esempio mostra le conversioni implicite in tre modi:
1. La funzione `i32::abs` si aspetta un input di tipo `i32`. Per chiamare `abs` con una `Box<i32>`, puoi dereferenziare esplicitamente la box come `i32::abs(*x)`. Puoi anche dereferenziare implicitamente la box usando la sintassi di chiamata del metodo come `x.abs()`. La sintassi con il punto è zucchero sintattico per la sintassi di chiamata della funzione.

2. Questa conversione implicita funziona per più livelli di puntatori. Ad esempio, chiamare `abs` su un riferimento a una box `r: &Box<i32>` inserirà due dereferenziazioni.

3. Questa conversione funziona anche nella direzione opposta. La funzione `str::len` si aspetta un riferimento `&str`. Se chiami `len` su una `String` posseduta, Rust inserirà un singolo operatore di prestito. (In effetti, c'è un'ulteriore conversione da `String` a `str`!)

Parleremo più a fondo delle chiamate ai metodi e delle conversioni implicite nei capitoli successivi. Per ora, il punto importante è che queste conversioni avvengono con le chiamate ai metodi e alcune macro come `println`. Vogliamo svelare tutta la "magia" di Rust in modo che tu possa avere un modello mentale chiaro di come funziona Rust.

{{#quiz ../quizzes/ch04-02-references-sec1-basics.toml}}

### Rust Evita l'Aliasing e la Mutazione Simultanei {#rust-avoids-simultaneous-aliasing-and-mutation}

I puntatori sono una caratteristica potente e pericolosa perché abilitano l'**aliasing**. L'aliasing consiste nell'accedere agli stessi dati attraverso variabili diverse. Di per sé, l'aliasing è innocuo. Ma combinato con la **mutazione**, abbiamo una ricetta per il disastro. Una variabile può "tirare il tappeto" da sotto un'altra variabile in molti modi, ad esempio:

- Deallocando i dati in alias, lasciando l'altra variabile a puntare a memoria deallocata.
- Mutando i dati in alias, invalidando le proprietà runtime attese dall'altra variabile.
- Mutando i dati in alias _concurrentemente_, causando una race condition con comportamento non deterministico per l'altra variabile.

Come esempio ricorrente, guarderemo programmi che usano la struttura dati vettore, [`Vec`]. A differenza degli array che hanno una lunghezza fissa, i vettori hanno una lunghezza variabile memorizzando i loro elementi nell'heap. Ad esempio, [`Vec::push`] aggiunge un elemento alla fine di un vettore, così:

```aquascope,interpreter,horizontal
#fn main() {
let mut v: Vec<i32> = vec![1, 2, 3];`[]`
v.push(4);`[]`
#}
```

La macro `vec!` crea un vettore con gli elementi tra le parentesi quadre. Il vettore `v` ha tipo `Vec<i32>`. La sintassi `<i32>` significa che gli elementi del vettore hanno tipo `i32`.

Un dettaglio implementativo importante è che `v` alloca un array sull'heap di una certa *capacità*. Possiamo dare un'occhiata agli interni di `Vec` e vedere questo dettaglio da soli:

```aquascope,interpreter,horizontal,concreteTypes
#fn main() {
let mut v: Vec<i32> = vec![1, 2, 3];`[]`
#}
```

> *Nota:* clicca sull'icona del binocolo in alto a destra nel diagramma per attivare questa vista dettagliata in qualsiasi diagramma runtime.

Notare che il vettore ha una lunghezza (`len`) di 3 e una capacità (`cap`) di 3. Il vettore è alla sua capacità massima. Quindi, quando facciamo una `push`, il vettore deve creare una nuova allocazione con capacità maggiore, copiare tutti gli elementi e deallocare l'array originale sull'heap. Nel diagramma sopra, l'array `1 2 3 4` si trova in una posizione di memoria (potenzialmente) diversa rispetto all'array originale `1 2 3`.

Per collegare questo alla sicurezza della memoria, introduciamo i riferimenti. Supponiamo di aver creato un riferimento ai dati sull'heap di un vettore. Quel riferimento può essere invalidato da una push, come simulato di seguito:

```aquascope,interpreter,shouldFail,horizontal
#fn main() {
let mut v: Vec<i32> = vec![1, 2, 3];
let num: &i32 = &v[2];`[]`
v.push(4);`[]`
println!("Third element is {}", *num);`[]`
#}
```

Inizialmente, `v` punta a un array con 3 elementi sull'heap. Poi `num` viene creato come riferimento al terzo elemento, come visto alla riga L1. Tuttavia, l'operazione `v.push(4)` ridimensiona `v`. Il ridimensionamento deallocarà l'array precedente e allocherà un nuovo array più grande. Nel processo, `num` viene lasciato a puntare a memoria non valida. Pertanto, alla riga L3, dereferenziare `*num` legge memoria non valida, causando un comportamento indefinito.

In termini più astratti, il problema è che il vettore `v` è sia in alias (dal riferimento `num`) sia mutato (dall'operazione `v.push(4)`). Quindi, per evitare questo tipo di problemi, Rust segue un principio fondamentale:

> **Principio di Sicurezza dei Puntatori**: i dati non devono mai essere in alias e mutati allo stesso tempo.

I dati possono essere in alias. I dati possono essere mutati. Ma i dati non possono essere _sia_ in alias _che_ mutati. Ad esempio, Rust applica questo principio per le box (puntatori proprietari) non consentendo l'aliasing. Assegnare una box da una variabile a un'altra sposterà l'ownership, invalidando la variabile precedente. I dati posseduti possono essere accessibili solo attraverso il proprietario — niente alias.

Tuttavia, poiché i riferimenti sono puntatori non proprietari, hanno bisogno di regole diverse rispetto alle box per garantire il *Principio di Sicurezza dei Puntatori*. Per progettazione, i riferimenti sono destinati a creare alias temporanei. Nel resto di questa sezione, spiegheremo le basi di come Rust garantisce la sicurezza dei riferimenti attraverso il **borrow checker**.

### I Riferimenti Cambiano i Permessi sui Posti {#references-change-permissions-on-places}

L'idea centrale dietro il borrow checker è che le variabili hanno tre tipi di **permessi** sui loro dati:

- **Lettura** (@Perm{read}): i dati possono essere copiati in un'altra posizione.
- **Scrittura** (@Perm{write}): i dati possono essere mutati.
- **Possesso** (@Perm{own}): i dati possono essere spostati o eliminati.

Questi permessi non esistono a runtime, solo all'interno del compilatore. Descrivono come il compilatore "pensa" al tuo programma prima che il programma venga eseguito.

Per impostazione predefinita, una variabile ha i permessi di lettura/possesso (@Perm{read}@Perm{own}) sui suoi dati. Se una variabile è annotata con `let mut`, allora ha anche il permesso di scrittura (@Perm{write}). L'idea chiave è che **i riferimenti possono rimuovere temporaneamente questi permessi.**

Per illustrare questa idea, guardiamo i permessi su una variante del programma sopra che è effettivamente sicura. La `push` è stata spostata dopo la `println!`. I permessi in questo programma sono visualizzati con un nuovo tipo di diagramma. Il diagramma mostra i cambiamenti nei permessi su ogni riga.

```aquascope,permissions,stepper
#fn main() {
let mut v: Vec<i32> = vec![1, 2, 3];
let num: &i32 = &v[2];
println!("Third element is {}", *num);
v.push(4);
#}
```

Analizziamo ogni riga:

1. Dopo `let mut v = (...)`, la variabile `v` è stata inizializzata (indicato da <i class="fa fa-arrow-turn-up"></i>). Acquisisce i permessi @Perm[gained]{read}@Perm[gained]{write}@Perm[gained]{own} (il segno più indica l'acquisizione).
2. Dopo `let num = &v[2]`, i dati in `v` sono stati **prestati** da `num` (indicato da <i class="fa fa-arrow-right"></i>). Accadono tre cose:
   - Il prestito rimuove i permessi @Perm[lost]{write}@Perm[lost]{own} da `v` (la barra indica la perdita). `v` non può essere scritto o posseduto, ma può ancora essere letto.
   - La variabile `num` ha acquisito i permessi @Perm{read}@Perm{own}. `num` non è scrivibile (il permesso @Perm{write} mancante è mostrato come un trattino <span class="perm write">‒</span>) perché non è stato marcato con `let mut`.
   - Il **posto** `*num` ha acquisito il permesso @Perm{read}.
3. Dopo `println!(...)`, `num` non è più in uso, quindi `v` non è più prestato. Pertanto:
   - `v` recupera i suoi permessi @Perm{write}@Perm{own} (indicato da <i class="fa fa-rotate-left"></i>).
   - `num` e `*num` hanno perso tutti i loro permessi (indicato da <i class="fa fa-arrow-turn-down"></i>).
4. Dopo `v.push(4)`, `v` non è più in uso e perde tutti i suoi permessi.

Ora, esploriamo alcune sfumature del diagramma. Primo, perché vedi sia `num` che `*num`? Perché accedere ai dati attraverso un riferimento non è la stessa cosa che manipolare il riferimento stesso. Ad esempio, supponiamo di aver dichiarato un riferimento a un numero con `let mut`:

```aquascope,permissions,stepper
#fn main() {
let x = 0;
let mut x_ref = &x;
# println!("{x_ref} {x}");
#}
```

Notare che `x_ref` ha il permesso @Perm{write}, mentre `*x_ref` no. Ciò significa che possiamo assegnare un riferimento diverso alla variabile `x_ref` (ad es. `x_ref = &y`), ma non possiamo mutare i dati a cui punta (ad es. `*x_ref += 1`).

Più in generale, i permessi sono definiti sui **posti** e non solo sulle variabili. Un posto è qualsiasi cosa tu possa mettere a sinistra di un'assegnazione. I posti includono:

- Variabili, come `a`.
- Dereferenziazioni di posti, come `*a`.
- Accessi ad array di posti, come `a[0]`.
- Campi di posti, come `a.0` per le tuple o `a.field` per le struct (discusse nel prossimo capitolo).
- Qualsiasi combinazione di quanto sopra, come `*((*a)[0].1)`.

Secondo, perché i posti perdono i permessi quando diventano inutilizzati? Perché alcuni permessi sono mutualmente esclusivi. Se scrivi `num = &v[2]`, allora `v` non può essere mutato o eliminato mentre `num` è in uso. Ma questo non significa che sia invalido usare `num` di nuovo. Ad esempio, se aggiungiamo un'altra `println!` al programma sopra, allora `num` perde semplicemente i suoi permessi una riga dopo:

```aquascope,permissions,stepper
#fn main() {
let mut v: Vec<i32> = vec![1, 2, 3];
let num: &i32 = &v[2];
println!("Third element is {}", *num);
println!("Again, the third element is {}", *num);
v.push(4);
#}
```

È un problema solo se tenti di usare `num` di nuovo *dopo* aver mutato `v`. Vediamo questo in dettaglio.


### Il Borrow Checker Trova Violazioni dei Permessi {#the-borrow-checker-finds-permission-violations}

Ricorda il *Principio di Sicurezza dei Puntatori*: i dati non devono essere in alias e mutati. L'obiettivo di questi permessi è garantire che i dati non possano essere mutati se sono in alias. Creare un riferimento ai dati ("prestarli") fa sì che quei dati diventino temporaneamente di sola lettura fino a quando il riferimento non è più in uso.

Rust usa questi permessi nel suo **borrow checker**. Il borrow checker cerca operazioni potenzialmente non sicure che coinvolgono i riferimenti. Torniamo al programma non sicuro visto prima, dove `push` invalida un riferimento. Questa volta aggiungeremo un altro aspetto al diagramma dei permessi:

```aquascope,permissions,boundaries,stepper,shouldFail
#fn main() {
let mut v: Vec<i32> = vec![1, 2, 3];
let num: &i32 = &v[2];`{}`
v.push(4);`{}`
println!("Third element is {}", *num);
#}
```

Ogni volta che un posto viene usato, Rust si aspetta che quel posto abbia certi permessi a seconda dell'operazione. Ad esempio, il prestito `&v[2]` richiede che `v` sia leggibile. Pertanto, il permesso @Perm{read} è mostrato tra l'operazione `&` e il posto `v`. La lettera è riempita perché `v` ha il permesso di lettura a quella riga.

Al contrario, l'operazione di mutazione `v.push(4)` richiede che `v` sia leggibile e scrivibile. Sono mostrati sia @Perm{read} che @Perm{write}. Tuttavia, `v` non ha i permessi di scrittura (è prestato da `num`). Quindi la lettera @Perm[missing]{write} è vuota, indicando che il permesso di scrittura è *atteso* ma `v` non ce l'ha.

Se provi a compilare questo programma, il compilatore Rust restituirà il seguente errore:

```text
error[E0502]: cannot borrow `v` as mutable because it is also borrowed as immutable
 --> test.rs:4:1
  |
3 | let num: &i32 = &v[2];
  |                  - immutable borrow occurs here
4 | v.push(4);
  | ^^^^^^^^^ mutable borrow occurs here
5 | println!("Third element is {}", *num);
  |                                 ---- immutable borrow later used here
```

Il messaggio di errore spiega che `v` non può essere mutato mentre il riferimento `num` è in uso. Questa è la ragione superficiale — il problema sottostante è che `num` potrebbe essere invalidato da `push`. Rust intercetta quella potenziale violazione della sicurezza della memoria.


### I Riferimenti Mutabili Forniscono Accesso Unico e Non Proprietario ai Dati {#mutable-references-provide-unique-and-non-owning-access-to-data}

I riferimenti che abbiamo visto finora sono **riferimenti immutabili** di sola lettura (chiamati anche **riferimenti condivisi**). I riferimenti immutabili consentono l'aliasing ma non la mutazione. Tuttavia, è anche utile fornire temporaneamente accesso mutabile ai dati senza spostarli.

Il meccanismo per questo sono i **riferimenti mutabili** (chiamati anche **riferimenti unici**). Ecco un semplice esempio di un riferimento mutabile con i cambiamenti di permessi associati:

```aquascope,permissions,stepper,boundaries
#fn main() {
let mut v: Vec<i32> = vec![1, 2, 3];
let num: &mut i32 = &mut v[2];
*num += 1;
println!("Third element is {}", *num);
println!("Vector is now {:?}", v);
#}
```

<blockquote><div style="margin-block-start: 1em; margin-block-end: 1em"><i>Nota:</i> quando i permessi attesi non sono strettamente rilevanti per un esempio, li abbrevieremo come punti come <div class="permission-stack stack-size-2"><div class="perm read"><div class="small">•</div><div class="big">R</div></div><div class="perm write"><div class="small">•</div><div class="big">W</div></div></div>. Puoi passare il mouse sopra i cerchi (o toccare su uno schermo touch) per vedere le lettere dei permessi corrispondenti.</div></blockquote>

Un riferimento mutabile è creato con l'operatore `&mut`. Il tipo di `num` è scritto come `&mut i32`. Rispetto ai riferimenti immutabili, puoi vedere due differenze importanti nei permessi:

1. Quando `num` era un riferimento immutabile, `v` aveva ancora il permesso @Perm{read}. Ora che `num` è un riferimento mutabile, `v` ha perso _tutti_ i permessi mentre `num` è in uso.
2. Quando `num` era un riferimento immutabile, il posto `*num` aveva solo il permesso @Perm{read}. Ora che `num` è un riferimento mutabile, `*num` ha anche acquisito il permesso @Perm{write}.

La prima osservazione è ciò che rende i riferimenti mutabili *sicuri*. I riferimenti mutabili consentono la mutazione ma prevengono l'aliasing. Il posto prestato `v` diventa temporaneamente inutilizzabile, quindi di fatto non è un alias.

La seconda osservazione è ciò che rende i riferimenti mutabili *utili*. `v[2]` può essere mutato attraverso `*num`. Ad esempio, `*num += 1` muta `v[2]`. Nota che `*num` ha il permesso @Perm{write}, ma `num` no. `num` si riferisce al riferimento mutabile stesso, ad es. `num` non può essere riassegnato a un *diverso* riferimento mutabile.

I riferimenti mutabili possono anche essere temporaneamente "declassati" a riferimenti di sola lettura. Ad esempio:

```aquascope,permissions,stepper,boundaries
#fn main() {
let mut v: Vec<i32> = vec![1, 2, 3];
let num: &mut i32 = &mut v[2];`(focus,paths:*num)`
let num2: &i32 = &*num;`(focus,paths:*num)`
println!("{} {}", *num, *num2);
#}
```

> *Nota:* quando i cambiamenti dei permessi non sono rilevanti per un esempio, li nasconderemo. Puoi vedere i passaggi nascosti cliccando su "»", e puoi vedere i permessi nascosti all'interno di un passaggio cliccando su "● ● ●".

In questo programma, il prestito `&*num` rimuove il permesso @Perm{write} da `*num` ma _non_ il permesso @Perm{read}, quindi `println!(..)` può leggere sia `*num` che `*num2`.


### I Permessi Vengono Restituiti Alla Fine del Lifetime di un Riferimento {#permissions-are-returned-at-the-end-of-a-references-lifetime}

Abbiamo detto sopra che un riferimento cambia i permessi mentre è "in uso". La frase "in uso" descrive il **lifetime** di un riferimento, ovvero l'intervallo di codice che va dalla sua nascita (dove il riferimento viene creato) alla sua morte (l'ultima volta o le ultime volte in cui il riferimento viene usato).

Ad esempio, in questo programma, il lifetime di `y` inizia con `let y = &x` e termina con `let z = *y`:

```aquascope,permissions,stepper,boundaries
#fn main() {
let mut x = 1;
let y = &x;`(focus,paths:x)`
let z = *y;`(focus,paths:x)`
x += z;
#}
```

Il permesso @Perm{write} su `x` viene restituito a `x` dopo che il lifetime di `y` è terminato, come abbiamo visto prima.

Negli esempi precedenti, un lifetime è stato una regione contigua di codice. Tuttavia, una volta introdotti i flussi di controllo, questo non è necessariamente il caso. Ad esempio, ecco una funzione che capitalizza il primo carattere in un vettore di caratteri ASCII:

```aquascope,permissions,stepper,boundaries
fn ascii_capitalize(v: &mut Vec<char>) {
    let c = &v[0];`(focus,paths:*v)`
    if c.is_ascii_lowercase() {
        let up = c.to_ascii_uppercase();`(focus,paths:*v)`
        v[0] = up;
    } else {`(focus,paths:*v)`
        println!("Already capitalized: {:?}", v);
    }
}
```

La variabile `c` ha un lifetime diverso in ogni ramo dell'istruzione if. Nel blocco then, `c` è usato nell'espressione `c.to_ascii_uppercase()`. Pertanto `*v` non recupera il permesso @Perm{write} fino a dopo quella riga.

Tuttavia, nel blocco else, `c` non è usato. `*v` recupera immediatamente il permesso @Perm{write} all'ingresso nel blocco else.

{{#quiz ../quizzes/ch04-02-references-sec2-perms.toml}}


### I Dati Devono Sopravvivere a Tutti i Loro Riferimenti {#data-must-outlive-all-of-its-references}

Come parte del *Principio di Sicurezza dei Puntatori*, il borrow checker impone che **i dati devono sopravvivere a qualsiasi riferimento ad essi.** Rust impone questa proprietà in due modi. Il primo modo riguarda i riferimenti che sono creati e eliminati all'interno dell'ambito (scope) di una singola funzione. Ad esempio, supponiamo di aver provato a eliminare una stringa mentre si teneva un riferimento ad essa:

```aquascope,permissions,stepper,boundaries,shouldFail
#fn main() {
let s = String::from("Hello world");
let s_ref = &s;`(focus,rxpaths:s$)`
drop(s);`{}`
println!("{}", s_ref);
#}
```

Per intercettare questo tipo di errori, Rust usa i permessi di cui abbiamo già discusso. Il prestito `&s` rimuove il permesso @Perm{own} da `s`. Tuttavia, `drop` si aspetta il permesso @Perm{own}, portando a una mancata corrispondenza dei permessi.

L'idea chiave è che in questo esempio, Rust sa quanto a lungo vive `s_ref`. Ma Rust ha bisogno di un diverso meccanismo di applicazione quando non sa quanto a lungo vive un riferimento. Nello specifico, quando i riferimenti sono o input di una funzione, o output da una funzione. Ad esempio, ecco una funzione sicura che restituisce un riferimento al primo elemento di un vettore:

```aquascope,permissions,boundaries,showFlows
fn first(strings: &Vec<String>) -> &String {
    let s_ref = &strings[0];
    s_ref`{}`
}
```

Questo frammento introduce un nuovo tipo di permesso, il permesso di flusso @Perm{flow}. Il permesso @Perm{flow} è atteso ogni volta che un'espressione usa un riferimento di input (come `&strings[0]`), o restituisce un riferimento di output (come `return s_ref`).

A differenza dei permessi @Perm{read}@Perm{write}@Perm{own}, @Perm{flow} non cambia durante il corpo di una funzione. Un riferimento ha il permesso @Perm{flow} se è consentito usarlo (cioè, farlo *fluire*) in una particolare espressione. Ad esempio, supponiamo di cambiare `first` in una nuova funzione `first_or` che include un parametro `default`:

```aquascope,permissions,boundaries,showFlows,shouldFail
fn first_or<'a, 'b, 'c>(strings: &'a Vec<String>, default: &'b String) -> &'c String {
    if strings.len() > 0 {
        &strings[0]`{}`
    } else {
        default`{}`
    }
}
```

Questa funzione non compila più, perché le espressioni `&strings[0]` e `default` mancano del necessario permesso @Perm{flow} per essere restituite. Ma perché? Rust dà il seguente errore:

```text
error[E0106]: missing lifetime specifier
 --> test.rs:1:57
  |
1 | fn first_or(strings: &Vec<String>, default: &String) -> &String {
  |                      ------------           -------     ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but the signature does not say whether it is borrowed from `strings` or `default`
```

Il messaggio "missing lifetime specifier" è un po' misterioso, ma il messaggio di aiuto fornisce un contesto utile. Se Rust guarda *solo* la firma della funzione, non sa se l'output `&String` è un riferimento a `strings` o a `default`. Per capire perché questo è importante, supponiamo di usare `first_or` così:

```rust,ignore
fn main() {
    let strings = vec![];
    let default = String::from("default");
    let s = first_or(&strings, &default);
    drop(default);
    println!("{}", s);
}
```

Questo programma non è sicuro se `first_or` permette a `default` di *fluire* nel valore di ritorno. Come nell'esempio precedente, `drop` potrebbe invalidare `s`. Rust permetterebbe a questo programma di compilare solo se fosse *certo* che `default` non può fluire nel valore di ritorno.

Per specificare se `default` può essere restituito, Rust fornisce un meccanismo chiamato *parametri di lifetime*. Spiegheremo quella caratteristica più tardi nel Capitolo 10.3, ["Validare i Riferimenti con i Lifetime"](ch10-03-lifetime-syntax.html). Per ora, è sufficiente sapere che: (1) i riferimenti di input/output sono trattati diversamente dai riferimenti all'interno del corpo di una funzione, e (2) Rust usa un meccanismo diverso, il permesso @Perm{flow}, per controllare la sicurezza di quei riferimenti.

Per vedere il permesso @Perm{flow} in un altro contesto, supponiamo di aver provato a restituire un riferimento a una variabile sullo stack così:

```aquascope,permissions,boundaries,showFlows,shouldFail
fn return_a_string() -> &String {
    let s = String::from("Hello world");
    let s_ref = &s;
    s_ref`{}`
}
```

Questo programma non è sicuro perché il riferimento `&s` sarà invalidato quando `return_a_string` restituisce. E Rust rifiuterà questo programma con un errore simile `missing lifetime specifier`. Ora puoi capire che quell'errore significa che a `s_ref` mancano gli appropriati permessi di flusso.


{{#quiz ../quizzes/ch04-02-references-sec3-safety.toml}}


### Riepilogo {#summary}

I riferimenti forniscono la capacità di leggere e scrivere dati senza consumarne l'ownership. I riferimenti sono creati con i prestiti (`&` e `&mut`) e usati con le dereferenziazioni (`*`), spesso implicitamente.

Tuttavia, i riferimenti possono essere facilmente usati in modo improprio. Il borrow checker di Rust impone un sistema di permessi che garantisce che i riferimenti siano usati in modo sicuro:

- Tutte le variabili possono leggere, possedere e (opzionalmente) scrivere i loro dati.
- Creare un riferimento trasferirà i permessi dal posto prestato al riferimento.
- I permessi vengono restituiti una volta che il lifetime del riferimento è terminato.
- I dati devono sopravvivere a tutti i riferimenti che puntano ad essi.

In questa sezione, probabilmente sembra che abbiamo descritto più ciò che Rust _non può_ fare di ciò che Rust _può_ fare. È intenzionale! Una delle caratteristiche fondamentali di Rust è permetterti di usare i puntatori senza garbage collection, evitando al contempo il comportamento indefinito. Comprendere queste regole di sicurezza ora ti aiuterà a evitare frustrazioni con il compilatore in seguito.

[`String::push_str`]: https://doc.rust-lang.org/std/string/struct.String.html#method.push_str
[`Vec`]: https://doc.rust-lang.org/std/vec/struct.Vec.html
[`Vec::push`]: https://doc.rust-lang.org/std/vec/struct.Vec.html#method.push
