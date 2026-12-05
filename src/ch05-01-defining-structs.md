## Definire e istanziare gli struct {#defining-and-instantiating-structs}

Gli struct sono simili alle tuple, discusse nella sezione ["Il tipo Tuple"][tuples]<!--
ignore -->, in quanto entrambi contengono più valori correlati. Come le tuple, le parti di uno struct possono essere di tipi diversi. A differenza delle tuple, in uno struct si assegna un nome a ogni parte dei dati, in modo che sia chiaro cosa rappresentano i valori. Aggiungere questi nomi rende gli struct più flessibili delle tuple: non è necessario fare affidamento sull'ordine dei dati per specificare o accedere ai valori di un'istanza.

Per definire uno struct, si usa la parola chiave `struct` e si dà un nome all'intero struct. Il nome dello struct dovrebbe descrivere il significato delle parti dei dati raggruppate insieme. Quindi, all'interno delle parentesi graffe, si definiscono i nomi e i tipi delle parti dei dati, che chiamiamo _campi_. Ad esempio, la Lista 5-1 mostra uno struct che memorizza informazioni su un account utente.

<Listing number="5-1" file-name="src/main.rs" caption="Definizione di uno struct `User`">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-01/src/main.rs:here}}
```

</Listing>

Per usare uno struct dopo averlo definito, si crea un'_istanza_ di quello struct specificando valori concreti per ciascuno dei campi. Si crea un'istanza indicando il nome dello struct e aggiungendo parentesi graffe contenenti coppie _`chiave: valore`_, dove le chiavi sono i nomi dei campi e i valori sono i dati che si vogliono memorizzare in quei campi. Non è necessario specificare i campi nello stesso ordine in cui sono stati dichiarati nello struct. In altre parole, la definizione dello struct è come un modello generale per il tipo, e le istanze riempiono quel modello con dati particolari per creare valori del tipo. Ad esempio, possiamo dichiarare un utente particolare come mostrato nella Lista 5-2.

```aquascope,interpreter
#struct User {
#    active: bool,
#    username: String,
#    email: String,
#    sign_in_count: u64,
#}
fn main() {
    let user1 = User {
        email: String::from("someone@example.com"),
        username: String::from("someusername123"),
        active: true,
        sign_in_count: 1,
    };`[]`
}
```

Per ottenere un valore specifico da uno struct, usiamo la notazione a punto. Ad esempio, per accedere all'indirizzo email di questo utente, usiamo `user1.email`. Se l'istanza è mutabile, possiamo modificare un valore usando la notazione a punto e assegnando a un campo specifico. La Lista 5-3 mostra come cambiare il valore nel campo `email` di un'istanza `User` mutabile.

```aquascope,interpreter
#struct User {
#    active: bool,
#    username: String,
#    email: String,
#    sign_in_count: u64,
#}
fn main() {
    let mut user1 = User {
        email: String::from("someone@example.com"),
        username: String::from("someusername123"),
        active: true,
        sign_in_count: 1,
    };`[]`

    user1.email = String::from("anotheremail@example.com");`[]`
}
```

Nota che l'intera istanza deve essere mutabile; Rust non ci permette di marcare solo alcuni campi come mutabili. Come per qualsiasi espressione, possiamo costruire una nuova istanza dello struct come ultima espressione nel corpo della funzione per restituire implicitamente quella nuova istanza.

La Lista 5-4 mostra una funzione `build_user` che restituisce un'istanza `User` con l'email e il nome utente forniti. Il campo `active` assume il valore `true`, e `sign_in_count` assume il valore `1`.

<Listing number="5-4" file-name="src/main.rs" caption="Una funzione `build_user` che accetta un'email e un nome utente e restituisce un'istanza `User`">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-04/src/main.rs:here}}
```

</Listing>

Ha senso nominare i parametri della funzione con lo stesso nome dei campi dello struct, ma dover ripetere i nomi dei campi `email` e `username` e le variabili è un po' noioso. Se lo struct avesse più campi, ripetere ogni nome sarebbe ancora più fastidioso. Per fortuna, esiste una scorciatoia conveniente!

<!-- Old headings. Do not remove or links may break. -->

<a id="using-the-field-init-shorthand-when-variables-and-fields-have-the-same-name"></a>

### Usare la scorciatoia per l'inizializzazione dei campi {#using-the-field-init-shorthand}

