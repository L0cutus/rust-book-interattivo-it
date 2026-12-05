## Controllo del flusso {#control-flow}

La capacità di eseguire del codice a seconda che una condizione sia `true` e la capacità di eseguire del codice ripetutamente finché una condizione è `true` sono blocchi fondamentali nella maggior parte dei linguaggi di programmazione. Le costruzioni più comuni che ti permettono di controllare il flusso di esecuzione del codice Rust sono le espressioni `if` e i cicli.

### Espressioni `if` {#if-expressions}

Un'espressione `if` ti permette di diramare il tuo codice in base a delle condizioni. Fornisci una condizione e poi dichiari: "Se questa condizione è soddisfatta, esegui questo blocco di codice. Se la condizione non è soddisfatta, non eseguire questo blocco di codice."

Crea un nuovo progetto chiamato _branches_ nella tua directory _projects_ per esplorare l'espressione `if`. Nel file _src/main.rs_, inserisci il seguente codice:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-26-if-true/src/main.rs}}
```

Tutte le espressioni `if` iniziano con la parola chiave `if`, seguita da una condizione. In questo caso, la condizione verifica se la variabile `number` ha un valore minore di 5. Mettiamo il blocco di codice da eseguire se la condizione è `true` immediatamente dopo la condizione, tra parentesi graffe. I blocchi di codice associati alle condizioni nelle espressioni `if` sono talvolta chiamati _bracci_ (arms), proprio come i bracci nelle espressioni `match` che abbiamo discusso nella sezione ["Confrontare il tentativo con il numero segreto"][comparing-the-guess-to-the-secret-number]<!-- ignore --> del Capitolo 2.

Opzionalmente, possiamo anche includere un'espressione `else`, come abbiamo scelto di fare qui, per fornire al programma un blocco di codice alternativo da eseguire qualora la condizione valuti a `false`. Se non fornisci un'espressione `else` e la condizione è `false`, il programma salterà semplicemente il blocco `if` e passerà al pezzo di codice successivo.

Prova a eseguire questo codice; dovresti vedere il seguente output:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-26-if-true/output.txt}}
```

Proviamo a cambiare il valore di `number` con un valore che rende la condizione `false` per vedere cosa succede:

```rust,ignore
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-27-if-false/src/main.rs:here}}
```

Esegui di nuovo il programma e guarda l'output:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-27-if-false/output.txt}}
```

Vale anche la pena notare che la condizione in questo codice _deve_ essere un `bool`. Se la condizione non è un `bool`, otterremo un errore. Ad esempio, prova a eseguire il seguente codice:

<span class="filename">Nome file: src/main.rs</span>

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-28-if-condition-must-be-bool/src/main.rs}}
```

La condizione `if` valuta a un valore di `3` questa volta, e Rust genera un errore:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-28-if-condition-must-be-bool/output.txt}}
```

L'errore indica che Rust si aspettava un `bool` ma ha ottenuto un intero. A differenza di linguaggi come Ruby e JavaScript, Rust non tenterà automaticamente di convertire tipi non booleani in un booleano. Devi essere esplicito e fornire sempre a `if` un booleano come sua condizione. Se vogliamo che il blocco di codice `if` venga eseguito solo quando un numero non è uguale a `0`, ad esempio, possiamo cambiare l'espressione `if` nel seguente modo:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-29-if-not-equal-0/src/main.rs}}
```

Eseguendo questo codice verrà stampato `number was something other than zero`.

#### Gestire più condizioni con `else if` {#handling-multiple-conditions-with-else-if}

Puoi usare più condizioni combinando `if` e `else` in un'espressione `else if`. Ad esempio:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-30-else-if/src/main.rs}}
```

Questo programma ha quattro possibili percorsi che può seguire. Dopo l'esecuzione, dovresti vedere il seguente output:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-30-else-if/output.txt}}
```

Quando questo programma viene eseguito, controlla ogni espressione `if` a turno ed esegue il primo corpo per il quale la condizione valuta a `true`. Nota che anche se 6 è divisibile per 2, non vediamo l'output `number is divisible by 2`, né vediamo il testo `number is not divisible by 4, 3, or 2` dal blocco `else`. Questo perché Rust esegue solo il blocco per la prima condizione `true`, e una volta trovata una, non controlla nemmeno le restanti.

L'uso di troppe espressioni `else if` può appesantire il tuo codice, quindi se ne hai più di una, potresti voler rifattorizzare il tuo codice. Il Capitolo 6 descrive una potente costruzione di diramazione di Rust chiamata `match` per questi casi.

