## Tutti i posti in cui si possono usare i pattern {#all-the-places-patterns-can-be-used}

I pattern compaiono in diversi punti in Rust e li hai usati molto spesso senza rendertene conto! Questa sezione descrive tutti i posti in cui i pattern sono validi.

### Bracci di `match` {#match-arms}

Come discusso nel Capitolo 6, usiamo i pattern nei bracci delle espressioni `match`. Formalmente, le espressioni `match` sono definite dalla parola chiave `match`, un valore su cui effettuare il match e uno o più bracci di match che consistono in un pattern e un'espressione da eseguire se il valore corrisponde al pattern di quel braccio, come questo:

<!--
  Manually formatted rather than using Markdown intentionally: Markdown does not
  support italicizing code in the body of a block like this!
-->

<pre><code>match <em>VALUE</em> {
    <em>PATTERN</em> => <em>EXPRESSION</em>,
    <em>PATTERN</em> => <em>EXPRESSION</em>,
    <em>PATTERN</em> => <em>EXPRESSION</em>,
}</code></pre>

Ad esempio, ecco l'espressione `match` dalla Lista 6-5 che effettua il match su un valore `Option<i32>` nella variabile `x`:

```rust,ignore
match x {
    None => None,
    Some(i) => Some(i + 1),
}
```

I pattern in questa espressione `match` sono `None` e `Some(i)` a sinistra di ogni freccia.

Un requisito per le espressioni `match` è che devono essere esaustive nel senso che tutte le possibilità per il valore nell'espressione `match` devono essere prese in considerazione. Un modo per assicurarsi di aver coperto ogni possibilità è avere un pattern catch-all per l'ultimo braccio: ad esempio, un nome di variabile che corrisponde a qualsiasi valore non può mai fallire e quindi copre ogni caso rimanente.

Il pattern particolare `_` corrisponderà a qualsiasi cosa, ma non si lega mai a una variabile, quindi è spesso usato nell'ultimo braccio di match. Il pattern `_` può essere utile quando si desidera ignorare qualsiasi valore non specificato, ad esempio. Tratteremo il pattern `_` in modo più dettagliato in ["Ignorare i valori in un pattern"][ignoring-values-in-a-pattern]<!-- ignore --> più avanti in questo capitolo.

### Istruzioni `let` {#let-statements}

Prima di questo capitolo, avevamo discusso esplicitamente solo dell'uso dei pattern con `match` e `if let`, ma in realtà abbiamo usato i pattern anche in altri posti, incluse le istruzioni `let`. Ad esempio, considera questa semplice assegnazione di variabile con `let`:

```rust
let x = 5;
```

Ogni volta che hai usato un'istruzione `let` come questa, stavi usando dei pattern, anche se potresti non averlo notato! Più formalmente, un'istruzione `let` ha questo aspetto:

<!--
  Manually formatted rather than using Markdown intentionally: Markdown does not
  support italicizing code in the body of a block like this!
-->

<pre>
<code>let <em>PATTERN</em> = <em>EXPRESSION</em>;</code>
</pre>

In istruzioni come `let x = 5;` con un nome di variabile nello slot PATTERN, il nome della variabile è solo una forma particolarmente semplice di pattern. Rust confronta l'espressione con il pattern e assegna i nomi che trova. Quindi, nell'esempio `let x = 5;`, `x` è un pattern che significa "lega ciò che corrisponde qui alla variabile `x`". Poiché il nome `x` è l'intero pattern, questo pattern significa efficacemente "lega tutto alla variabile `x`, qualunque sia il valore".

Per vedere più chiaramente l'aspetto del pattern matching di `let`, considera la Lista 19-1, che usa un pattern con `let` per destrutturare una tupla.


