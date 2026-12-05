## Cos'è l'Ownership? {#what-is-ownership}

L'ownership è una disciplina volta a garantire la **sicurezza** dei programmi Rust. Per comprendere l'ownership, dobbiamo prima capire cosa rende un programma Rust sicuro (o insicuro).

### La sicurezza è l'assenza di comportamento indefinito {#safety-is-the-absence-of-undefined-behavior}

Iniziamo con un esempio. Questo programma è sicuro da eseguire:

```rust
fn read(y: bool) {
    if y {
        println!("y is true!");
    }
}

fn main() {
    let x = true;
    read(x);
}
```

Possiamo rendere questo programma insicuro spostando la chiamata a `read` prima della definizione di `x`:

```rust,ignore,does_not_compile
fn read(y: bool) {
    if y {
        println!("y is true!");
    }
}

fn main() {
    read(x); // oh no! x isn't defined!
    let x = true;
}
```

> *Nota*: in questo capitolo, utilizzeremo molti esempi di codice che non compilano. Assicurati di cercare il granchio con il punto interrogativo se non sei sicuro che un programma debba compilare o meno.

Questo secondo programma è insicuro perché `read(x)` si aspetta che `x` abbia un valore di tipo `bool`, ma `x` non ha ancora un valore.

Quando un programma come questo viene eseguito da un interprete, la lettura di `x` prima che sia definito solleverebbe un'eccezione come [`NameError`] di Python o [`ReferenceError`] di JavaScript. Ma le eccezioni hanno un costo. Ogni volta che un programma interpretato legge una variabile, l'interprete deve verificare se quella variabile è definita.

L'obiettivo di Rust è compilare programmi in binari efficienti che richiedano il minor numero possibile di controlli a runtime. Pertanto, Rust non verifica a *runtime* se una variabile è definita prima di essere utilizzata. Invece, Rust verifica a *compile-time*. Se provi a compilare il programma insicuro, otterrai questo errore:

```text
error[E0425]: cannot find value `x` in this scope
 --> src/main.rs:8:10
  |
8 |     read(x); // oh no! x isn't defined!
  |          ^ not found in this scope
```

Probabilmente hai l'intuizione che sia positivo per Rust garantire che le variabili siano definite prima di essere utilizzate. Ma perché? Per giustificare questa regola, dobbiamo chiederci: **cosa succederebbe se Rust permettesse a un programma rifiutato di compilare?**

Consideriamo prima come il programma sicuro viene compilato ed eseguito. Su un computer con un processore che utilizza un'architettura [x86](https://en.wikipedia.org/wiki/X86), Rust genera il seguente codice assembly per la funzione `main` nel programma sicuro ([vedi il codice assembly completo qui](https://rust.godbolt.org/z/xnT1fzsqv)):

```x86asm
main:
    ; ...
    mov     edi, 1
    call    read
    ; ...
```

> _Nota_: se non hai familiarità con il codice assembly, va bene così! Questa sezione contiene alcuni esempi di assembly solo per mostrarti come funziona effettivamente Rust sotto il cofano. In generale, non è necessario conoscere l'assembly per capire Rust.

Questo codice assembly:

- Sposta il numero 1, che rappresenta `true`, in un "registro" (una sorta di variabile assembly) chiamato `edi`.
- Chiama la funzione `read`, che si aspetta che il suo primo argomento `y` sia nel registro `edi`.

Se alla funzione insicura fosse permesso di compilare, il suo assembly potrebbe assomigliare a questo:

```x86asm
main:
    ; ...
    call    read
    mov     edi, 1    ; mov is after call
    ; ...
```

Questo programma è insicuro perché `read` si aspetta che `edi` sia un booleano, che è o il numero `0` o `1`. Ma `edi` potrebbe essere qualsiasi cosa: `2`, `100`, `0x1337BEEF`. Quando `read` vuole usare il suo argomento `y` per qualsiasi scopo, causerà immediatamente un _**COMPORTAMENTO INDEFINITO!**_

