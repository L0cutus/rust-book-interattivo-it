## Validare i riferimenti con i lifetime {#validating-references-with-lifetimes}

I lifetime sono un altro tipo di generico che abbiamo già utilizzato. Invece di garantire che un tipo abbia il comportamento desiderato, i lifetime assicurano che i riferimenti siano validi per tutto il tempo in cui ne abbiamo bisogno.

Un dettaglio che non abbiamo discusso nella sezione ["Riferimenti e prestito (borrowing)"][references-and-borrowing]<!-- ignore --> del Capitolo 4 è che ogni riferimento in Rust ha un lifetime, che è l'ambito (scope) per cui quel riferimento è valido. La maggior parte delle volte, i lifetime sono impliciti e dedotti, proprio come la maggior parte delle volte i tipi sono dedotti. Siamo obbligati ad annotare i tipi solo quando sono possibili più tipi. Allo stesso modo, dobbiamo annotare i lifetime quando i lifetime dei riferimenti potrebbero essere correlati in diversi modi. Rust ci richiede di annotare le relazioni utilizzando parametri di lifetime generici per garantire che i riferimenti effettivi utilizzati a runtime saranno sicuramente validi.

Annotare i lifetime non è nemmeno un concetto che la maggior parte degli altri linguaggi di programmazione possiede, quindi sembrerà insolito. Sebbene non tratteremo i lifetime nella loro interezza in questo capitolo, discuteremo i modi comuni in cui potresti incontrare la sintassi dei lifetime in modo da poter prendere confidenza con il concetto.

<!-- Old headings. Do not remove or links may break. -->

<a id="preventing-dangling-references-with-lifetimes"></a>

### Riferimenti pendenti (Dangling References) {#dangling-references}

L'obiettivo principale dei lifetime è prevenire i riferimenti pendenti, che, se fossero permessi, causerebbero un programma che fa riferimento a dati diversi da quelli a cui dovrebbe riferirsi. Considera il programma nella Lista 10-16, che ha un ambito esterno e un ambito interno.

<!-- TODO(aquascope): support for nested scopes -->
<Listing number="10-16" caption="Un tentativo di usare un riferimento il cui valore è uscito dall'ambito">

```rust,ignore,does_not_compile
fn main() {
    let r;

    {
        let x = 5;
        r = &x;
    }

    println!("r: {}", r);
}
```

</Listing>

> Nota: Gli esempi nelle Liste 10-16, 10-17 e 10-23 dichiarano variabili senza assegnare loro un valore iniziale, quindi il nome della variabile esiste nell'ambito esterno. A prima vista, questo potrebbe sembrare in conflitto con il fatto che Rust non abbia valori null. Tuttavia, se proviamo a usare una variabile prima di darle un valore, otterremo un errore in fase di compilazione, il che mostra che effettivamente Rust non consente valori null.

L'ambito esterno dichiara una variabile chiamata `r` senza valore iniziale, e l'ambito interno dichiara una variabile chiamata `x` con il valore iniziale di `5`. All'interno dell'ambito interno, tentiamo di impostare il valore di `r` come un riferimento a `x`. Poi, l'ambito interno termina, e noi tentiamo di stampare il valore in `r`. Questo codice non compila, perché il valore a cui `r` fa riferimento è uscito dall'ambito prima che provassimo a usarlo. Ecco il messaggio di errore:

```console
{{#include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-16/output.txt}}
```

Il messaggio di errore dice che la variabile `x` "non vive abbastanza a lungo". La ragione è che `x` sarà fuori dall'ambito quando l'ambito interno termina alla riga 7. Ma `r` è ancora valido per l'ambito esterno; poiché il suo ambito è più grande, diciamo che "vive più a lungo". Se Rust permettesse a questo codice di funzionare, `r` farebbe riferimento a memoria che è stata deallocata quando `x` è uscito dall'ambito, e qualsiasi cosa tentassimo di fare con `r` non funzionerebbe correttamente. Quindi, come determina Rust che questo codice è non valido? Usa il borrow checker.

### Il Borrow Checker assicura che i dati sopravvivano ai loro riferimenti {#the-borrow-checker-ensures-data-outlives-its-references}