<Listing number="19-1" caption="Usare un pattern per destrutturare una tupla e creare tre variabili contemporaneamente">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-01/src/main.rs:here}}
```

</Listing>

Qui, effettuiamo il match di una tupla contro un pattern. Rust confronta il valore `(1, 2, 3)` con il pattern `(x, y, z)` e vede che il valore corrisponde al pattern, cioè vede che il numero di elementi è lo stesso in entrambi, quindi Rust lega `1` a `x`, `2` a `y` e `3` a `z`. Puoi pensare a questo pattern di tupla come all'annidamento di tre pattern di variabili individuali al suo interno.

Se il numero di elementi nel pattern non corrisponde al numero di elementi nella tupla, il tipo complessivo non corrisponderà e otterremo un errore del compilatore. Ad esempio, la Lista 19-2 mostra un tentativo di destrutturare una tupla con tre elementi in due variabili, il che non funzionerà.

<Listing number="19-2" caption="Costruzione errata di un pattern le cui variabili non corrispondono al numero di elementi nella tupla">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-02/src/main.rs:here}}
```

</Listing>

Tentare di compilare questo codice risulta in questo errore di tipo:

```console
{{#include ../listings/ch19-patterns-and-matching/listing-19-02/output.txt}}
```

Per correggere l'errore, potremmo ignorare uno o più valori nella tupla usando `_` o `..`, come vedrai nella sezione ["Ignorare i valori in un pattern"][ignoring-values-in-a-pattern]<!-- ignore -->. Se il problema è che abbiamo troppe variabili nel pattern, la soluzione è far corrispondere i tipi rimuovendo le variabili in modo che il numero di variabili sia uguale al numero di elementi nella tupla.

### Espressioni condizionali `if let` {#conditional-if-let-expressions}

Nel Capitolo 6, abbiamo discusso come usare le espressioni `if let` principalmente come un modo più breve per scrivere l'equivalente di un `match` che corrisponde a un solo caso. Opzionalmente, `if let` può avere un `else` corrispondente contenente codice da eseguire se il pattern in `if let` non corrisponde.

La Lista 19-3 mostra che è anche possibile mescolare e abbinare le espressioni `if let`, `else if` e `else if let`. Facendo così, otteniamo più flessibilità rispetto a un'espressione `match` in cui possiamo esprimere solo un valore da confrontare con i pattern. Inoltre, Rust non richiede che le condizioni in una serie di bracci `if let`, `else if` e `else if let` siano correlate tra loro.

Il codice nella Lista 19-3 determina quale colore usare per lo sfondo in base a una serie di controlli per diverse condizioni. Per questo esempio, abbiamo creato variabili con valori hardcoded che un programma reale potrebbe ricevere dall'input dell'utente.

<Listing number="19-3" file-name="src/main.rs" caption="Mescolare `if let`, `else if`, `else if let` e `else`">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-03/src/main.rs}}
```

</Listing>

Se l'utente specifica un colore preferito, quel colore viene usato come sfondo. Se non viene specificato un colore preferito e oggi è martedì, il colore dello sfondo è verde. Altrimenti, se l'utente specifica la sua età come stringa e riusciamo a interpretarla correttamente come numero, il colore è viola o arancione a seconda del valore del numero. Se nessuna di queste condizioni si applica, il colore dello sfondo è blu.

Questa struttura condizionale ci consente di supportare requisiti complessi. Con i valori hardcoded che abbiamo qui, questo esempio stamperà `Using purple as the background color`.

Puoi vedere che `if let` può anche introdurre nuove variabili che oscurano (shadowing) variabili esistenti nello stesso modo in cui possono fare i bracci di `match`: la riga `if let Ok(age) = age` introduce una nuova variabile `age` che contiene il valore all'interno della variante `Ok`, oscurando la variabile `age` esistente. Questo significa che dobbiamo posizionare la condizione `if age > 30` all'interno di quel blocco: non possiamo combinare queste due condizioni in `if let Ok(age) = age && age > 30`. Il nuovo `age` che vogliamo confrontare con 30 non è valido finché non inizia il nuovo ambito (scope) con la parentesi graffa.

Lo svantaggio dell'uso delle espressioni `if let` è che il compilatore non controlla l'esaustività, mentre con le espressioni `match` lo fa. Se omettessimo l'ultimo blocco `else` e quindi mancassimo di gestire alcuni casi, il compilatore non ci avviserebbe del possibile bug logico.

### Cicli condizionali `while let` {#while-let-conditional-loops}

Simile nella costruzione a `if let`, il ciclo condizionale `while let` consente a un ciclo `while` di funzionare finché un pattern continua a corrispondere. Nella Lista 19-4, mostriamo un ciclo `while let` che attende messaggi inviati tra thread, ma in questo caso controlla un `Result` invece di un `Option`.

<Listing number="19-4" caption="Usare un ciclo `while let` per stampare valori finché `rx.recv()` restituisce `Ok`">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-04/src/main.rs:here}}
```