Rust non specifica cosa succede se provi a eseguire `if y { .. }` quando `y` non è `true` o `false`. Quel *comportamento*, o ciò che accade dopo l'esecuzione dell'istruzione, è *indefinito*. Succederà qualcosa, ad esempio:

- Il codice viene eseguito senza crash e nessuno nota un problema.
- Il codice va immediatamente in crash a causa di un [segmentation fault](https://en.wikipedia.org/wiki/Segmentation_fault) o di un altro tipo di errore del sistema operativo.
- Il codice viene eseguito senza crash, finché un attore malintenzionato non crea l'input giusto per cancellare il tuo database di produzione, sovrascrivere i tuoi backup e rubarti i soldi del pranzo.

**Un obiettivo fondamentale di Rust è garantire che i tuoi programmi non abbiano mai un comportamento indefinito.** Questo è il significato di "sicurezza". Il comportamento indefinito è particolarmente pericoloso per i programmi a basso livello con accesso diretto alla memoria. Circa il [70% delle vulnerabilità di sicurezza segnalate](https://msrc.microsoft.com/blog/2019/07/a-proactive-approach-to-more-secure-code/) nei sistemi a basso livello sono causate da corruzione della memoria, che è una forma di comportamento indefinito.

Un obiettivo secondario di Rust è prevenire il comportamento indefinito a _compile-time_ invece che a _run-time_. Questo obiettivo ha due motivazioni:

1. Catturare i bug a compile-time significa evitarli in produzione, migliorando l'affidabilità del tuo software.
2. Catturare i bug a compile-time significa meno controlli a runtime per quei bug, migliorando le prestazioni del tuo software.

Rust non può prevenire tutti i bug. Se un'applicazione espone un endpoint pubblico e non autenticato `/delete-production-database`, un attore malintenzionato non ha bisogno di un'istruzione if sospetta per cancellare il database. Ma le protezioni di Rust rendono comunque i programmi più sicuri rispetto all'uso di un linguaggio con meno protezioni, come scoperto dal [team Android di Google](https://security.googleblog.com/2022/12/memory-safe-languages-in-android-13.html).

### L'ownership come disciplina per la sicurezza della memoria {#ownership-as-a-discipline-for-memory-safety}

Poiché la sicurezza è l'assenza di comportamento indefinito, e poiché l'ownership riguarda la sicurezza, dobbiamo capire l'ownership in termini dei comportamenti indefiniti che previene. Il Riferimento Rust mantiene una lunga lista di ["Comportamenti considerati indefiniti"](https://doc.rust-lang.org/reference/behavior-considered-undefined.html). Per ora, ci concentreremo su una categoria: le operazioni sulla memoria.

La memoria è lo spazio dove i dati vengono archiviati durante l'esecuzione di un programma. Ci sono molti modi per pensare alla memoria:

- Se non hai familiarità con la programmazione di sistema, potresti pensare alla memoria a un alto livello, come "la memoria è la RAM del mio computer" o "la memoria è quella cosa che finisce se carico troppi dati".
- Se hai familiarità con la programmazione di sistema, potresti pensare alla memoria a un basso livello, come "la memoria è un array di byte" o "la memoria sono i puntatori che ottengo da `malloc`".

Entrambi questi modelli di memoria sono _validi_, ma non sono modi _utili_ per pensare a come funziona Rust. Il modello ad alto livello è troppo astratto per spiegare come funziona Rust. Dovrai capire il concetto di puntatore, ad esempio. Il modello a basso livello è troppo concreto per spiegare come funziona Rust. Rust non ti permette di interpretare la memoria come un array di byte, ad esempio.

Rust fornisce un modo particolare di pensare alla memoria. L'ownership è una disciplina per usare la memoria in modo sicuro all'interno di quel modo di pensare. Il resto di questo capitolo spiegherà il modello di memoria di Rust.

### Le variabili vivono nello stack {#variables-live-in-the-stack}

Ecco un programma simile a quello visto nella Sezione 3.3 che definisce un numero `n` e chiama una funzione `plus_one` su `n`. Sotto il programma c'è un nuovo tipo di diagramma. Questo diagramma visualizza il contenuto della memoria durante l'esecuzione del programma nei tre punti contrassegnati.

```aquascope,interpreter,horizontal
fn main() {
    let n = 5;`[]`
    let y = plus_one(n);`[]`
    println!("The value of y is: {y}");
}

fn plus_one(x: i32) -> i32 {
    `[]`x + 1
}
```

Le variabili vivono nei **frame**. Un frame è una mappatura dalle variabili ai valori all'interno di un singolo ambito (scope), come una funzione. Ad esempio:

- Il frame per `main` nella posizione L1 contiene `n = 5`.
- Il frame per `plus_one` in L2 contiene `x = 5`.
- Il frame per `main` nella posizione L3 contiene `n = 5; y = 6`.

I frame sono organizzati in uno **stack** delle funzioni attualmente chiamate. Ad esempio, in L2 il frame per `main` si trova sopra il frame per la funzione chiamata `plus_one`. Dopo che una funzione ritorna, Rust dealloca il frame della funzione. (La deallocazione è anche chiamata **freeing** o **dropping**, e usiamo questi termini in modo intercambiabile.) Questa sequenza di frame è chiamata stack perché il frame più recente aggiunto è sempre il prossimo frame a essere liberato.

> _Nota:_ questo modello di memoria non descrive completamente come funziona effettivamente Rust! Come abbiamo visto prima con il codice assembly, il compilatore Rust potrebbe mettere `n` o `x` in un registro piuttosto che in un frame dello stack. Ma quella distinzione è un dettaglio di implementazione. Non dovrebbe cambiare la tua comprensione della sicurezza in Rust, quindi possiamo concentrarci sul caso più semplice delle variabili solo nei frame.

Quando un'espressione legge una variabile, il valore della variabile viene copiato dalla sua posizione nel frame dello stack. Ad esempio, se eseguiamo questo programma:

```aquascope,interpreter,horizontal
#fn main() {
let a = 5;`[]`
let mut b = a;`[]`
b += 1;`[]`
#}
```

Il valore di `a` viene copiato in `b`, e `a` rimane invariato, anche dopo aver modificato `b`.

### I Box vivono nell'heap {#boxes-live-in-the-heap}

Tuttavia, copiare i dati può occupare molta memoria. Ad esempio, ecco un programma leggermente diverso. Questo programma copia un array con 1 milione di elementi:

```aquascope,interpreter
#fn main() {
let a = [0; 1_000_000];`[]`
let b = a;`[]`
#}
```

Osserva che copiare `a` in `b` fa sì che il frame `main` contenga 2 milioni di elementi.

Per trasferire l'accesso ai dati senza copiarli, Rust usa i **puntatori**. Un puntatore è un valore che descrive una posizione nella memoria. Il valore a cui un puntatore punta è chiamato il suo **pointee**. Un modo comune per creare un puntatore è allocare memoria nell'**heap**. L'heap è una regione separata di memoria dove i dati possono vivere indefinitamente. I dati nell'heap non sono legati a uno specifico frame dello stack. Rust fornisce una costrutto chiamato [`Box`](https://doc.rust-lang.org/std/boxed/index.html) per mettere i dati nell'heap. Ad esempio, possiamo avvolgere l'array di un milione di elementi in `Box::new` così:

```aquascope,interpreter
#fn main() {
let a = Box::new([0; 1_000_000]);`[]`
let b = a;`[]`
#}
```

Osserva che ora, c'è solo un array alla volta. In L1, il valore di `a` è un puntatore (rappresentato da un punto con una freccia) all'array dentro l'heap. L'istruzione `let b = a` copia il puntatore da `a` in `b`, ma i dati puntati non vengono copiati. Nota che `a` ora è sbiadito perché è stato *mosso* &mdash; vedremo cosa significa tra poco.

{{#quiz ../quizzes/ch04-01-ownership-sec1-stackheap.toml}}

### Rust non permette la gestione manuale della memoria {#rust-does-not-permit-manual-memory-management}

La gestione della memoria è il processo di allocazione e deallocazione della memoria. In altre parole, è il processo di trovare memoria inutilizzata e successivamente restituirla quando non è più usata. I frame dello stack sono gestiti automaticamente da Rust. Quando una funzione viene chiamata, Rust alloca un frame dello stack per la funzione chiamata. Quando la chiamata termina, Rust dealloca il frame dello stack.

Come abbiamo visto sopra, i dati nell'heap sono allocati quando si chiama `Box::new(..)`. Ma quando vengono deallocati i dati nell'heap? Immagina che Rust avesse una funzione `free()` che libera un'allocazione nell'heap. Immagina che Rust permettesse a un programmatore di chiamare `free` ogni volta che voleva. Questo tipo di gestione della memoria "manuale" porta facilmente a bug. Ad esempio, potremmo leggere un puntatore a memoria liberata:

```aquascope,interpreter,shouldFail
#fn free<T>(_t: T) {}
#fn main() {
let b = Box::new([0; 100]);`[]`
free(b);`[]`
assert!(b[0] == 0);`[]`
#}
```

> *Nota:* potresti chiederti come stiamo eseguendo questo programma Rust che non compila. Usiamo [strumenti speciali](https://github.com/cognitive-engineering-lab/aquascope) per simulare Rust come se il borrow checker fosse disabilitato, per scopi didattici. In questo modo possiamo rispondere a domande ipotetiche, come: cosa succederebbe se Rust permettesse a questo programma insicuro di compilare?

Qui, allocchiamo un array nell'heap. Poi chiamiamo `free(b)`, che dealloca la memoria dell'heap di `b`. Pertanto, il valore di `b` è un puntatore a memoria invalida, che rappresentiamo con l'icona "⦻". Nessun comportamento indefinito è ancora avvenuto! Il programma è ancora sicuro in L2. Avere un puntatore invalido non è necessariamente un problema.

Il comportamento indefinito accade quando proviamo a *usare* il puntatore leggendo `b[0]`. Questo tenterebbe di accedere a memoria invalida, il che potrebbe causare il crash del programma. O peggio, potrebbe non crashare e restituire dati arbitrari. Pertanto questo programma è **insicuro**.

Rust non permette ai programmi di deallocare manualmente la memoria. Questa politica evita i tipi di comportamenti indefiniti mostrati sopra.

### Il proprietario di un Box gestisce la deallocazione {#a-boxs-owner-manages-deallocation}

Invece, Rust libera _automaticamente_ la memoria dell'heap di un box. Ecco una descrizione _quasi_ corretta della politica di Rust per liberare i box:

> **Principio di deallocazione dei Box (quasi corretto):** Se una variabile è legata a un box, quando Rust dealloca il frame della variabile, allora Rust dealloca la memoria dell'heap del box.

Ad esempio, tracciamo un programma che alloca e libera un box:

```aquascope,interpreter,horizontal
fn main() {
    let a_num = 4;`[]`
    make_and_drop();`[]`
}

fn make_and_drop() {
    let a_box = Box::new(5);`[]`
}
```

In L1, prima di chiamare `make_and_drop`, lo stato della memoria è solo il frame dello stack per `main`. Poi in L2, durante la chiamata a `make_and_drop`, `a_box` punta a `5` nell'heap. Una volta che `make_and_drop` è finita, Rust dealloca il suo frame dello stack. `make_and_drop` contiene la variabile `a_box`, quindi Rust dealloca anche i dati nell'heap in `a_box`. Pertanto l'heap è vuoto in L3.

La memoria dell'heap del box è stata gestita con successo. Ma cosa succede se abusiamo di questo sistema? Tornando al nostro esempio precedente, cosa succede quando leghiamo due variabili a un box?

```rust,ignore
# fn main() {
let a = Box::new([0; 1_000_000]);
let b = a;
# }
```

L'array boxed è ora legato sia a `a` che a `b`. Secondo il nostro principio "quasi corretto", Rust cercherebbe di liberare la memoria dell'heap del box *due volte* per conto di entrambe le variabili. Anche questo è un comportamento indefinito!

Per evitare questa situazione, arriviamo finalmente all'ownership. Quando `a` è legato a `Box::new([0; 1_000_000])`, diciamo che `a` **possiede** il box. L'istruzione `let b = a` **muove** l'ownership del box da `a` a `b`. Dati questi concetti, la politica di Rust per liberare i box è descritta più accuratamente come:

> **Principio di deallocazione dei Box (completamente corretto):** Se una variabile possiede un box, quando Rust dealloca il frame della variabile, allora Rust dealloca la memoria dell'heap del box.

Nell'esempio sopra, `b` possiede l'array boxed. Pertanto quando l'ambito termina, Rust dealloca il box solo una volta per conto di `b`, non di `a`.


### Le collezioni usano i Box {#collections-use-boxes}

I Box sono usati dalle strutture dati di Rust[^boxed-data-structures] come [`Vec`](https://doc.rust-lang.org/std/vec/struct.Vec.html), [`String`](https://doc.rust-lang.org/std/string/struct.String.html) e [`HashMap`](https://doc.rust-lang.org/std/collections/struct.HashMap.html) per contenere un numero variabile di elementi. Ad esempio, ecco un programma che crea, muove e modifica una stringa:

```aquascope,interpreter,horizontal
fn main() {
    let first = String::from("Ferris");`[]`
    let full = add_suffix(first);`[]`
    println!("{full}");
}

fn add_suffix(mut name: String) -> String {
    `[]`name.push_str(" Jr.");`[]`
    name
}
```

Questo programma è più complesso, quindi assicurati di seguire ogni passo:

1. In L1, la stringa "Ferris" è stata allocata nell'heap. È posseduta da `first`.
2. In L2, la funzione `add_suffix(first)` è stata chiamata. Questo muove l'ownership della stringa da `first` a `name`. I dati della stringa non sono copiati, ma il puntatore ai dati è copiato.
3. In L3, la funzione `name.push_str(" Jr.")` ridimensiona l'allocazione dell'heap della stringa. Questo fa tre cose. Primo, crea una nuova allocazione più grande. Secondo, scrive "Ferris Jr." nella nuova allocazione. Terzo, libera la memoria originale dell'heap. `first` ora punta a memoria deallocata.
4. In L4, il frame per `add_suffix` è sparito. Questa funzione ha restituito `name`, trasferendo l'ownership della stringa a `full`.


### Le variabili non possono essere usate dopo essere state mosse {#variables-cannot-be-used-after-being-moved}

Il programma della stringa aiuta a illustrare un principio di sicurezza chiave per l'ownership. Immagina che `first` fosse usato in `main` dopo aver chiamato `add_suffix`. Possiamo simulare un tale programma e vedere il comportamento indefinito che ne risulta:

```aquascope,interpreter,shouldFail
fn main() {
    let first = String::from("Ferris");
    let full = add_suffix(first);
    println!("{full}, originally {first}");`[]` // first is now used here
}

fn add_suffix(mut name: String) -> String {
    name.push_str(" Jr.");
    name
}
```

`first` punta a memoria deallocata dopo la chiamata a `add_suffix`. Leggere `first` in `println!` sarebbe quindi una violazione della sicurezza della memoria (comportamento indefinito). Ricorda: non è un problema che `first` punti a memoria deallocata. È un problema che abbiamo provato a *usare* `first` dopo che è diventato invalido.

Fortunatamente, Rust rifiuterà di compilare questo programma, dando il seguente errore:

```text
error[E0382]: borrow of moved value: `first`
 --> test.rs:4:35
  |
2 |     let first = String::from("Ferris");
  |         ----- move occurs because `first` has type `String`, which does not implement the `Copy` trait
3 |     let full = add_suffix(first);
  |                           ----- value moved here
4 |     println!("{full}, originally {first}"); // first is now used here
  |                                   ^^^^^ value borrowed here after move
```

Analizziamo i passaggi di questo errore. Rust dice che `first` è mosso quando abbiamo chiamato `add_suffix(first)` alla riga 3. L'errore chiarisce che `first` è mosso perché ha tipo `String`, che non implementa `Copy`. Discuteremo di `Copy` presto &mdash; in breve, non otterresti questo errore se usassi un `i32` invece di `String`. Infine, l'errore dice che usiamo `first` dopo essere stato mosso (è "preso in prestito", di cui parleremo nella prossima sezione).

Quindi, se muovi una variabile, Rust ti impedirà di usare quella variabile in seguito. Più in generale, il compiler applicherà questo principio:

> **Principio dei dati dell'heap mossi:** se una variabile `x` muove l'ownership dei dati dell'heap a un'altra variabile `y`, allora `x` non può essere usata dopo la mossa.

Ora dovresti iniziare a vedere la relazione tra ownership, mosse e sicurezza. Muovere l'ownership dei dati dell'heap evita il comportamento indefinito derivante dalla lettura di memoria deallocata.

### Il cloning evita le mosse {#cloning-avoids-moves}

Un modo per evitare di muovere i dati è *clonarli* usando il metodo `.clone()`. Ad esempio, possiamo risolvere il problema di sicurezza nel programma precedente con un clone:

```aquascope,interpreter
fn main() {
    let first = String::from("Ferris");
    let first_clone = first.clone();`[]`
    let full = add_suffix(first_clone);`[]`
    println!("{full}, originally {first}");
}

fn add_suffix(mut name: String) -> String {
    name.push_str(" Jr.");
    name
}
```

Osserva che in L1, `first_clone` non ha fatto una copia "superficiale" del puntatore in `first`, ma invece ha fatto una copia "profonda" dei dati della stringa in una nuova allocazione dell'heap. Pertanto in L2, mentre `first_clone` è stato mosso e invalidato da `add_suffix`, la variabile originale `first` è invariata. È sicuro continuare a usare `first`.

{{#quiz ../quizzes/ch04-01-ownership-sec2-moves.toml}}

### Riepilogo {#summary}

L'ownership è principalmente una disciplina di gestione dell'heap:[^pointer-management]

- Tutti i dati dell'heap devono essere posseduti da esattamente una variabile.
- Rust dealloca i dati dell'heap quando il loro proprietario esce dall'ambito (scope).
- L'ownership può essere trasferita tramite mosse, che avvengono nelle assegnazioni e nelle chiamate a funzione.
- I dati dell'heap possono essere accessibili solo attraverso il loro attuale proprietario, non un precedente proprietario.

Abbiamo enfatizzato non solo _come_ funzionano le protezioni di Rust, ma _perché_ evitano il comportamento indefinito. Quando ricevi un messaggio di errore dal compilatore Rust, è facile frustrarsi se non capisci perché Rust si sta lamentando. Queste basi concettuali dovrebbero aiutarti a interpretare i messaggi di errore di Rust. Dovrebbero anche aiutarti a progettare API più "Rustiche".

[^boxed-data-structures]: Queste strutture dati non usano il tipo letterale `Box`. Ad esempio, `String` è implementato con `Vec`, e `Vec` è implementato con [`RawVec`](https://doc.rust-lang.org/nomicon/vec/vec-raw.html) piuttosto che `Box`. Ma tipi come `RawVec` sono comunque simili a box: possiedono memoria nell'heap.

[^pointer-management]: In un altro senso, l'ownership è una disciplina di gestione dei *puntatori*. Ma non abbiamo ancora descritto come creare puntatori a qualsiasi posto diverso dall'heap. Ci arriveremo nella prossima sezione.

[`NameError`]: https://docs.python.org/3/library/exceptions.html#NameError
[`ReferenceError`]: https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/ReferenceError