Il compilatore Rust ha un _borrow checker_ che confronta gli ambiti per determinare se tutti i prestiti sono validi. La Lista 10-17 mostra lo stesso codice della Lista 10-16 ma con annotazioni che mostrano i lifetime delle variabili.

<Listing number="10-17" caption="Annotazioni dei lifetime di `r` e `x`, chiamati `'a` e `'b`, rispettivamente">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-17/src/main.rs}}
```

</Listing>

Qui, abbiamo annotato il lifetime di `r` con `'a` e il lifetime di `x` con `'b`. Come puoi vedere, il blocco interno `'b` è molto più piccolo del blocco di lifetime esterno `'a`. In fase di compilazione, Rust confronta la dimensione dei due lifetime e vede che `r` ha un lifetime di `'a` ma fa riferimento a memoria con un lifetime di `'b`. Il programma viene rifiutato perché `'b` è più corto di `'a`: il soggetto del riferimento non vive tanto a lungo quanto il riferimento.

La Lista 10-18 corregge il codice in modo che non abbia un riferimento pendente e compila senza errori.

<Listing number="10-18" caption="Un riferimento valido perché i dati hanno un lifetime più lungo del riferimento">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-18/src/main.rs}}
```

</Listing>

Qui, `x` ha il lifetime `'b`, che in questo caso è più grande di `'a`. Questo significa che `r` può fare riferimento a `x` perché Rust sa che il riferimento in `r` sarà sempre valido mentre `x` è valido.

Ora che sai dove sono i lifetime dei riferimenti e come Rust analizza i lifetime per garantire che i riferimenti saranno sempre validi, esploriamo i lifetime generici nei parametri e nei valori restituiti delle funzioni.

### Lifetime generici nelle funzioni {#generic-lifetimes-in-functions}

Scriveremo una funzione che restituisce la più lunga di due slice di stringhe. Questa funzione prenderà due slice di stringhe e restituirà una singola slice di stringa. Dopo aver implementato la funzione `longest`, il codice nella Lista 10-19 dovrebbe stampare `The longest string is abcd`.

<Listing number="10-19" file-name="src/main.rs" caption="Una funzione `main` che chiama la funzione `longest` per trovare la più lunga di due slice di stringhe">

```rust,ignore
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-19/src/main.rs}}
```

</Listing>

Nota che vogliamo che la funzione prenda slice di stringhe, che sono riferimenti, piuttosto che stringhe, perché non vogliamo che la funzione `longest` prenda l'ownership dei suoi parametri. Fai riferimento a ["Slice di stringhe come parametri"][string-slices-as-parameters]<!-- ignore --> nel Capitolo 4 per una discussione più approfondita sul perché i parametri che usiamo nella Lista 10-19 sono quelli che vogliamo.

Se proviamo a implementare la funzione `longest` come mostrato nella Lista 10-20, non compila.

