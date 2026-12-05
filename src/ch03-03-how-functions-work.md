## Funzioni {#functions}

Le funzioni sono onnipresenti nel codice Rust. Hai già visto una delle funzioni più importanti del linguaggio: la funzione `main`, che è il punto di ingresso di molti programmi. Hai anche visto la parola chiave `fn`, che ti permette di dichiarare nuove funzioni.

Il codice Rust utilizza lo stile _snake case_ come convenzione per i nomi delle funzioni e delle variabili, in cui tutte le lettere sono minuscole e gli underscore separano le parole. Ecco un programma che contiene un esempio di definizione di funzione:

<span class="filename">Filename: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-16-functions/src/main.rs}}
```

Definiamo una funzione in Rust inserendo `fn` seguito da un nome di funzione e da una coppia di parentesi tonde. Le parentesi graffe indicano al compilatore dove inizia e dove finisce il corpo della funzione.

Possiamo chiamare qualsiasi funzione abbiamo definito inserendo il suo nome seguito da una coppia di parentesi tonde. Poiché `another_function` è definita nel programma, può essere chiamata dall'interno della funzione `main`. Nota che abbiamo definito `another_function` _dopo_ la funzione `main` nel codice sorgente; avremmo potuto definirla anche prima. A Rust non importa dove definisci le tue funzioni, purché siano definite in un ambito (scope) visibile al chiamante.

Iniziamo un nuovo progetto binario chiamato _functions_ per esplorare ulteriormente le funzioni. Metti l'esempio di `another_function` in _src/main.rs_ ed eseguilo. Dovresti vedere il seguente output:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-16-functions/output.txt}}
```

Le righe vengono eseguite nell'ordine in cui appaiono nella funzione `main`. Per prima cosa viene stampato il messaggio “Hello, world!”, poi viene chiamata `another_function` e viene stampato il suo messaggio.

### Parametri {#parameters}

Possiamo definire funzioni che hanno _parametri_, che sono variabili speciali che fanno parte della firma di una funzione. Quando una funzione ha parametri, puoi fornirle valori concreti per quei parametri. Tecnicamente, i valori concreti sono chiamati _argomenti_, ma nella conversazione informale, le persone tendono a usare i termini _parametro_ e _argomento_ in modo intercambiabile per riferirsi sia alle variabili nella definizione di una funzione sia ai valori concreti passati quando si chiama una funzione.

In questa versione di `another_function` aggiungiamo un parametro:

<span class="filename">Filename: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-17-functions-with-parameters/src/main.rs}}
```

Prova a eseguire questo programma; dovresti ottenere il seguente output:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-17-functions-with-parameters/output.txt}}
```

La dichiarazione di `another_function` ha un parametro chiamato `x`. Il tipo di `x` è specificato come `i32`. Quando passiamo `5` a `another_function`, la macro `println!` inserisce `5` dove c'erano le parentesi graffe contenenti `x` nella stringa di formato.

Nelle firme delle funzioni, _devi_ dichiarare il tipo di ogni parametro. Questa è una decisione deliberata nel design di Rust: richiedere annotazioni di tipo nelle definizioni di funzione significa che il compilatore quasi mai ha bisogno che tu le usi altrove nel codice per capire quale tipo intendi. Il compilatore è anche in grado di fornire messaggi di errore più utili se sa quali tipi la funzione si aspetta.

Quando definisci più parametri, separa le dichiarazioni dei parametri con virgole, come questo:

<span class="filename">Filename: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-18-functions-with-multiple-parameters/src/main.rs}}
```

Questo esempio crea una funzione chiamata `print_labeled_measurement` con due parametri. Il primo parametro è chiamato `value` ed è un `i32`. Il secondo è chiamato `unit_label` ed è di tipo `char`. La funzione stampa quindi un testo contenente sia il `value` sia l'`unit_label`.

Proviamo a eseguire questo codice. Sostituisci il programma attualmente nel file _src/main.rs_ del tuo progetto _functions_ con l'esempio precedente ed eseguilo usando `cargo run`:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-18-functions-with-multiple-parameters/output.txt}}
```

Poiché abbiamo chiamato la funzione con `5` come valore per `value` e `'h'` come valore per `unit_label`, l'output del programma contiene quei valori.

{{#quiz ../quizzes/ch03-03-functions-sec1-parameters.toml}}

### Istruzioni ed Espressioni {#statements-and-expressions}

I corpi delle funzioni sono composti da una serie di istruzioni che terminano opzionalmente con un'espressione. Finora, le funzioni che abbiamo trattato non includevano un'espressione finale, ma hai visto un'espressione come parte di un'istruzione. Poiché Rust è un linguaggio basato sulle espressioni, questa è una distinzione importante da capire. Altri linguaggi non hanno le stesse distinzioni, quindi diamo un'occhiata a cosa sono le istruzioni e le espressioni e come le loro differenze influenzano i corpi delle funzioni.

- Le _istruzioni_ sono istruzioni che eseguono un'azione e non restituiscono un valore.
- Le _espressioni_ vengono valutate in un valore risultante.

Diamo un'occhiata ad alcuni esempi.
Abbiamo già utilizzato istruzioni ed espressioni. Creare una variabile e assegnarle un valore con la parola chiave `let` è un'istruzione. Nella Lista 3-1, `let y = 6;` è un'istruzione.

<Listing number="3-1" file-name="src/main.rs" caption="Una dichiarazione della funzione `main` contenente un'istruzione">

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/listing-03-01/src/main.rs}}
```

</Listing>

Anche le definizioni di funzione sono istruzioni; l'intero esempio precedente è un'istruzione in sé. (Come vedremo tra poco, chiamare una funzione non è un'istruzione, però.)

Le istruzioni non restituiscono valori. Pertanto, non puoi assegnare un'istruzione `let` a un'altra variabile, come cerca di fare il seguente codice; otterrai un errore:

<span class="filename">Filename: src/main.rs</span>

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-19-statements-vs-expressions/src/main.rs}}
```

