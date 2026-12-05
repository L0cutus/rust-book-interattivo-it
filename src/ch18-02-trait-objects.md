<!-- Old headings. Do not remove or links may break. -->

<a id="using-trait-objects-that-allow-for-values-of-different-types"></a>

## Utilizzare gli oggetti trait per astrarre il comportamento condiviso {#using-trait-objects-to-abstract-over-shared-behavior}

Nel Capitolo 8, abbiamo menzionato che una limitazione dei vettori è che possono memorizzare elementi di un solo tipo. Abbiamo creato una soluzione alternativa nella Lista 8-9, dove abbiamo definito un enum `SpreadsheetCell` con varianti per contenere interi, numeri in virgola mobile e testo. Questo significava che potevamo memorizzare diversi tipi di dati in ogni cella e avere comunque un vettore che rappresentava una riga di celle. Questa è una soluzione perfettamente valida quando gli elementi intercambiabili sono un insieme fisso di tipi che conosciamo al momento della compilazione del codice.

Tuttavia, a volte vogliamo che gli utenti della nostra libreria possano estendere l'insieme di tipi validi in una particolare situazione. Per mostrare come potremmo raggiungere questo obiettivo, creeremo un esempio di strumento per l'interfaccia grafica utente (GUI) che scorre un elenco di elementi, chiamando il metodo `draw` su ciascuno per disegnarlo sullo schermo: una tecnica comune per gli strumenti GUI. Creeremo una crate di libreria chiamata `gui` che contiene la struttura di una libreria GUI. Questa crate potrebbe includere alcuni tipi da usare, come `Button` o `TextField`. Inoltre, gli utenti di `gui` vorranno creare i propri tipi che possono essere disegnati: ad esempio, un programmatore potrebbe aggiungere un `Image` e un altro un `SelectBox`.

Al momento della scrittura della libreria, non possiamo conoscere e definire tutti i tipi che altri programmatori potrebbero voler creare. Ma sappiamo che `gui` deve tenere traccia di molti valori di tipi diversi e deve chiamare un metodo `draw` su ciascuno di questi valori di tipo diverso. Non ha bisogno di sapere esattamente cosa accadrà quando chiamiamo il metodo `draw`, solo che il valore avrà quel metodo disponibile per noi da chiamare.

Per fare ciò in un linguaggio con ereditarietà, potremmo definire una classe chiamata `Component` che ha un metodo chiamato `draw`. Le altre classi, come `Button`, `Image` e `SelectBox`, erediterebbero da `Component` e quindi erediterebbero il metodo `draw`. Potrebbero ciascuna sovrascrivere il metodo `draw` per definire il proprio comportamento personalizzato, ma il framework potrebbe trattare tutti i tipi come se fossero istanze di `Component` e chiamare `draw` su di essi. Ma poiché Rust non ha l'ereditarietà, abbiamo bisogno di un altro modo per strutturare la libreria `gui` per consentire agli utenti di creare nuovi tipi compatibili con la libreria.

### Definire un trait per il comportamento comune {#defining-a-trait-for-common-behavior}

Per implementare il comportamento che vogliamo che `gui` abbia, definiremo un trait chiamato `Draw` che avrà un metodo chiamato `draw`. Poi, possiamo definire un vettore che accetta un oggetto trait. Un _oggetto trait_ punta sia a un'istanza di un tipo che implementa il nostro trait specificato sia a una tabella utilizzata per cercare i metodi del trait su quel tipo a runtime. Creiamo un oggetto trait specificando una sorta di puntatore, come un riferimento o un puntatore intelligente `Box<T>`, poi la parola chiave `dyn`, e infine specificando il trait rilevante. (Parleremo del motivo per cui gli oggetti trait devono usare un puntatore in ["Tipi di dimensione dinamica e il trait `Sized`"][dynamically-sized]<!-- ignore --> nel Capitolo 20.) Possiamo usare gli oggetti trait al posto di un tipo generico o concreto. Ovunque usiamo un oggetto trait, il sistema di tipi di Rust garantirà in fase di compilazione che qualsiasi valore usato in quel contesto implementi il trait dell'oggetto trait. Di conseguenza, non abbiamo bisogno di conoscere tutti i possibili tipi in fase di compilazione.