<Listing number="10-20" file-name="src/main.rs" caption="Un'implementazione della funzione `longest` che restituisce la più lunga di due slice di stringhe ma che non compila ancora">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-20/src/main.rs:here}}
```

</Listing>

Invece, otteniamo il seguente errore che parla di lifetime:

```console
{{#include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-20/output.txt}}
```

Il testo di aiuto rivela che il tipo restituito ha bisogno di un parametro di lifetime generico perché Rust non può dire se il riferimento restituito fa riferimento a `x` o a `y`. In realtà, non lo sappiamo nemmeno noi, perché il blocco `if` nel corpo di questa funzione restituisce un riferimento a `x` e il blocco `else` restituisce un riferimento a `y`!

Quando definiamo questa funzione, non conosciamo i valori concreti che verranno passati a questa funzione, quindi non sappiamo se il caso `if` o il caso `else` verrà eseguito. Non conosciamo nemmeno i lifetime concreti dei riferimenti che verranno passati, quindi non possiamo guardare gli ambiti come abbiamo fatto nelle Liste 10-17 e 10-18 per determinare se il riferimento che restituiamo sarà sempre valido. Il borrow checker non può determinarlo nemmeno lui, perché non sa come i lifetime di `x` e `y` si relazionano al lifetime del valore restituito. Per correggere questo errore, aggiungeremo parametri di lifetime generici che definiscono la relazione tra i riferimenti in modo che il borrow checker possa eseguire la sua analisi.

### Sintassi di annotazione dei lifetime {#lifetime-annotation-syntax}

Le annotazioni dei lifetime non cambiano quanto a lungo vivono i riferimenti. Piuttosto, descrivono le relazioni dei lifetime di più riferimenti tra loro senza influenzare i lifetime. Proprio come le funzioni possono accettare qualsiasi tipo quando la firma specifica un parametro di tipo generico, le funzioni possono accettare riferimenti con qualsiasi lifetime specificando un parametro di lifetime generico.

Le annotazioni dei lifetime hanno una sintassi leggermente insolita: i nomi dei parametri di lifetime devono iniziare con un apice (`'`) e sono solitamente tutti minuscoli e molto corti, come i tipi generici. La maggior parte delle persone usa il nome `'a` per la prima annotazione di lifetime. Mettiamo le annotazioni dei parametri di lifetime dopo il `&` di un riferimento, usando uno spazio per separare l'annotazione dal tipo del riferimento.

Ecco alcuni esempi: un riferimento a un `i32` senza parametro di lifetime, un riferimento a un `i32` che ha un parametro di lifetime chiamato `'a`, e un riferimento mutabile a un `i32` che ha anche il lifetime `'a`:

```rust,ignore
&i32        // a reference
&'a i32     // a reference with an explicit lifetime
&'a mut i32 // a mutable reference with an explicit lifetime
```

Una singola annotazione di lifetime da sola non ha molto significato, perché le annotazioni servono a dire a Rust come i parametri di lifetime generici di più riferimenti si relazionano tra loro. Esaminiamo come le annotazioni dei lifetime si relazionano tra loro nel contesto della funzione `longest`.

<!-- Old headings. Do not remove or links may break. -->

<a id="lifetime-annotations-in-function-signatures"></a>

### Nelle firme delle funzioni {#in-function-signatures}

Per usare le annotazioni dei lifetime nelle firme delle funzioni, dobbiamo dichiarare i parametri di lifetime generici dentro le parentesi angolari tra il nome della funzione e la lista dei parametri, proprio come abbiamo fatto con i parametri di tipo generico.

Vogliamo che la firma esprima il seguente vincolo: il riferimento restituito sarà valido finché entrambi i parametri sono validi. Questa è la relazione tra i lifetime dei parametri e il valore restituito. Chiameremo il lifetime `'a` e poi lo aggiungeremo a ogni riferimento, come mostrato nella Lista 10-21.

<Listing number="10-21" file-name="src/main.rs" caption="La definizione della funzione `longest` che specifica che tutti i riferimenti nella firma devono avere lo stesso lifetime `'a`">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-21/src/main.rs:here}}
```

</Listing>

Questo codice dovrebbe compilare e produrre il risultato che vogliamo quando lo usiamo con la funzione `main` nella Lista 10-19.

La firma della funzione ora dice a Rust che per un certo lifetime `'a`, la funzione prende due parametri, entrambi slice di stringhe che vivono almeno tanto a lungo quanto il lifetime `'a`. La firma della funzione dice anche a Rust che la slice di stringa restituita dalla funzione vivrà almeno tanto a lungo quanto il lifetime `'a`. In pratica, significa che il lifetime del riferimento restituito dalla funzione `longest` è lo stesso del più piccolo dei lifetime dei valori a cui fanno riferimento gli argomenti della funzione. Queste sono le relazioni che vogliamo che Rust usi quando analizza questo codice.

Ricorda, quando specifichiamo i parametri di lifetime in questa firma della funzione, non stiamo cambiando i lifetime di nessun valore passato o restituito. Piuttosto, stiamo specificando che il borrow checker dovrebbe rifiutare qualsiasi valore che non aderisce a questi vincoli. Nota che la funzione `longest` non ha bisogno di sapere esattamente quanto a lungo vivranno `x` e `y`, solo che un certo ambito può essere sostituito a `'a` che soddisferà questa firma.