Quando esegui questo programma, l'errore che otterrai sarà simile a questo:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-19-statements-vs-expressions/output.txt}}
```

L'istruzione `let y = 6` non restituisce un valore, quindi non c'è nulla a cui `x` possa legarsi. Questo è diverso da ciò che accade in altri linguaggi, come C e Ruby, dove l'assegnazione restituisce il valore dell'assegnazione. In quei linguaggi, puoi scrivere `x = y = 6` e avere sia `x` sia `y` con il valore `6`; questo non è il caso in Rust.

Le espressioni vengono valutate in un valore e costituiscono la maggior parte del resto del codice che scriverai in Rust. Considera un'operazione matematica, come `5 + 6`, che è un'espressione che viene valutata nel valore `11`. Le espressioni possono far parte delle istruzioni: nella Lista 3-1, il `6` nell'istruzione `let y = 6;` è un'espressione che viene valutata nel valore `6`. Chiamare una funzione è un'espressione. Chiamare una macro è un'espressione. Un nuovo blocco di ambito creato con parentesi graffe è un'espressione, ad esempio:

<span class="filename">Filename: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-20-blocks-are-expressions/src/main.rs}}
```

Questa espressione:

```rust,ignore
{
    let x = 3;
    x + 1
}
```

è un blocco che, in questo caso, viene valutato in `4`. Quel valore viene legato a `y` come parte dell'istruzione `let`. Nota la riga `x + 1` senza un punto e virgola alla fine, a differenza della maggior parte delle righe che hai visto finora. Le espressioni non includono punti e virgola finali. Se aggiungi un punto e virgola alla fine di un'espressione, la trasformi in un'istruzione, e quindi non restituirà più un valore. Tieni a mente questo mentre esplori i valori di ritorno delle funzioni e le espressioni nel prossimo capitolo.

### Funzioni con Valori di Ritorno {#functions-with-return-values}

Le funzioni possono restituire valori al codice che le chiama. Non diamo un nome ai valori di ritorno, ma dobbiamo dichiararne il tipo dopo una freccia (`->`). In Rust, il valore di ritorno della funzione è sinonimo del valore dell'ultima espressione nel blocco del corpo di una funzione. Puoi uscire in anticipo da una funzione usando la parola chiave `return` e specificando un valore, ma la maggior parte delle funzioni restituisce implicitamente l'ultima espressione. Ecco un esempio di una funzione che restituisce un valore:

<span class="filename">Filename: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-21-function-return-values/src/main.rs}}
```

Non ci sono chiamate a funzioni, macro o nemmeno istruzioni `let` nella funzione `five`—solo il numero `5` da solo. Questa è una funzione perfettamente valida in Rust. Nota che anche il tipo di ritorno della funzione è specificato, come `-> i32`. Prova a eseguire questo codice; l'output dovrebbe essere simile a questo:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-21-function-return-values/output.txt}}
```

Il `5` in `five` è il valore di ritorno della funzione, motivo per cui il tipo di ritorno è `i32`. Esaminiamo questo aspetto più in dettaglio. Ci sono due punti importanti: in primo luogo, la riga `let x = five();` mostra che stiamo usando il valore di ritorno di una funzione per inizializzare una variabile. Poiché la funzione `five` restituisce un `5`, quella riga è la stessa della seguente:

```rust
let x = 5;
```

In secondo luogo, la funzione `five` non ha parametri e definisce il tipo del valore di ritorno. Il corpo della funzione è un solitario `5` senza punto e virgola perché è un'espressione il cui valore vogliamo restituire.

Diamo un'occhiata a un altro esempio:

<span class="filename">Filename: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-22-function-parameter-and-return/src/main.rs}}
```

Eseguendo questo codice verrà stampato `The value of x is: 6`. Ma cosa succede se mettiamo un punto e virgola alla fine della riga contenente `x + 1`, trasformandola da un'espressione a un'istruzione?

<span class="filename">Filename: src/main.rs</span>

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-23-statements-dont-return-values/src/main.rs}}
```

Compilare questo codice produrrà un errore, come segue:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-23-statements-dont-return-values/output.txt}}
```

Il messaggio di errore principale, `mismatched types`, rivela il problema fondamentale di questo codice. La definizione della funzione `plus_one` dice che restituirà un `i32`, ma le istruzioni non vengono valutate in un valore, il che è espresso da `()`, il tipo unit. Pertanto, non viene restituito nulla, il che contraddice la definizione della funzione e risulta in un errore. In questo output, Rust fornisce un messaggio che potrebbe aiutare a rettificare questo problema: suggerisce di rimuovere il punto e virgola, il che correggerebbe l'errore.

{{#quiz ../quizzes/ch03-03-functions-sec2-expressions.toml}}