Poiché i nomi dei parametri e i nomi dei campi dello struct sono esattamente gli stessi nella Lista 5-4, possiamo usare la sintassi di _scorciatoia per l'inizializzazione dei campi_ per riscrivere `build_user` in modo che si comporti esattamente allo stesso modo ma senza la ripetizione di `username` e `email`, come mostrato nella Lista 5-5.

<Listing number="5-5" file-name="src/main.rs" caption="Una funzione `build_user` che usa la scorciatoia per l'inizializzazione dei campi perché i parametri `username` e `email` hanno lo stesso nome dei campi dello struct">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-05/src/main.rs:here}}
```

</Listing>

Qui stiamo creando una nuova istanza dello struct `User`, che ha un campo chiamato `email`. Vogliamo impostare il valore del campo `email` sul valore del parametro `email` della funzione `build_user`. Poiché il campo `email` e il parametro `email` hanno lo stesso nome, dobbiamo scrivere solo `email` invece di `email: email`.

<!-- Old headings. Do not remove or links may break. -->

<a id="creating-instances-from-other-instances-with-struct-update-syntax"></a>

### Creare istanze con la sintassi di aggiornamento dello struct {#creating-instances-with-struct-update-syntax}

Spesso è utile creare una nuova istanza di uno struct che includa la maggior parte dei valori di un'altra istanza dello stesso tipo, ma ne modifichi alcuni. Puoi farlo usando la sintassi di aggiornamento dello struct.

Prima, nella Lista 5-6, mostriamo come creare una nuova istanza `User` in `user2` nel modo normale, senza la sintassi di aggiornamento. Impostiamo un nuovo valore per `email` ma per il resto usiamo gli stessi valori di `user1` che abbiamo creato nella Lista 5-2.

```aquascope,interpreter
#struct User {
#    active: bool,
#    username: String,
#    email: String,
#    sign_in_count: u64,
#}
fn main() {
#   let user1 = User {
#      email: String::from("someone@example.com"),
#      username: String::from("someusername123"),
#      active: true,
#      sign_in_count: 1,
#   };
    // --snip--

    let user2 = User {
        active: user1.active,
        username: user1.username,
        email: String::from("another@example.com"),
        sign_in_count: user1.sign_in_count,
    };`[]`
}
```

<span class="caption">Lista 5-6: Creare una nuova istanza `User` usando tutti tranne uno dei valori di `user1`</span>

Usando la sintassi di aggiornamento dello struct, possiamo ottenere lo stesso effetto con meno codice, come mostrato nella Lista 5-7. La sintassi `..` specifica che i campi rimanenti non impostati esplicitamente dovrebbero avere lo stesso valore dei campi nell'istanza fornita.

<Listing number="5-7" file-name="src/main.rs" caption="Usare la sintassi di aggiornamento dello struct per impostare un nuovo valore `email` per un'istanza `User` ma usare il resto dei valori da `user1`">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-07/src/main.rs:here}}
```

</Listing>

Il codice nella Lista 5-7 crea anche un'istanza in `user2` che ha un valore diverso per `email` ma ha gli stessi valori per i campi `username`, `active` e `sign_in_count` di `user1`. `..user1` deve venire per ultimo per specificare che i campi rimanenti dovrebbero ottenere i loro valori dai campi corrispondenti in `user1`, ma possiamo scegliere di specificare i valori per quanti campi vogliamo in qualsiasi ordine, indipendentemente dall'ordine dei campi nella definizione dello struct.

Nota che la sintassi di aggiornamento dello struct usa `=` come un'assegnazione; questo perché sposta i dati, proprio come abbiamo visto nella sezione ["Cos'è l'ownership?"][move]<!-- ignore -->. In questo esempio, dopo aver creato `user2`, `user1` è parzialmente invalidato perché la `String` nel campo `username` di `user1` è stata spostata in `user2`. Se avessimo dato a `user2` nuovi valori `String` per entrambi `email` e `username`, e quindi usato solo i valori `active` e `sign_in_count` da `user1`, allora `user1` sarebbe ancora pienamente valido dopo la creazione di `user2`. I tipi di `active` e `sign_in_count` sono tipi che implementano il trait `Copy`, quindi si applicherebbe il comportamento discusso nella sezione ["Copiare vs. Spostare fuori da una Collezione"][copy]<!-- ignore -->.

<!-- Old headings. Do not remove or links may break. -->

<a id="using-tuple-structs-without-named-fields-to-create-different-types"></a>

### Creare tipi diversi con gli struct tuple {#creating-different-types-with-tuple-structs}