Quando annotiamo i lifetime nelle funzioni, le annotazioni vanno nella firma della funzione, non nel corpo della funzione. Le annotazioni dei lifetime diventano parte del contratto della funzione, proprio come i tipi nella firma. Avere le firme delle funzioni che contengono il contratto dei lifetime significa che l'analisi che il compilatore Rust fa può essere più semplice. Se c'è un problema con il modo in cui una funzione è annotata o il modo in cui viene chiamata, gli errori del compilatore possono puntare alla parte del nostro codice e ai vincoli in modo più preciso. Se, invece, il compilatore Rust facesse più inferenze su quali intendevamo essere le relazioni dei lifetime, il compilatore potrebbe essere in grado di puntare solo a un uso del nostro codice molti passi lontano dalla causa del problema.

Quando passiamo riferimenti concreti a `longest`, il lifetime concreto che viene sostituito a `'a` è la parte dell'ambito di `x` che si sovrappone all'ambito di `y`. In altre parole, il lifetime generico `'a` otterrà il lifetime concreto che è uguale al più piccolo dei lifetime di `x` e `y`. Poiché abbiamo annotato il riferimento restituito con lo stesso parametro di lifetime `'a`, anche il riferimento restituito sarà valido per la lunghezza del più piccolo dei lifetime di `x` e `y`.

Diamo un'occhiata a come le annotazioni dei lifetime limitano la funzione `longest` passando riferimenti che hanno diversi lifetime concreti. La Lista 10-22 è un esempio semplice.

<Listing number="10-22" file-name="src/main.rs" caption="Usare la funzione `longest` con riferimenti a valori `String` che hanno diversi lifetime concreti">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-22/src/main.rs:here}}
```

</Listing>

In questo esempio, `string1` è valido fino alla fine dell'ambito esterno, `string2` è valido fino alla fine dell'ambito interno, e `result` fa riferimento a qualcosa che è valido fino alla fine dell'ambito interno. Esegui questo codice e vedrai che il borrow checker approva; compilerà e stamperà `The longest string is long string is long`.

Successivamente, proviamo un esempio che mostra che il lifetime del riferimento in `result` deve essere il più piccolo dei due argomenti. Sposteremo la dichiarazione della variabile `result` fuori dall'ambito interno ma lasceremo l'assegnazione del valore alla variabile `result` dentro l'ambito con `string2`. Poi, sposteremo la `println!` che usa `result` fuori dall'ambito interno, dopo che l'ambito interno è terminato. Il codice nella Lista 10-23 non compila.

<Listing number="10-23" file-name="src/main.rs" caption="Tentativo di usare `result` dopo che `string2` è uscito dall'ambito">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-23/src/main.rs:here}}
```

</Listing>

Quando proviamo a compilare questo codice, otteniamo questo errore:

```console
{{#include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-23/output.txt}}
```

L'errore mostra che perché `result` sia valido per l'istruzione `println!`, `string2` dovrebbe essere valido fino alla fine dell'ambito esterno. Rust lo sa perché abbiamo annotato i lifetime dei parametri della funzione e dei valori restituiti usando lo stesso parametro di lifetime `'a`.

Come esseri umani, possiamo guardare questo codice e vedere che `string1` è più lungo di `string2`, e quindi, `result` conterrà un riferimento a `string1`. Poiché `string1` non è ancora uscito dall'ambito, un riferimento a `string1` sarà ancora valido per l'istruzione `println!`. Tuttavia, il compilatore non può vedere che il riferimento è valido in questo caso. Abbiamo detto a Rust che il lifetime del riferimento restituito dalla funzione `longest` è lo stesso del più piccolo dei lifetime dei riferimenti passati. Pertanto, il borrow checker vieta il codice nella Lista 10-23 come potenzialmente avente un riferimento non valido.

Prova a progettare più esperimenti che variano i valori e i lifetime dei riferimenti passati alla funzione `longest` e come il riferimento restituito viene usato. Fai ipotesi su se i tuoi esperimenti supereranno o meno il borrow checker prima di compilare; poi, controlla se hai ragione!

{{#quiz ../quizzes/ch10-03-lifetimes-sec1.toml}}

<!-- Old headings. Do not remove or links may break. -->

<a id="thinking-in-terms-of-lifetimes"></a>

### Relazioni {#relationships}

Il modo in cui devi specificare i parametri di lifetime dipende da cosa fa la tua funzione. Per esempio, se cambiassimo l'implementazione della funzione `longest` per restituire sempre il primo parametro piuttosto che la slice di stringa più lunga, non avremmo bisogno di specificare un lifetime sul parametro `y`. Il seguente codice compila:

<Listing file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-08-only-one-reference-with-lifetime/src/main.rs:here}}
```

