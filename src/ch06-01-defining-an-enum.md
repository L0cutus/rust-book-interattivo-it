## Definire un Enum {#defining-an-enum}

Mentre le struct ti offrono un modo per raggruppare campi e dati correlati, come un `Rectangle` con la sua `width` e `height`, gli enum ti offrono un modo per dire che un valore è uno di un insieme possibile di valori. Ad esempio, potremmo voler dire che `Rectangle` è uno di un insieme di forme possibili che include anche `Circle` e `Triangle`. Per fare ciò, Rust ci consente di codificare queste possibilità come un enum.

Diamo un'occhiata a una situazione che potremmo voler esprimere nel codice e vediamo perché gli enum sono utili e più appropriati delle struct in questo caso. Supponiamo di dover lavorare con gli indirizzi IP. Attualmente, vengono utilizzati due standard principali per gli indirizzi IP: versione quattro e versione sei. Poiché queste sono le uniche possibilità per un indirizzo IP che il nostro programma incontrerà, possiamo _enumerare_ tutte le varianti possibili, da cui il nome enumerazione.

Qualsiasi indirizzo IP può essere un indirizzo di versione quattro o di versione sei, ma non entrambi contemporaneamente. Questa proprietà degli indirizzi IP rende appropriata la struttura dati enum perché un valore enum può essere solo una delle sue varianti. Sia gli indirizzi di versione quattro che quelli di versione sei sono ancora fondamentalmente indirizzi IP, quindi dovrebbero essere trattati come lo stesso tipo quando il codice gestisce situazioni che si applicano a qualsiasi tipo di indirizzo IP.

Possiamo esprimere questo concetto nel codice definendo un'enumerazione `IpAddrKind` e elencando i possibili tipi che un indirizzo IP può essere, `V4` e `V6`. Queste sono le varianti dell'enum:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-01-defining-enums/src/main.rs:def}}
```

`IpAddrKind` è ora un tipo di dati personalizzato che possiamo usare altrove nel nostro codice.

### Valori Enum {#enum-values}

Possiamo creare istanze di ciascuna delle due varianti di `IpAddrKind` in questo modo:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-01-defining-enums/src/main.rs:instance}}
```

Nota che le varianti dell'enum sono raggruppate sotto il suo identificatore e usiamo i due punti doppi per separare i due. Questo è utile perché ora entrambi i valori `IpAddrKind::V4` e `IpAddrKind::V6` sono dello stesso tipo: `IpAddrKind`. Possiamo quindi, ad esempio, definire una funzione che accetta qualsiasi `IpAddrKind`:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-01-defining-enums/src/main.rs:fn}}
```

E possiamo chiamare questa funzione con una delle due varianti:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-01-defining-enums/src/main.rs:fn_call}}
```

L'uso degli enum ha ancora più vantaggi. Pensando di più al nostro tipo di indirizzo IP, al momento non abbiamo un modo per memorizzare i _dati_ effettivi dell'indirizzo IP; sappiamo solo di che _tipo_ si tratta. Dato che hai appena imparato le struct nel Capitolo 5, potresti essere tentato di affrontare questo problema con le struct come mostrato nella Listing 6-1.

```aquascope,interpreter
#fn main() {
enum IpAddrKind {
    V4,
    V6,
}

struct IpAddr {
    kind: IpAddrKind,
    address: String,
}

let home = IpAddr {
    kind: IpAddrKind::V4,
    address: String::from("127.0.0.1"),
};

let loopback = IpAddr {
    kind: IpAddrKind::V6,
    address: String::from("::1"),
};`[]`
#}
```