</Listing>

Questo esempio stampa `1`, `2` e poi `3`. Il metodo `recv` prende il primo messaggio dal lato ricevitore del canale e restituisce un `Ok(value)`. Quando abbiamo visto per la prima volta `recv` nel Capitolo 16, abbiamo estratto l'errore direttamente, oppure abbiamo interagito con esso come un iteratore usando un ciclo `for`. Come mostra la Lista 19-4, tuttavia, possiamo anche usare `while let`, perché il metodo `recv` restituisce un `Ok` ogni volta che arriva un messaggio, finché esiste il mittente, e poi produce un `Err` una volta che il lato mittente si disconnette.

### Cicli `for` {#for-loops}

In un ciclo `for`, il valore che segue direttamente la parola chiave `for` è un pattern. Ad esempio, in `for x in y`, `x` è il pattern. La Lista 19-5 dimostra come usare un pattern in un ciclo `for` per destrutturare, o scomporre, una tupla come parte del ciclo `for`.


<Listing number="19-5" caption="Usare un pattern in un ciclo `for` per destrutturare una tupla">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-05/src/main.rs:here}}
```

</Listing>

Il codice nella Lista 19-5 stamperà quanto segue:


```console
{{#include ../listings/ch19-patterns-and-matching/listing-19-05/output.txt}}
```

Adattiamo un iteratore usando il metodo `enumerate` in modo che produca un valore e l'indice per quel valore, posizionati in una tupla. Il primo valore prodotto è la tupla `(0, 'a')`. Quando questo valore corrisponde al pattern `(index, value)`, `index` sarà `0` e `value` sarà `'a'`, stampando la prima riga dell'output.


### Parametri di funzione {#function-parameters}

Anche i parametri di funzione possono essere pattern. Il codice nella Lista 19-6, che dichiara una funzione chiamata `foo` che accetta un parametro chiamato `x` di tipo `i32`, dovrebbe ormai sembrarti familiare.

<Listing number="19-6" caption="Una firma di funzione che usa pattern nei parametri">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-06/src/main.rs:here}}
```

</Listing>

La parte `x` è un pattern! Come abbiamo fatto con `let`, potremmo far corrispondere una tupla negli argomenti di una funzione al pattern. La Lista 19-7 separa i valori in una tupla mentre la passiamo a una funzione.

<Listing number="19-7" file-name="src/main.rs" caption="Una funzione con parametri che destrutturano una tupla">

```rust
{{#rustdoc_include ../listings/ch19-patterns-and-matching/listing-19-07/src/main.rs}}
```

</Listing>

Questo codice stampa `Current location: (3, 5)`. I valori `&(3, 5)` corrispondono al pattern `&(x, y)`, quindi `x` è il valore `3` e `y` è il valore `5`.

Possiamo anche usare i pattern nelle liste di parametri delle closure nello stesso modo in cui li usiamo nelle liste di parametri delle funzioni, perché le closure sono simili alle funzioni, come discusso nel Capitolo 13.

A questo punto, hai visto diversi modi per usare i pattern, ma i pattern non funzionano allo stesso modo in ogni posto in cui possiamo usarli. In alcuni posti, i pattern devono essere irrefutabili; in altre circostanze, possono essere refutabili. Discuteremo questi due concetti successivamente.

{{#quiz ../quizzes/ch18-01-all-the-places-for-patterns.toml}}

[ignoring-values-in-a-pattern]: ch19-03-pattern-syntax.html#ignoring-values-in-a-pattern