</Listing>

Abbiamo specificato un parametro di lifetime `'a` per il parametro `x` e il tipo restituito, ma non per il parametro `y`, perché il lifetime di `y` non ha alcuna relazione con il lifetime di `x` o il valore restituito.

Quando si restituisce un riferimento da una funzione, il parametro di lifetime per il tipo restituito deve corrispondere al parametro di lifetime di uno dei parametri. Se il riferimento restituito _non_ fa riferimento a uno dei parametri, deve fare riferimento a un valore creato all'interno di questa funzione. Tuttavia, questo sarebbe un riferimento pendente perché il valore uscirà dall'ambito alla fine della funzione. Considera questa implementazione tentata della funzione `longest` che non compila:

<Listing file-name="src/main.rs">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-09-unrelated-lifetime/src/main.rs:here}}
```

</Listing>

Qui, anche se abbiamo specificato un parametro di lifetime `'a` per il tipo restituito, questa implementazione fallirà la compilazione perché il lifetime del valore restituito non è correlato al lifetime dei parametri affatto. Ecco il messaggio di errore che otteniamo:

```console
{{#include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-09-unrelated-lifetime/output.txt}}
```

Il problema è che `result` esce dall'ambito e viene ripulito alla fine della funzione `longest`. Stiamo anche cercando di restituire un riferimento a `result` dalla funzione. Non c'è modo di specificare parametri di lifetime che cambierebbero il riferimento pendente, e Rust non ci permette di creare un riferimento pendente. In questo caso, la migliore soluzione sarebbe restituire un tipo di dati posseduto piuttosto che un riferimento in modo che la funzione chiamante sia poi responsabile della pulizia del valore.

In definitiva, la sintassi dei lifetime riguarda il collegare i lifetime di vari parametri e valori restituiti delle funzioni. Una volta collegati, Rust ha abbastanza informazioni per permettere operazioni sicure sulla memoria e vietare operazioni che creerebbero puntatori pendenti o violerebbero altrimenti la sicurezza della memoria.

<!-- Old headings. Do not remove or links may break. -->

<a id="lifetime-annotations-in-struct-definitions"></a>

### Nelle definizioni di struct {#in-struct-definitions}

Finora, le struct che abbiamo definito contenevano tutte tipi posseduti. Possiamo definire struct che contengono riferimenti, ma in quel caso, dovremmo aggiungere un'annotazione di lifetime su ogni riferimento nella definizione della struct. La Lista 10-24 ha una struct chiamata `ImportantExcerpt` che contiene una slice di stringa.

<Listing number="10-24" file-name="src/main.rs" caption="Una struct che contiene un riferimento, richiedendo un'annotazione di lifetime">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-24/src/main.rs}}
```

</Listing>

Questa struct ha il singolo campo `part` che contiene una slice di stringa, che è un riferimento. Come con i tipi di dati generici, dichiariamo il nome del parametro di lifetime generico dentro le parentesi angolari dopo il nome della struct in modo da poter usare il parametro di lifetime nel corpo della definizione della struct. Questa annotazione significa che un'istanza di `ImportantExcerpt` non può sopravvivere al riferimento che contiene nel suo campo `part`.

La funzione `main` qui crea un'istanza della struct `ImportantExcerpt` che contiene un riferimento alla prima frase della `String` posseduta dalla variabile `novel`. I dati in `novel` esistono prima che l'istanza di `ImportantExcerpt` venga creata. Inoltre, `novel` non esce dall'ambito fino a dopo che `ImportantExcerpt` esce dall'ambito, quindi il riferimento nell'istanza di `ImportantExcerpt` è valido.

### Elisione dei lifetime {#lifetime-elision}

Hai imparato che ogni riferimento ha un lifetime e che devi specificare i parametri di lifetime per le funzioni o le struct che usano riferimenti. Tuttavia, avevamo una funzione nella Lista 4-9, mostrata di nuovo nella Lista 10-25, che compilava senza annotazioni di lifetime.

<Listing number="10-25" file-name="src/lib.rs" caption="Una funzione che abbiamo definito nella Lista 4-9 che compilava senza annotazioni di lifetime, anche se il parametro e il tipo restituito sono riferimenti">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-25/src/main.rs:here}}
```