Abbiamo menzionato che, in Rust, evitiamo di chiamare struct ed enum "oggetti" per distinguerli dagli oggetti di altri linguaggi. In un struct o enum, i dati nei campi del struct e il comportamento nei blocchi `impl` sono separati, mentre in altri linguaggi, i dati e il comportamento combinati in un unico concetto sono spesso etichettati come un oggetto. Gli oggetti trait differiscono dagli oggetti di altri linguaggi in quanto non possiamo aggiungere dati a un oggetto trait. Gli oggetti trait non sono così generalmente utili come gli oggetti di altri linguaggi: il loro scopo specifico è consentire l'astrazione attraverso il comportamento comune.

La Lista 18-3 mostra come definire un trait chiamato `Draw` con un metodo chiamato `draw`.

<Listing number="18-3" file-name="src/lib.rs" caption="Definizione del trait `Draw`">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-03/src/lib.rs}}
```

</Listing>

Questa sintassi dovrebbe sembrarti familiare dalle nostre discussioni su come definire i trait nel Capitolo 10. Segue una nuova sintassi: la Lista 18-4 definisce un struct chiamato `Screen` che contiene un vettore chiamato `components`. Questo vettore è di tipo `Box<dyn Draw>`, che è un oggetto trait; è un sostituto per qualsiasi tipo all'interno di un `Box` che implementa il trait `Draw`.

<Listing number="18-4" file-name="src/lib.rs" caption="Definizione del struct `Screen` con un campo `components` che contiene un vettore di oggetti trait che implementano il trait `Draw`">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-04/src/lib.rs:here}}
```

</Listing>

Sul struct `Screen`, definiremo un metodo chiamato `run` che chiamerà il metodo `draw` su ciascuno dei suoi `components`, come mostrato nella Lista 18-5.

<Listing number="18-5" file-name="src/lib.rs" caption="Un metodo `run` su `Screen` che chiama il metodo `draw` su ogni componente">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-05/src/lib.rs:here}}
```

</Listing>

Questo funziona in modo diverso rispetto alla definizione di un struct che utilizza un parametro di tipo generico con vincoli di trait. Un parametro di tipo generico può essere sostituito con solo un tipo concreto alla volta, mentre gli oggetti trait consentono a più tipi concreti di sostituirsi all'oggetto trait a runtime. Ad esempio, avremmo potuto definire il struct `Screen` usando un tipo generico e un vincolo di trait, come nella Lista 18-6.

<Listing number="18-6" file-name="src/lib.rs" caption="Un'implementazione alternativa del struct `Screen` e del suo metodo `run` usando generici e vincoli di trait">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-06/src/lib.rs:here}}
```

</Listing>

Questo ci limita a un'istanza di `Screen` che ha un elenco di componenti tutti di tipo `Button` o tutti di tipo `TextField`. Se avrai solo collezioni omogenee, usare i generici e i vincoli di trait è preferibile perché le definizioni saranno monomorfizzate in fase di compilazione per usare i tipi concreti.

D'altra parte, con il metodo che usa gli oggetti trait, un'istanza di `Screen` può contenere un `Vec<T>` che contiene un `Box<Button>` così come un `Box<TextField>`. Vediamo come funziona questo, e poi parleremo delle implicazioni sulle prestazioni a runtime.

### Implementare il trait {#implementing-the-trait}

Ora aggiungeremo alcuni tipi che implementano il trait `Draw`. Forniremo il tipo `Button`. Di nuovo, implementare effettivamente una libreria GUI va oltre l'ambito di questo libro, quindi il metodo `draw` non avrà un'implementazione utile nel suo corpo. Per immaginare come potrebbe essere l'implementazione, un struct `Button` potrebbe avere campi per `width`, `height` e `label`, come mostrato nella Lista 18-7.