Rust supporta anche gli struct che sembrano simili alle tuple, chiamati _struct tuple_. Gli struct tuple hanno il significato aggiuntivo fornito dal nome dello struct ma non hanno nomi associati ai loro campi; piuttosto, hanno solo i tipi dei campi. Gli struct tuple sono utili quando si vuole dare un nome all'intera tupla e renderla un tipo diverso da altre tuple, e quando nominare ogni campo come in uno struct normale sarebbe prolisso o ridondante.

Per definire uno struct tuple, inizia con la parola chiave `struct` e il nome dello struct seguito dai tipi nella tupla. Ad esempio, qui definiamo e usiamo due struct tuple chiamati `Color` e `Point`:

<Listing file-name="src/main.rs">

```aquascope,interpreter
struct Color(i32, i32, i32);
struct Point(i32, i32, i32);

fn main() {
    let black = Color(0, 0, 0);
    let origin = Point(0, 0, 0);`[]`
}
```

</Listing>

Nota che i valori `black` e `origin` sono di tipi diversi perché sono istanze di struct tuple diversi. Ogni struct che definisci è un tipo a sé stante, anche se i campi all'interno dello struct potrebbero avere gli stessi tipi. Ad esempio, una funzione che accetta un parametro di tipo `Color` non può accettare un `Point` come argomento, anche se entrambi i tipi sono composti da tre valori `i32`. Altrimenti, le istanze degli struct tuple sono simili alle tuple in quanto puoi destrutturarle nei loro singoli pezzi, e puoi usare un `.` seguito dall'indice per accedere a un valore individuale. A differenza delle tuple, gli struct tuple richiedono di nominare il tipo dello struct quando li destrutturi. Ad esempio, scriveremmo `let Point(x, y, z) = origin;` per destrutturare i valori nel punto `origin` in variabili chiamate `x`, `y` e `z`.

<!-- Old headings. Do not remove or links may break. -->

<a id="unit-like-structs-without-any-fields"></a>

### Definire struct simili a unit {#defining-unit-like-structs}

Puoi anche definire struct che non hanno campi! Questi sono chiamati _struct simili a unit_ perché si comportano in modo simile a `()`, il tipo unit che abbiamo menzionato nella sezione ["Il tipo Tuple"][tuples]<!-- ignore -->. Gli struct simili a unit possono essere utili quando hai bisogno di implementare un trait su un certo tipo ma non hai dati che vuoi memorizzare nel tipo stesso. Discuteremo i trait nel Capitolo 10. Ecco un esempio di dichiarazione e istanziazione di uno struct unit chiamato `AlwaysEqual`:

```aquascope,interpreter
struct AlwaysEqual;

fn main() {
    let subject = AlwaysEqual;`[]`
}
```

Per definire `AlwaysEqual`, usiamo la parola chiave `struct`, il nome che vogliamo, e poi un punto e virgola. Non servono parentesi graffe o tonde! Quindi, possiamo ottenere un'istanza di `AlwaysEqual` nella variabile `subject` in modo simile: usando il nome che abbiamo definito, senza parentesi graffe o tonde. Immagina che in seguito implementeremo un comportamento per questo tipo tale che ogni istanza di `AlwaysEqual` sia sempre uguale a ogni istanza di qualsiasi altro tipo, forse per avere un risultato noto per scopi di test. Non avremmo bisogno di alcun dato per implementare quel comportamento! Vedrai nel Capitolo 10 come definire i trait e implementarli su qualsiasi tipo, inclusi gli struct simili a unit.