</Listing>

La ragione per cui questa funzione compila senza annotazioni di lifetime è storica: nelle prime versioni (pre-1.0) di Rust, questo codice non avrebbe compilato, perché ogni riferimento aveva bisogno di un lifetime esplicito. A quel tempo, la firma della funzione sarebbe stata scritta così:

```rust,ignore
fn first_word<'a>(s: &'a str) -> &'a str {
```

Dopo aver scritto molto codice Rust, il team di Rust ha scoperto che i programmatori Rust inserivano le stesse annotazioni di lifetime ripetutamente in situazioni particolari. Queste situazioni erano prevedibili e seguivano alcuni pattern deterministici. Gli sviluppatori hanno programmato questi pattern nel codice del compilatore in modo che il borrow checker potesse dedurre i lifetime in queste situazioni e non avrebbe avuto bisogno di annotazioni esplicite.

Questo pezzo di storia di Rust è rilevante perché è possibile che emergano più pattern deterministici e vengano aggiunti al compilatore. In futuro, potrebbero essere richieste ancora meno annotazioni di lifetime.

I pattern programmati nell'analisi dei riferimenti di Rust sono chiamati _regole di elisione dei lifetime_. Queste non sono regole per i programmatori da seguire; sono un insieme di casi particolari che il compilatore considererà, e se il tuo codice rientra in questi casi, non hai bisogno di scrivere i lifetime esplicitamente.

Le regole di elisione non forniscono un'inferenza completa. Se c'è ancora ambiguità su quali siano i lifetime dei riferimenti dopo che Rust applica le regole, il compilatore non indovinerà quale dovrebbe essere il lifetime dei riferimenti rimanenti. Invece di indovinare, il compilatore ti darà un errore che puoi risolvere aggiungendo le annotazioni di lifetime.

I lifetime sui parametri di funzioni o metodi sono chiamati _lifetime di input_, e i lifetime sui valori restituiti sono chiamati _lifetime di output_.

Il compilatore usa tre regole per capire i lifetime dei riferimenti quando non ci sono annotazioni esplicite. La prima regola si applica ai lifetime di input, e la seconda e la terza regola si applicano ai lifetime di output. Se il compilatore arriva alla fine delle tre regole e ci sono ancora riferimenti per i quali non può capire i lifetime, il compilatore si fermerà con un errore. Queste regole si applicano alle definizioni `fn` così come ai blocchi `impl`.

<!-- BEGIN INTERVENTION: d03748df-8dcf-4ec8-bd30-341927544665 -->
La prima regola è che il compilatore assegna un diverso parametro di lifetime a ogni lifetime in ogni tipo di input. Riferimenti come `&'_ i32` hanno bisogno di un parametro di lifetime, e strutture come `ImportantExcerpt<'_>` hanno bisogno di un parametro di lifetime. Per esempio:
* La funzione `fn foo(x: &i32)` otterrebbe un parametro di lifetime e diventerebbe `fn foo<'a>(x: &'a i32)`. 
* La funzione `fn foo(x: &i32, y: &i32)` otterrebbe due parametri di lifetime e diventerebbe `fn foo<'a, 'b>(x: &'a i32, y: &'b i32)`.
* La funzione `fn foo(x: &ImportantExcerpt)` otterrebbe due parametri di lifetime e diventerebbe `fn foo<'a, 'b>(x: &'a ImportantExcerpt<'b>)`.
<!-- END INTERVENTION -->