<Listing number="18-7" file-name="src/lib.rs" caption="Un struct `Button` che implementa il trait `Draw`">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-07/src/lib.rs:here}}
```

</Listing>

I campi `width`, `height` e `label` su `Button` differiranno dai campi su altri componenti; ad esempio, un tipo `TextField` potrebbe avere gli stessi campi più un campo `placeholder`. Ognuno dei tipi che vogliamo disegnare sullo schermo implementerà il trait `Draw` ma userà codice diverso nel metodo `draw` per definire come disegnare quel particolare tipo, come ha fatto `Button` qui (senza il codice GUI effettivo, come menzionato). Il tipo `Button`, ad esempio, potrebbe avere un ulteriore blocco `impl` contenente metodi relativi a ciò che accade quando un utente clicca sul pulsante. Questo tipo di metodi non si applicherà a tipi come `TextField`.

Se qualcuno che usa la nostra libreria decide di implementare un struct `SelectBox` che ha campi `width`, `height` e `options`, implementerebbe anche il trait `Draw` sul tipo `SelectBox`, come mostrato nella Lista 18-8.

<Listing number="18-8" file-name="src/main.rs" caption="Un'altra crate che usa `gui` e implementa il trait `Draw` su un struct `SelectBox`">

```rust,ignore
{{#rustdoc_include ../listings/ch18-oop/listing-18-08/src/main.rs:here}}
```

</Listing>

### Usare il trait {#using-the-trait}

L'utente della nostra libreria può ora scrivere la sua funzione `main` per creare un'istanza di `Screen`. All'istanza di `Screen`, può aggiungere un `SelectBox` e un `Button` mettendoli ciascuno in un `Box<T>` per diventare un oggetto trait. Può quindi chiamare il metodo `run` sull'istanza di `Screen`, che chiamerà `draw` su ciascuno dei componenti. La Lista 18-9 mostra questa implementazione.

<Listing number="18-9" file-name="src/main.rs" caption="Usare gli oggetti trait per memorizzare valori di tipi diversi che implementano lo stesso trait">

```rust,ignore
{{#rustdoc_include ../listings/ch18-oop/listing-18-09/src/main.rs:here}}
```

</Listing>

Quando abbiamo scritto la libreria, non sapevamo che qualcuno avrebbe potuto aggiungere il tipo `SelectBox`, ma la nostra implementazione di `Screen` è stata in grado di operare sul nuovo tipo e disegnarlo perché `SelectBox` implementa il trait `Draw`, il che significa che implementa il metodo `draw`.

Questo concetto—di essere interessati solo ai messaggi a cui un valore risponde piuttosto che al tipo concreto del valore—è simile al concetto di _duck typing_ nei linguaggi tipati dinamicamente: se cammina come un'anatra e quacchera come un'anatra, allora deve essere un'anatra! Nell'implementazione di `run` su `Screen` nella Lista 18-5, `run` non ha bisogno di sapere qual è il tipo concreto di ogni componente. Non controlla se un componente è un'istanza di `Button` o di `SelectBox`, chiama semplicemente il metodo `draw` sul componente. Specificando `Box<dyn Draw>` come tipo dei valori nel vettore `components`, abbiamo definito `Screen` in modo che richieda valori su cui possiamo chiamare il metodo `draw`.

Il vantaggio di usare gli oggetti trait e il sistema di tipi di Rust per scrivere codice simile al codice che usa il duck typing è che non dobbiamo mai controllare se un valore implementa un particolare metodo a runtime o preoccuparci di ottenere errori se un valore non implementa un metodo ma lo chiamiamo comunque. Rust non compilerà il nostro codice se i valori non implementano i trait di cui gli oggetti trait hanno bisogno.

Ad esempio, la Lista 18-10 mostra cosa succede se proviamo a creare uno `Screen` con una `String` come componente.

<Listing number="18-10" file-name="src/main.rs" caption="Tentativo di usare un tipo che non implementa il trait dell'oggetto trait">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch18-oop/listing-18-10/src/main.rs}}
```

</Listing>

Otterremo questo errore perché `String` non implementa il trait `Draw`:

```console
{{#include ../listings/ch18-oop/listing-18-10/output.txt}}
```

Questo errore ci fa sapere che o stiamo passando qualcosa a `Screen` che non intendevamo passare e quindi dovremmo passare un tipo diverso, o dovremmo implementare `Draw` su `String` in modo che `Screen` sia in grado di chiamare `draw` su di esso.

<!-- BEGIN INTERVENTION: cce62358-5291-4eb3-84d6-fbc570873ee3 -->

### Oggetti trait e inferenza dei tipi {#trait-objects-and-type-inference}

Uno svantaggio dell'uso degli oggetti trait è come interagiscono con l'inferenza dei tipi. Ad esempio, considera l'inferenza dei tipi per `Vec<T>`. Quando `T` non è un oggetto trait, a Rust basta conoscere il tipo di un singolo elemento nel vettore per inferire `T`. Quindi un vettore vuoto causa un errore di inferenza dei tipi:

```rust,ignore,does_not_compile
# fn main() {
let v = vec![];
// error[E0282]: type annotations needed for `Vec<T>`
# }
```

Ma aggiungere un elemento consente a Rust di inferire il tipo del vettore:

```rust,ignore
# fn main() {
let v = vec!["Hello world"];
// ok, v : Vec<&str>
# }
```

L'inferenza dei tipi è più complicata per gli oggetti trait. Ad esempio, supponiamo di aver provato a fattorizzare l'array `components` nella Lista 18-9 in una variabile separata, così:

```rust,ignore,does_not_compile
fn main() {
    let components = vec![
        Box::new(SelectBox { /* .. */ }),
        Box::new(Button { /* .. */ }),
    ];
    let screen = Screen { components };
    screen.run();
}
```

<span class="caption">Lista 18-11: Fattorizzare l'array dei componenti causa un errore di tipo</span>

Questo refactoring fa sì che il programma non compili più! Il compilatore rifiuta questo programma con il seguente errore:

```text
error[E0308]: mismatched types
   --> test.rs:55:14
    |
55  |       Box::new(Button {
    |  _____--------_^
    | |     |
    | |     arguments to this function are incorrect
56  | |       width: 50,
57  | |       height: 10,
58  | |       label: String::from("OK"),
59  | |     }),
    | |_____^ expected `SelectBox`, found `Button`
```

Nella Lista 18-09, il compilatore capisce che il vettore `components` deve avere il tipo `Vec<Box<dyn Draw>>` perché è specificato nella definizione del struct `Screen`. Ma nella Lista 18-11, il compilatore perde quell'informazione nel punto in cui `components` è definito. Per risolvere il problema, devi dare un indizio all'algoritmo di inferenza dei tipi. Questo può essere fatto tramite un cast esplicito su qualsiasi elemento del vettore, così:

```rust,ignore
let components = vec![
    Box::new(SelectBox { /* .. */ }) as Box<dyn Draw>,
    Box::new(Button { /* .. */ }),
];
```

Oppure può essere fatto tramite un'annotazione di tipo sul binding let, così:

```rust,ignore
let components: Vec<Box<dyn Draw>> = vec![
    Box::new(SelectBox { /* .. */ }),
    Box::new(Button { /* .. */ }),
];
```

In generale, è bene essere consapevoli che l'uso degli oggetti trait può causare un'esperienza di sviluppo peggiore per i client dell'API nel caso dell'inferenza dei tipi.

<!-- END INTERVENTION: cce62358-5291-4eb3-84d6-fbc570873ee3 -->


<!-- Old headings. Do not remove or links may break. -->

<a id="trait-objects-perform-dynamic-dispatch"></a>

### Eseguire il dispatch dinamico {#performing-dynamic-dispatch}

Ricorda in ["Prestazioni del codice che usa i generici"][performance-of-code-using-generics]<!-- ignore --> nel Capitolo 10 la nostra discussione sul processo di monomorfizzazione eseguito sui generici dal compilatore: il compilatore genera implementazioni non generiche di funzioni e metodi per ogni tipo concreto che usiamo al posto di un parametro di tipo generico. Il codice risultante dalla monomorfizzazione sta facendo _dispatch statico_, che è quando il compilatore sa quale metodo stai chiamando in fase di compilazione. Questo è in opposizione al _dispatch dinamico_, che è quando il compilatore non può dire in fase di compilazione quale metodo stai chiamando. Nei casi di dispatch dinamico, il compilatore emette codice che a runtime saprà quale metodo chiamare.

Quando usiamo gli oggetti trait, Rust deve usare il dispatch dinamico. Il compilatore non conosce tutti i tipi che potrebbero essere usati con il codice che usa gli oggetti trait, quindi non sa quale metodo implementato su quale tipo chiamare. Invece, a runtime, Rust usa i puntatori all'interno dell'oggetto trait per sapere quale metodo chiamare. Questa ricerca comporta un costo a runtime che non si verifica con il dispatch statico. Il dispatch dinamico impedisce anche al compilatore di scegliere di inlineare il codice di un metodo, il che a sua volta impedisce alcune ottimizzazioni, e Rust ha alcune regole su dove puoi e non puoi usare il dispatch dinamico, chiamate _compatibilità dyn_. Quelle regole vanno oltre l'ambito di questa discussione, ma puoi leggere di più su di esse [nella reference][dyn-compatibility]<!-- ignore -->. Tuttavia, abbiamo ottenuto una flessibilità extra nel codice che abbiamo scritto nella Lista 18-5 e siamo stati in grado di supportare nella Lista 18-9, quindi è un compromesso da considerare.

{{#quiz ../quizzes/ch17-02-trait-objects.toml}}

[performance-of-code-using-generics]: ch10-01-syntax.html#performance-of-code-using-generics
[dynamically-sized]: ch20-03-advanced-types.html#dynamically-sized-types-and-the-sized-trait
[dyn-compatibility]: https://doc.rust-lang.org/reference/items/traits.html#dyn-compatibility