Qui abbiamo definito una struct `IpAddr` che ha due campi: un campo `kind` di tipo `IpAddrKind` (l'enum che abbiamo definito in precedenza) e un campo `address` di tipo `String`. Abbiamo due istanze di questa struct. La prima è `home`, e ha il valore `IpAddrKind::V4` come suo `kind` con dati di indirizzo associati `127.0.0.1`. La seconda istanza è `loopback`. Ha l'altra variante di `IpAddrKind` come suo valore `kind`, `V6`, e ha l'indirizzo `::1` associato ad essa. Abbiamo usato una struct per raggruppare i valori `kind` e `address` insieme, quindi ora la variante è associata al valore.

Tuttavia, rappresentare lo stesso concetto usando solo un enum è più conciso: piuttosto che un enum dentro una struct, possiamo inserire i dati direttamente in ogni variante dell'enum. Questa nuova definizione dell'enum `IpAddr` dice che entrambe le varianti `V4` e `V6` avranno valori `String` associati:

```aquascope,interpreter
#fn main() {    
enum IpAddr {
    V4(String),
    V6(String),
}

let home = IpAddr::V4(String::from("127.0.0.1"));

let loopback = IpAddr::V6(String::from("::1"));`[]`
#}
```

Allegiamo i dati a ogni variante dell'enum direttamente, quindi non c'è bisogno di una struct extra. Qui è anche più facile vedere un altro dettaglio di come funzionano gli enum: il nome di ogni variante dell'enum che definiamo diventa anche una funzione che costruisce un'istanza dell'enum. Cioè, `IpAddr::V4()` è una chiamata di funzione che accetta un argomento `String` e restituisce un'istanza del tipo `IpAddr`. Otteniamo automaticamente questa funzione costruttore definita come risultato della definizione dell'enum.

C'è un altro vantaggio nell'usare un enum piuttosto che una struct: ogni variante può avere tipi e quantità diverse di dati associati. Gli indirizzi IP di versione quattro avranno sempre quattro componenti numerici che avranno valori tra 0 e 255. Se volessimo memorizzare gli indirizzi `V4` come quattro valori `u8` ma ancora esprimere gli indirizzi `V6` come un singolo valore `String`, non potremmo farlo con una struct. Gli enum gestiscono questo caso con facilità:

```aquascope,interpreter
#fn main() {
enum IpAddr {
    V4(u8, u8, u8, u8),
    V6(String),
}

let home = IpAddr::V4(127, 0, 0, 1);

let loopback = IpAddr::V6(String::from("::1"));`[]`
#}

```

Abbiamo mostrato diversi modi per definire strutture dati per memorizzare gli indirizzi IP di versione quattro e sei. Tuttavia, come si è scoperto, voler memorizzare gli indirizzi IP e codificare di che tipo sono è così comune che [la libreria standard ha una definizione che possiamo usare!][IpAddr]<!-- ignore --> Diamo un'occhiata a come la libreria standard definisce `IpAddr`. Ha esattamente l'enum e le varianti che abbiamo definito e usato, ma incorpora i dati dell'indirizzo all'interno delle varianti sotto forma di due diverse struct, che sono definite in modo diverso per ogni variante:

```rust
struct Ipv4Addr {
    // --snip--
}

struct Ipv6Addr {
    // --snip--
}

enum IpAddr {
    V4(Ipv4Addr),
    V6(Ipv6Addr),
}
```

Questo codice illustra che puoi mettere qualsiasi tipo di dati dentro una variante enum: stringhe, tipi numerici o struct, ad esempio. Puoi persino includere un altro enum! Inoltre, i tipi della libreria standard spesso non sono molto più complicati di quelli che potresti inventare tu.

Nota che anche se la libreria standard contiene una definizione per `IpAddr`, possiamo comunque creare e usare la nostra definizione senza conflitti perché non abbiamo portato la definizione della libreria standard nel nostro ambito (scope). Parleremo di più sul portare i tipi nell'ambito nel Capitolo 7.

Diamo un'occhiata a un altro esempio di enum nella Listing 6-2: questo ha una vasta gamma di tipi incorporati nelle sue varianti.

<Listing number="6-2" caption="Un enum `Message` le cui varianti memorizzano quantità e tipi diversi di valori">

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/listing-06-02/src/main.rs:here}}
```

</Listing>

Questo enum ha quattro varianti con tipi diversi:

- `Quit`: Non ha alcun dato associato
- `Move`: Ha campi denominati, come fa una struct
- `Write`: Include una singola `String`
- `ChangeColor`: Include tre valori `i32`

Definire un enum con varianti come quelle nella Listing 6-2 è simile alla definizione di diverse definizioni di struct, tranne per il fatto che l'enum non usa la parola chiave `struct` e tutte le varianti sono raggruppate sotto il tipo `Message`. Le seguenti struct potrebbero contenere gli stessi dati che le varianti enum precedenti contengono:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-04-structs-similar-to-message-enum/src/main.rs:here}}
```

Ma se avessimo usato le diverse struct, ognuna delle quali ha il proprio tipo, non potremmo definire così facilmente una funzione che accetta uno qualsiasi di questi tipi di messaggi come potremmo fare con l'enum `Message` definito nella Listing 6-2, che è un singolo tipo.