La seconda regola è che, se c'è esattamente un parametro di lifetime di input, quel lifetime viene assegnato a tutti i parametri di lifetime di output: `fn foo<'a>(x: &'a i32) -> &'a i32`.

La terza regola è che, se ci sono più parametri di lifetime di input, ma uno di essi è `&self` o `&mut self` perché questo è un metodo, il lifetime di `self` viene assegnato a tutti i parametri di lifetime di output. Questa terza regola rende i metodi molto più piacevoli da leggere e scrivere perché sono necessari meno simboli.

Fingiamo di essere il compilatore. Applicheremo queste regole per capire i lifetime dei riferimenti nella firma della funzione `first_word` nella Lista 10-25. La firma inizia senza alcun lifetime associato ai riferimenti:

```rust,ignore
fn first_word(s: &str) -> &str {
```

Poi, il compilatore applica la prima regola, che specifica che ogni parametro ottiene il proprio lifetime. Lo chiameremo `'a` come al solito, quindi ora la firma è questa:

```rust,ignore
fn first_word<'a>(s: &'a str) -> &str {
```

La seconda regola si applica perché c'è esattamente un lifetime di input. La seconda regola specifica che il lifetime dell'unico parametro di input viene assegnato al lifetime di output, quindi la firma ora è questa:

```rust,ignore
fn first_word<'a>(s: &'a str) -> &'a str {
```

Ora tutti i riferimenti in questa firma della funzione hanno lifetime, e il compilatore può continuare la sua analisi senza che il programmatore debba annotare i lifetime in questa firma della funzione.

Diamo un'occhiata a un altro esempio, questa volta usando la funzione `longest` che non aveva parametri di lifetime quando abbiamo iniziato a lavorarci nella Lista 10-20:

```rust,ignore
fn longest(x: &str, y: &str) -> &str {
```

Applichiamo la prima regola: ogni parametro ottiene il proprio lifetime. Questa volta abbiamo due parametri invece di uno, quindi abbiamo due lifetime:

```rust,ignore
fn longest<'a, 'b>(x: &'a str, y: &'b str) -> &str {
```

Puoi vedere che la seconda regola non si applica, perché c'è più di un lifetime di input. La terza regola non si applica nemmeno, perché `longest` è una funzione piuttosto che un metodo, quindi nessuno dei parametri è `self`. Dopo aver lavorato attraverso tutte e tre le regole, non abbiamo ancora capito quale sia il lifetime del tipo restituito. Ecco perché abbiamo ottenuto un errore tentando di compilare il codice nella Lista 10-20: il compilatore ha lavorato attraverso le regole di elisione dei lifetime ma non è ancora riuscito a capire tutti i lifetime dei riferimenti nella firma.

Poiché la terza regola si applica davvero solo nelle firme dei metodi, esamineremo i lifetime in quel contesto successivamente per vedere perché la terza regola significa che non dobbiamo annotare i lifetime nelle firme dei metodi molto spesso.

<!-- Old headings. Do not remove or links may break. -->

<a id="lifetime-annotations-in-method-definitions"></a>

### Nelle definizioni di metodi {#in-method-definitions}

Quando implementiamo metodi su una struct con lifetime, usiamo la stessa sintassi di quella dei parametri di tipo generico, come mostrato nella Lista 10-11. Dove dichiariamo e usiamo i parametri di lifetime dipende da se sono correlati ai campi della struct o ai parametri e ai valori restituiti del metodo.

I nomi dei lifetime per i campi della struct devono sempre essere dichiarati dopo la parola chiave `impl` e poi usati dopo il nome della struct perché quei lifetime fanno parte del tipo della struct.

Nelle firme dei metodi dentro il blocco `impl`, i riferimenti potrebbero essere legati al lifetime dei riferimenti nei campi della struct, oppure potrebbero essere indipendenti. Inoltre, le regole di elisione dei lifetime spesso fanno sì che le annotazioni di lifetime non siano necessarie nelle firme dei metodi. Diamo un'occhiata ad alcuni esempi usando la struct chiamata `ImportantExcerpt` che abbiamo definito nella Lista 10-24.

Prima, useremo un metodo chiamato `level` il cui unico parametro è un riferimento a `self` e il cui valore restituito è un `i32`, che non è un riferimento a nulla:

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-10-lifetimes-on-methods/src/main.rs:1st}}
```

La dichiarazione del parametro di lifetime dopo `impl` e il suo uso dopo il nome del tipo sono richiesti, ma a causa della prima regola di elisione, non siamo obbligati ad annotare il lifetime del riferimento a `self`.

Ecco un esempio dove la terza regola di elisione dei lifetime si applica:

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-10-lifetimes-on-methods/src/main.rs:3rd}}
```