> ### Ownership dei dati dello struct {#ownership-of-struct-data}
>
> Nella definizione dello struct `User` nella Lista 5-1, abbiamo usato il tipo `String` posseduto piuttosto che il tipo slice di stringa `&str`. Questa è una scelta deliberata perché vogliamo che ogni istanza di questo struct possieda tutti i suoi dati e che quei dati siano validi finché l'intero struct è valido.
>
> È anche possibile che gli struct memorizzino riferimenti a dati posseduti da qualcos'altro, ma farlo richiede l'uso dei _lifetime_, una caratteristica di Rust che discuteremo nel Capitolo 10. I lifetime assicurano che i dati referenziati da uno struct siano validi finché lo struct è. Supponiamo che tu provi a memorizzare un riferimento in uno struct senza specificare i lifetime, come il seguente in *src/main.rs*; questo non funzionerà:
>
> <Listing file-name="src/main.rs">
>
> <!-- CAN'T EXTRACT SEE https://github.com/rust-lang/mdBook/issues/1127 -->
>
> ```rust,ignore,does_not_compile
> struct User {
>     active: bool,
>     username: &str,
>     email: &str,
>     sign_in_count: u64,
> }
>
> fn main() {
>     let user1 = User {
>         active: true,
>         username: "someusername123",
>         email: "someone@example.com",
>         sign_in_count: 1,
>     };
> }
> ```
>
> </Listing>
>
> Il compiler si lamenterà che ha bisogno di specificatori di lifetime:
>
> ```console
> $ cargo run
>    Compiling structs v0.1.0 (file:///projects/structs)
> error[E0106]: missing lifetime specifier
>  --> src/main.rs:3:15
>   |
> 3 |     username: &str,
>   |               ^ expected named lifetime parameter
>   |
> help: consider introducing a named lifetime parameter
>   |
> 1 ~ struct User<'a> {
> 2 |     active: bool,
> 3 ~     username: &'a str,
>   |
>
> error[E0106]: missing lifetime specifier
>  --> src/main.rs:4:12
>   |
> 4 |     email: &str,
>   |            ^ expected named lifetime parameter
>   |
> help: consider introducing a named lifetime parameter
>   |
> 1 ~ struct User<'a> {
> 2 |     active: bool,
> 3 |     username: &str,
> 4 ~     email: &'a str,
>   |
>
> For more information about this error, try `rustc --explain E0106`.
> error: could not compile `structs` (bin "structs") due to 2 previous errors
> ```
>
> Nel Capitolo 10, discuteremo come correggere questi errori in modo da poter memorizzare riferimenti negli struct, ma per ora correggeremo errori come questi usando tipi posseduti come `String` invece di riferimenti come `&str`.

### Prendere in prestito i campi di uno struct {#borrowing-fields-of-a-struct}

Simile alla nostra discussione in ["Campi di tuple diversi"][differentfields], il borrow checker di Rust traccerà i permessi di ownership sia a livello di struct che a livello di campo. Ad esempio, se prendiamo in prestito un campo `x` di una struttura `Point`, allora sia `p` che `p.x` perdono temporaneamente i loro permessi (ma non `p.y`):

```aquascope,permissions,stepper,boundaries
#fn main() {
struct Point { x: i32, y: i32 }

let mut p = Point { x: 0, y: 0 };`(focus,paths:p)`
let x = &mut p.x;`(focus,paths:p)`
*x += 1;`(focus,paths:p)`
println!("{}, {}", p.x, p.y);
#}
```

Di conseguenza, se proviamo a usare `p` mentre `p.x` è preso in prestito in modo mutabile come questo:

```aquascope,permissions,stepper,boundaries,shouldFail
struct Point { x: i32, y: i32 }

fn print_point(p: &Point) {
    println!("{}, {}", p.x, p.y);
}

fn main() {
    let mut p = Point { x: 0, y: 0 };`(focus,paths:p)`
    let x = &mut p.x;`(focus,paths:p)`
    print_point(&p);`{}`
    *x += 1;`(focus,paths:p)`
}
```

Allora il compiler rifiuterà il nostro programma con il seguente errore:

```text
error[E0502]: cannot borrow `p` as immutable because it is also borrowed as mutable
  --> test.rs:10:17
   |
9  |     let x = &mut p.x;
   |             -------- mutable borrow occurs here
10 |     print_point(&p);
   |                 ^^ immutable borrow occurs here
11 |     *x += 1;
   |     ------- mutable borrow later used here
```

Più in generale, se incontri un errore di ownership che coinvolge uno struct, dovresti considerare quali campi della tua struttura dovrebbero essere presi in prestito con quali permessi. Ma tieni presente i limiti del borrow checker, poiché Rust a volte potrebbe assumere che più campi siano presi in prestito di quanto non lo siano realmente.

{{#quiz ../quizzes/ch05-01-structs.toml}}


<!-- manual-regeneration
for the error above
after running update-rustc.sh:
pbcopy < listings/ch05-using-structs-to-structure-related-data/no-listing-02-reference-in-struct/output.txt
paste above
add `> ` before every line -->

[tuples]: ch03-02-data-types.html#the-tuple-type
[move]: ch04-01-what-is-ownership.html
[copy]: ch04-03-fixing-ownership-errors.html#fixing-an-unsafe-program-copying-vs-moving-out-of-a-collection
[differentfields]: ch04-03-fixing-ownership-errors.html#fixing-a-safe-program-mutating-different-tuple-fields