C'è un'altra somiglianza tra enum e struct: proprio come siamo in grado di definire metodi sulle struct usando `impl`, siamo anche in grado di definire metodi sugli enum. Ecco un metodo chiamato `call` che potremmo definire sul nostro enum `Message`:

```rust
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-05-methods-on-enums/src/main.rs:here}}
```

Il corpo del metodo userebbe `self` per ottenere il valore su cui abbiamo chiamato il metodo. In questo esempio, abbiamo creato una variabile `m` che ha il valore `Message::Write(String::from("hello"))`, e questo è ciò che `self` sarà nel corpo del metodo `call` quando `m.call()` viene eseguito.

Diamo un'occhiata a un altro enum nella libreria standard che è molto comune e utile: `Option`.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="the-option-enum-and-its-advantages-over-null-values"></a>

### L'Enum `Option` {#the-option-enum}

Questa sezione esplora un caso di studio di `Option`, che è un altro enum definito dalla libreria standard. Il tipo `Option` codifica lo scenario molto comune in cui un valore potrebbe essere qualcosa, o potrebbe non essere nulla.

Ad esempio, se richiedi il primo elemento in una lista non vuota, otterrai un valore. Se richiedi il primo elemento in una lista vuota, non otterrai nulla. Esprimere questo concetto in termini di sistema di tipi significa che il compilatore può verificare se hai gestito tutti i casi che dovresti gestire; questa funzionalità può prevenire bug che sono estremamente comuni in altri linguaggi di programmazione.

Il design dei linguaggi di programmazione è spesso pensato in termini di quali funzionalità includi, ma anche le funzionalità che escludi sono importanti. Rust non ha la funzionalità null che molti altri linguaggi hanno. _Null_ è un valore che significa che non c'è alcun valore lì. Nei linguaggi con null, le variabili possono sempre essere in uno di due stati: null o non-null.

Nella sua presentazione del 2009 "Null References: The Billion Dollar Mistake", Tony Hoare, l'inventore di null, ha detto questo:

> Lo chiamo il mio errore da un miliardo di dollari. A quel tempo, stavo progettando il primo sistema di tipi completo per i riferimenti in un linguaggio orientato agli oggetti. Il mio obiettivo era garantire che tutti gli usi dei riferimenti fossero assolutamente sicuri, con il controllo eseguito automaticamente dal compilatore. Ma non ho potuto resistere alla tentazione di inserire un riferimento null, semplicemente perché era così facile da implementare. Ciò ha portato a innumerevoli errori, vulnerabilità e crash di sistema, che probabilmente hanno causato un miliardo di dollari di dolore e danni negli ultimi quarant'anni.

Il problema con i valori null è che se provi a usare un valore null come un valore non-null, otterrai un errore di qualche tipo. Poiché questa proprietà null o non-null è pervasiva, è estremamente facile commettere questo tipo di errore.

Tuttavia, il concetto che null cerca di esprimere è ancora utile: un null è un valore che è attualmente non valido o assente per qualche motivo.

Il problema non è davvero con il concetto ma con l'implementazione particolare. Come tale, Rust non ha null, ma ha un enum che può codificare il concetto di un valore presente o assente. Questo enum è `Option<T>`, ed è [definito dalla libreria standard][option]<!-- ignore --> come segue:

```rust
enum Option<T> {
    None,
    Some(T),
}
```

L'enum `Option<T>` è così utile che è persino incluso nel prelude; non devi portarlo esplicitamente nell'ambito. Le sue varianti sono anche incluse nel prelude: puoi usare `Some` e `None` direttamente senza il prefisso `Option::`. L'enum `Option<T>` è ancora solo un normale enum, e `Some(T)` e `None` sono ancora varianti di tipo `Option<T>`.

La sintassi `<T>` è una funzionalità di Rust di cui non abbiamo ancora parlato. È un parametro di tipo generico, e tratteremo i generici in modo più dettagliato nel Capitolo 10. Per ora, tutto ciò che devi sapere è che `<T>` significa che la variante `Some` dell'enum `Option` può contenere un pezzo di dati di qualsiasi tipo, e che ogni tipo concreto che viene usato al posto di `T` rende il tipo complessivo `Option<T>` un tipo diverso. Ecco alcuni esempi di utilizzo dei valori `Option` per contenere tipi numerici e tipi char:

```aquascope,interpreter
#fn main() {
let some_number = Some(5);
let some_char = Some('e');

let absent_number: Option<i32> = None;`[]`
#}
```

Il tipo di `some_number` è `Option<i32>`. Il tipo di `some_char` è `Option<char>`, che è un tipo diverso. Rust può dedurre questi tipi perché abbiamo specificato un valore dentro la variante `Some`. Per `absent_number`, Rust richiede che annotiamo il tipo complessivo `Option`: il compilatore non può dedurre il tipo che la variante `Some` corrispondente conterrà guardando solo un valore `None`. Qui, diciamo a Rust che intendiamo che `absent_number` sia di tipo `Option<i32>`.

Quando abbiamo un valore `Some`, sappiamo che un valore è presente, e il valore è contenuto dentro `Some`. Quando abbiamo un valore `None`, in un certo senso significa la stessa cosa di null: non abbiamo un valore valido. Quindi, perché avere `Option<T>` è meglio che avere null?

In breve, perché `Option<T>` e `T` (dove `T` può essere qualsiasi tipo) sono tipi diversi, il compilatore non ci permetterà di usare un valore `Option<T>` come se fosse sicuramente un valore valido. Ad esempio, questo codice non verrà compilato, perché sta cercando di aggiungere un `i8` a un `Option<i8>`:

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch06-enums-and-pattern-matching/no-listing-07-cant-use-option-directly/src/main.rs:here}}
```

Se eseguiamo questo codice, otteniamo un messaggio di errore come questo:

```console
{{#include ../listings/ch06-enums-and-pattern-matching/no-listing-07-cant-use-option-directly/output.txt}}
```

Intenso! In effetti, questo messaggio di errore significa che Rust non capisce come aggiungere un `i8` e un `Option<i8>`, perché sono tipi diversi. Quando abbiamo un valore di un tipo come `i8` in Rust, il compilatore garantirà che abbiamo sempre un valore valido. Possiamo procedere con sicurezza senza dover controllare per null prima di usare quel valore. Solo quando abbiamo un `Option<i8>` (o qualsiasi tipo di valore con cui stiamo lavorando) dobbiamo preoccuparci di non avere potenzialmente un valore, e il compilatore si assicurerà che gestiamo quel caso prima di usare il valore.

In altre parole, devi convertire un `Option<T>` in un `T` prima di poter eseguire operazioni `T` con esso. Generalmente, questo aiuta a individuare uno dei problemi più comuni con null: assumere che qualcosa non sia null quando in realtà lo è.

Eliminare il rischio di assumere erroneamente un valore non-null ti aiuta a essere più sicuro nel tuo codice. Per avere un valore che può potenzialmente essere null, devi optare esplicitamente rendendo il tipo di quel valore `Option<T>`. Quindi, quando usi quel valore, sei richiesto di gestire esplicitamente il caso in cui il valore è null. Ovunque un valore abbia un tipo che non è un `Option<T>`, _puoi_ assumere in sicurezza che il valore non sia null. Questa è stata una decisione di progettazione deliberata per Rust per limitare la pervasività di null e aumentare la sicurezza del codice Rust.

Quindi, come ottieni il valore `T` fuori da una variante `Some` quando hai un valore di tipo `Option<T>` in modo da poter usare quel valore? L'enum `Option<T>` ha un gran numero di metodi che sono utili in una varietà di situazioni; puoi consultarli nella [sua documentazione][docs]<!-- ignore -->. Diventare familiari con i metodi su `Option<T>` sarà estremamente utile nel tuo viaggio con Rust.

In generale, per usare un valore `Option<T>`, vuoi avere codice che gestirà ogni variante. Vuoi del codice che verrà eseguito solo quando hai un valore `Some(T)`, e questo codice è autorizzato a usare il `T` interno. Vuoi che altro codice venga eseguito solo se hai un valore `None`, e quel codice non ha un valore `T` disponibile. L'espressione `match` è una costrutto di flusso di controllo che fa esattamente questo quando usata con gli enum: eseguirà codice diverso a seconda di quale variante dell'enum ha, e quel codice può usare i dati all'interno del valore corrispondente.

{{#quiz ../quizzes/ch06-01-defining-an-enum.toml}}

[IpAddr]: https://doc.rust-lang.org/std/net/enum.IpAddr.html
[option]: https://doc.rust-lang.org/std/option/enum.Option.html
[docs]: https://doc.rust-lang.org/std/option/enum.Option.html