Ci sono due lifetime di input, quindi Rust applica la prima regola di elisione dei lifetime e dà a entrambi `&self` e `announcement` i loro propri lifetime. Poi, poiché uno dei parametri è `&self`, il tipo restituito ottiene il lifetime di `&self`, e tutti i lifetime sono stati presi in considerazione.

### Il lifetime statico {#the-static-lifetime}

Un lifetime speciale di cui dobbiamo discutere è `'static`, che indica che il riferimento interessato _può_ vivere per l'intera durata del programma. Tutti i letterali di stringa hanno il lifetime `'static`, che possiamo annotare come segue:

```rust
let s: &'static str = "I have a static lifetime.";
```

Il testo di questa stringa è memorizzato direttamente nel binario del programma, che è sempre disponibile. Pertanto, il lifetime di tutti i letterali di stringa è `'static`.

Potresti vedere suggerimenti nei messaggi di errore per usare il lifetime `'static`. Ma prima di specificare `'static` come lifetime per un riferimento, pensa se il riferimento che hai vive effettivamente per l'intera durata del tuo programma, e se lo vuoi. La maggior parte delle volte, un messaggio di errore che suggerisce il lifetime `'static` risulta dal tentativo di creare un riferimento pendente o da una discrepanza dei lifetime disponibili. In tali casi, la soluzione è correggere quei problemi, non specificare il lifetime `'static`.

<!-- Old headings. Do not remove or links may break. -->

<a id="generic-type-parameters-trait-bounds-and-lifetimes-together"></a>

## Parametri di tipo generico, vincoli di trait e lifetime {#generic-type-parameters-trait-bounds-and-lifetimes}

Diamo un'occhiata brevemente alla sintassi per specificare parametri di tipo generico, vincoli di trait e lifetime tutti in una funzione!

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/no-listing-11-generics-traits-and-lifetimes/src/main.rs:here}}
```

Questa è la funzione `longest` dalla Lista 10-21 che restituisce la più lunga di due slice di stringhe. Ma ora ha un parametro extra chiamato `ann` del tipo generico `T`, che può essere riempito da qualsiasi tipo che implementa il trait `Display` come specificato dalla clausola `where`. Questo parametro extra verrà stampato usando `{}`, ed è per questo che il vincolo del trait `Display` è necessario. Poiché i lifetime sono un tipo di generico, le dichiarazioni del parametro di lifetime `'a` e del parametro di tipo generico `T` vanno nella stessa lista dentro le parentesi angolari dopo il nome della funzione.

{{#quiz ../quizzes/ch10-03-lifetimes-sec2.toml}}

### Riepilogo {#summary}

Abbiamo coperto molto in questo capitolo! Ora che sai dei parametri di tipo generico, dei trait e dei vincoli di trait, e dei parametri di lifetime generici, sei pronto per scrivere codice senza ripetizione che funziona in molte situazioni diverse. I parametri di tipo generico ti permettono di applicare il codice a tipi diversi. I trait e i vincoli di trait assicurano che, anche se i tipi sono generici, avranno il comportamento di cui il codice ha bisogno. Hai imparato come usare le annotazioni dei lifetime per assicurarti che questo codice flessibile non abbia riferimenti pendenti. E tutta questa analisi avviene in fase di compilazione, il che non influisce sulle prestazioni a runtime!

Che ci crediate o no, c'è molto di più da imparare sugli argomenti che abbiamo discusso in questo capitolo: il Capitolo 18 discute gli oggetti trait, che sono un altro modo per usare i trait. Ci sono anche scenari più complessi che coinvolgono annotazioni di lifetime di cui avrai bisogno solo in scenari molto avanzati; per quelli, dovresti leggere la [Riferimento Rust][reference]. Ma successivamente, imparerai come scrivere test in Rust in modo da poter essere sicuro che il tuo codice funzioni come dovrebbe.

[references-and-borrowing]: ch04-02-references-and-borrowing.html#references-and-borrowing
[lifetime-permissions]: ch04-02-references-and-borrowing.html#permissions-are-returned-at-the-end-of-a-references-lifetime
[string-slices-as-parameters]: ch04-04-slices.html#string-slices-as-parameters
[reference]: https://doc.rust-lang.org/reference/trait-bounds.html