#### Usare `if` in un'istruzione `let` {#using-if-in-a-let-statement}

Poiché `if` è un'espressione, possiamo usarla sul lato destro di un'istruzione `let` per assegnare il risultato a una variabile, come nella Lista 3-2.

<Listing number="3-2" file-name="src/main.rs" caption="Assegnare il risultato di un'espressione `if` a una variabile">

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/listing-03-02/src/main.rs}}
```

</Listing>

La variabile `number` sarà legata a un valore in base al risultato dell'espressione `if`. Esegui questo codice per vedere cosa succede:

```console
{{#include ../listings/ch03-common-programming-concepts/listing-03-02/output.txt}}
```

Ricorda che i blocchi di codice valutano all'ultima espressione in essi contenuta, e i numeri da soli sono anch'essi espressioni. In questo caso, il valore dell'intera espressione `if` dipende da quale blocco di codice viene eseguito. Questo significa che i valori che hanno il potenziale di essere risultati da ciascun braccio dell'`if` devono essere dello stesso tipo; nella Lista 3-2, i risultati sia del braccio `if` che del braccio `else` erano interi `i32`. Se i tipi non corrispondono, come nel seguente esempio, otterremo un errore:

<span class="filename">Nome file: src/main.rs</span>

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-31-arms-must-return-same-type/src/main.rs}}
```

Quando proviamo a compilare questo codice, otterremo un errore. I bracci `if` e `else` hanno tipi di valore incompatibili, e Rust indica esattamente dove trovare il problema nel programma:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-31-arms-must-return-same-type/output.txt}}
```

L'espressione nel blocco `if` valuta a un intero, e l'espressione nel blocco `else` valuta a una stringa. Questo non funzionerà, perché le variabili devono avere un singolo tipo, e Rust deve sapere definitivamente in fase di compilazione quale tipo ha la variabile `number`. Conoscere il tipo di `number` permette al compilatore di verificare che il tipo sia valido ovunque usiamo `number`. Rust non sarebbe in grado di farlo se il tipo di `number` fosse determinato solo in fase di esecuzione; il compilatore sarebbe più complesso e farebbe meno garanzie sul codice se dovesse tenere traccia di più tipi ipotetici per qualsiasi variabile.

{{#quiz ../quizzes/ch03-05-control-flow-sec1-if.toml}}

### Ripetizione con i cicli {#repetition-with-loops}

Spesso è utile eseguire un blocco di codice più di una volta. Per questo compito, Rust fornisce diversi _cicli_, che eseguiranno il codice all'interno del corpo del ciclo fino alla fine e poi ricominceranno immediatamente dall'inizio. Per sperimentare con i cicli, creiamo un nuovo progetto chiamato _loops_.

Rust ha tre tipi di cicli: `loop`, `while` e `for`. Proviamoli uno per uno.

#### Ripetere il codice con `loop` {#repeating-code-with-loop}

La parola chiave `loop` dice a Rust di eseguire un blocco di codice più e più volte, per sempre o finché non gli dici esplicitamente di fermarsi.

Come esempio, modifica il file _src/main.rs_ nella tua directory _loops_ in modo che assomigli a questo:

<span class="filename">Nome file: src/main.rs</span>

```rust,ignore
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-32-loop/src/main.rs}}
```

Quando eseguiamo questo programma, vedremo `again!` stampato continuamente più e più volte finché non fermeremo manualmente il programma. La maggior parte dei terminali supporta la scorciatoia da tastiera <kbd>ctrl</kbd>-<kbd>C</kbd> per interrompere un programma bloccato in un ciclo continuo. Prova a farlo:

<!-- manual-regeneration
cd listings/ch03-common-programming-concepts/no-listing-32-loop
cargo run
CTRL-C
-->

```console
$ cargo run
   Compiling loops v0.1.0 (file:///projects/loops)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.08s
     Running `target/debug/loops`
again!
again!
again!
again!
^Cagain!
```

Il simbolo `^C` rappresenta il punto in cui hai premuto <kbd>ctrl</kbd>-<kbd>C</kbd>.

Potresti o meno vedere la parola `again!` stampata dopo il `^C`, a seconda di dove si trovava il codice nel ciclo quando ha ricevuto il segnale di interruzione.

Fortunatamente, Rust fornisce anche un modo per uscire da un ciclo usando il codice. Puoi posizionare la parola chiave `break` all'interno del ciclo per dire al programma quando smettere di eseguire il ciclo. Ricorda che abbiamo fatto questo nel gioco per indovinare il numero nella sezione ["Uscire dopo un indovinamento corretto"][quitting-after-a-correct-guess]<!-- ignore --> del Capitolo 2 per uscire dal programma quando l'utente vinceva il gioco indovinando il numero corretto.

Abbiamo anche usato `continue` nel gioco per indovinare il numero, che in un ciclo dice al programma di saltare qualsiasi codice rimanente in questa iterazione del ciclo e passare all'iterazione successiva.

#### Restituire valori dai cicli {#returning-values-from-loops}

Uno degli usi di un `loop` è ritentare un'operazione che sai potrebbe fallire, come controllare se un thread ha completato il suo lavoro. Potresti anche dover passare il risultato di quell'operazione fuori dal ciclo al resto del tuo codice. Per fare questo, puoi aggiungere il valore che vuoi restituito dopo l'espressione `break` che usi per fermare il ciclo; quel valore sarà restituito fuori dal ciclo così che tu possa usarlo, come mostrato qui:

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-33-return-value-from-loop/src/main.rs}}
```

Prima del ciclo, dichiariamo una variabile chiamata `counter` e la inizializziamo a `0`. Poi, dichiariamo una variabile chiamata `result` per contenere il valore restituito dal ciclo. Ad ogni iterazione del ciclo, aggiungiamo `1` alla variabile `counter`, e poi controlliamo se `counter` è uguale a `10`. Quando lo è, usiamo la parola chiave `break` con il valore `counter * 2`. Dopo il ciclo, usiamo un punto e virgola per terminare l'istruzione che assegna il valore a `result`. Infine, stampiamo il valore in `result`, che in questo caso è `20`.

Puoi anche usare `return` all'interno di un ciclo. Mentre `break` esce solo dal ciclo corrente, `return` esce sempre dalla funzione corrente.

> *Nota:* il punto e virgola dopo `break counter * 2` è tecnicamente opzionale. `break` è molto simile a `return`, in quanto entrambi possono opzionalmente prendere un'espressione come argomento, entrambi causano un cambiamento nel flusso di controllo. Il codice dopo un `break` o un `return` non viene mai eseguito, quindi il compilatore Rust tratta un'espressione `break` e un'espressione `return` come aventi il valore unit, o `()`.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->
<a id="loop-labels-to-disambiguate-between-multiple-loops"></a>

#### Disambiguare con le etichette dei cicli {#disambiguating-with-loop-labels}

Se hai cicli dentro altri cicli, `break` e `continue` si applicano al ciclo più interno in quel punto. Puoi opzionalmente specificare un'_etichetta del ciclo_ su un ciclo che puoi poi usare con `break` o `continue` per specificare che quelle parole chiave si applicano al ciclo etichettato invece che al ciclo più interno. Le etichette dei cicli devono iniziare con un singolo apice. Ecco un esempio con due cicli annidati:

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-32-5-loop-labels/src/main.rs}}
```

Il ciclo esterno ha l'etichetta `'counting_up`, e conterà da 0 a 2. Il ciclo interno senza etichetta conta alla rovescia da 10 a 9. Il primo `break` che non specifica un'etichetta uscirà solo dal ciclo interno. L'istruzione `break 'counting_up;` uscirà dal ciclo esterno. Questo codice stampa:

```console
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-32-5-loop-labels/output.txt}}
```

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->
<a id="conditional-loops-with-while"></a>

#### Semplificare i cicli condizionali con while {#streamlining-conditional-loops-with-while}

Un programma spesso deve valutare una condizione all'interno di un ciclo. Finché la condizione è `true`, il ciclo viene eseguito. Quando la condizione smette di essere `true`, il programma chiama `break`, fermando il ciclo. È possibile implementare un comportamento del genere usando una combinazione di `loop`, `if`, `else` e `break`; potresti provare a farlo ora in un programma, se vuoi. Tuttavia, questo modello è così comune che Rust ha una costruzione linguistica integrata per esso, chiamata ciclo `while`. Nella Lista 3-3, usiamo `while` per far girare il programma tre volte, contando alla rovescia ogni volta, e poi, dopo il ciclo, per stampare un messaggio ed uscire.

<Listing number="3-3" file-name="src/main.rs" caption="Usare un ciclo `while` per eseguire codice finché una condizione valuta a `true`">

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/listing-03-03/src/main.rs}}
```

</Listing>

Questa costruzione elimina molta annidamento che sarebbe necessario se usassi `loop`, `if`, `else` e `break`, ed è più chiara. Finché una condizione valuta a `true`, il codice viene eseguito; altrimenti, esce dal ciclo.

#### Iterare su una collezione con `for` {#looping-through-a-collection-with-for}

Puoi anche usare la costruzione `while` per iterare sugli elementi di una collezione, come un array. Ad esempio, il ciclo nella Lista 3-4 stampa ogni elemento nell'array `a`.

<Listing number="3-4" file-name="src/main.rs" caption="Iterare su ogni elemento di una collezione usando un ciclo `while`">

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/listing-03-04/src/main.rs}}
```

</Listing>

Qui, il codice conta attraverso gli elementi nell'array. Inizia all'indice `0` e poi cicla fino a raggiungere l'indice finale nell'array (cioè, quando `index < 5` non è più `true`). Eseguendo questo codice stamperà ogni elemento nell'array:

```console
{{#include ../listings/ch03-common-programming-concepts/listing-03-04/output.txt}}
```

Tutti e cinque i valori dell'array appaiono nel terminale, come previsto. Anche se `index` raggiungerà un valore di `5` a un certo punto, il ciclo smette di essere eseguito prima di provare a recuperare un sesto valore dall'array.

Tuttavia, questo approccio è soggetto a errori; potremmo causare un panic del programma se il valore dell'indice o la condizione di test sono errati. Ad esempio, se cambiavi la definizione dell'array `a` per avere quattro elementi ma dimenticavi di aggiornare la condizione a `while index < 4`, il codice andrebbe in panic. È anche lento, perché il compilatore aggiunge codice in fase di esecuzione per eseguire il controllo condizionale se l'indice è entro i limiti dell'array ad ogni iterazione attraverso il ciclo.

Come alternativa più concisa, puoi usare un ciclo `for` ed eseguire del codice per ogni elemento in una collezione. Un ciclo `for` assomiglia al codice nella Lista 3-5.

<Listing number="3-5" file-name="src/main.rs" caption="Iterare su ogni elemento di una collezione usando un ciclo `for`">

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/listing-03-05/src/main.rs}}
```

</Listing>

Quando eseguiamo questo codice, vedremo lo stesso output della Lista 3-4. Più importante, abbiamo ora aumentato la sicurezza del codice ed eliminato la possibilità di bug che potrebbero derivare dall'andare oltre la fine dell'array o dal non andare abbastanza lontano e perdere alcuni elementi. Il codice macchina generato dai cicli `for` può essere anche più efficiente perché l'indice non deve essere confrontato con la lunghezza dell'array ad ogni iterazione.

Usando il ciclo `for`, non avresti bisogno di ricordare di cambiare qualsiasi altro codice se cambiavi il numero di valori nell'array, come faresti con il metodo usato nella Lista 3-4.

La sicurezza e la concisione dei cicli `for` li rendono la costruzione di ciclo più comunemente usata in Rust. Anche nelle situazioni in cui vuoi eseguire del codice un certo numero di volte, come nell'esempio del conto alla rovescia che usava un ciclo `while` nella Lista 3-3, la maggior parte dei Rustacean userebbe un ciclo `for`. Il modo per farlo sarebbe usare un `Range`, fornito dalla libreria standard, che genera tutti i numeri in sequenza partendo da un numero e finendo prima di un altro numero.

Ecco come apparirebbe il conto alla rovescia usando un ciclo `for` e un altro metodo di cui non abbiamo ancora parlato, `rev`, per invertire l'intervallo:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-34-for-range/src/main.rs}}
```

Questo codice è un po' più carino, non è vero?

{{#quiz ../quizzes/ch03-05-control-flow-sec2-loops.toml}}

## Riepilogo {#summary}

Ce l'hai fatta! Questo è stato un capitolo piuttosto lungo: hai imparato le variabili, i tipi di dati scalari e composti, le funzioni, i commenti, le espressioni `if` e i cicli! Per esercitarti con i concetti discussi in questo capitolo, prova a costruire programmi che facciano quanto segue:

- Convertire le temperature tra Fahrenheit e Celsius.
- Generare l'*n*-esimo numero di Fibonacci.
- Stampare il testo della canzone natalizia "The Twelve Days of Christmas", sfruttando la ripetizione nella canzone.

Quando sei pronto per andare avanti, parleremo di un concetto in Rust che _non_ esiste comunemente in altri linguaggi di programmazione: l'ownership.

[comparing-the-guess-to-the-secret-number]: ch02-00-guessing-game-tutorial.html#comparing-the-guess-to-the-secret-number
[quitting-after-a-correct-guess]: ch02-00-guessing-game-tutorial.html#quitting-after-a-correct-guess
