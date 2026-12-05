## Esecuzione del codice alla pulizia con il trait `Drop` {#running-code-on-cleanup-with-the-drop-trait}

Il secondo trait importante per il pattern dei puntatori smart è `Drop`, che consente di personalizzare cosa accade quando un valore sta per uscire dall'ambito (scope). Puoi fornire un'implementazione del trait `Drop` per qualsiasi tipo e quel codice può essere utilizzato per rilasciare risorse come file o connessioni di rete.

Stiamo introducendo `Drop` nel contesto dei puntatori smart perché la funzionalità del trait `Drop` viene utilizzata quasi sempre quando si implementa un puntatore smart. Ad esempio, quando un `Box<T>` viene eliminato, deallocà lo spazio sull'heap a cui il box punta.

In alcuni linguaggi, per alcuni tipi, il programmatore deve chiamare del codice per liberare memoria o risorse ogni volta che finisce di usare un'istanza di quei tipi. Esempi includono handle di file, socket e lock. Se il programmatore dimentica di farlo, il sistema potrebbe sovraccaricarsi e bloccarsi. In Rust, puoi specificare che un particolare pezzo di codice venga eseguito ogni volta che un valore esce dall'ambito, e il compiler inserirà automaticamente questo codice. Di conseguenza, non devi stare attento a posizionare il codice di pulizia ovunque nel programma in cui un'istanza di un particolare tipo viene terminata: non perderai comunque risorse!

Specifichi il codice da eseguire quando un valore esce dall'ambito implementando il trait `Drop`. Il trait `Drop` richiede di implementare un metodo chiamato `drop` che accetta un riferimento mutabile a `self`. Per vedere quando Rust chiama `drop`, implementiamo `drop` con istruzioni `println!` per ora.

La Listing 15-14 mostra una struct `CustomSmartPointer` la cui unica funzionalità personalizzata è quella di stampare `Dropping CustomSmartPointer!` quando l'istanza esce dall'ambito, per mostrare quando Rust esegue il metodo `drop`.

<Listing number="15-14" file-name="src/main.rs" caption="Una struct `CustomSmartPointer` che implementa il trait `Drop` dove inseriremmo il nostro codice di pulizia">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-14/src/main.rs}}
```

</Listing>

Il trait `Drop` è incluso nel prelude, quindi non abbiamo bisogno di portarlo nell'ambito. Implementiamo il trait `Drop` su `CustomSmartPointer` e forniamo un'implementazione per il metodo `drop` che chiama `println!`. Il corpo del metodo `drop` è dove posizioneresti qualsiasi logica che desideri eseguire quando un'istanza del tuo tipo esce dall'ambito. Qui stiamo stampando del testo per dimostrare visivamente quando Rust chiamerà `drop`.

In `main`, creiamo due istanze di `CustomSmartPointer` e poi stampiamo `CustomSmartPointers created`. Alla fine di `main`, le nostre istanze di `CustomSmartPointer` usciranno dall'ambito e Rust chiamerà il codice che abbiamo messo nel metodo `drop`, stampando il nostro messaggio finale. Nota che non abbiamo dovuto chiamare esplicitamente il metodo `drop`.

Quando eseguiamo questo programma, vedremo il seguente output:

```console
{{#include ../listings/ch15-smart-pointers/listing-15-14/output.txt}}
```

Rust ha chiamato automaticamente `drop` per noi quando le nostre istanze sono uscite dall'ambito, eseguendo il codice che abbiamo specificato. Le variabili vengono eliminate nell'ordine inverso rispetto alla loro creazione, quindi `d` è stata eliminata prima di `c`. Lo scopo di questo esempio è darti una guida visiva su come funziona il metodo `drop`; di solito specificheresti il codice di pulizia di cui il tuo tipo ha bisogno da eseguire, piuttosto che un messaggio di stampa.

<!-- Old headings. Do not remove or links may break. -->

<a id="dropping-a-value-early-with-std-mem-drop"></a>

Sfortunatamente, non è semplice disabilitare la funzionalità automatica di `drop`. Disabilitare `drop` non è solitamente necessario; il punto centrale del trait `Drop` è che se ne occupa automaticamente. Occasionalmente, tuttavia, potresti voler pulire un valore in anticipo. Un esempio è quando si utilizzano puntatori smart che gestiscono lock: potresti voler forzare il metodo `drop` che rilascia il lock in modo che altro codice nello stesso ambito possa acquisire il lock. Rust non ti permette di chiamare manualmente il metodo `drop` del trait `Drop`; invece, devi chiamare la funzione `std::mem::drop` fornita dalla libreria standard se vuoi forzare l'eliminazione di un valore prima della fine del suo ambito.

Provare a chiamare manualmente il metodo `drop` del trait `Drop` modificando la funzione `main` della Listing 15-14 non funzionerà, come mostrato nella Listing 15-15.

<Listing number="15-15" file-name="src/main.rs" caption="Tentativo di chiamare manualmente il metodo `drop` del trait `Drop` per pulire in anticipo">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-15/src/main.rs:here}}
```

</Listing>

Quando proviamo a compilare questo codice, otterremo questo errore:

```console
{{#include ../listings/ch15-smart-pointers/listing-15-15/output.txt}}
```

Questo messaggio di errore afferma che non ci è permesso chiamare esplicitamente `drop`. Il messaggio di errore usa il termine _destructor_, che è il termine di programmazione generale per una funzione che pulisce un'istanza. Un _destructor_ è analogo a un _constructor_, che crea un'istanza. La funzione `drop` in Rust è un particolare destructor.

Rust non ci permette di chiamare `drop` esplicitamente, perché Rust chiamerebbe comunque automaticamente `drop` sul valore alla fine di `main`. Questo causerebbe un errore di doppia liberazione (double free) perché Rust cercherebbe di pulire lo stesso valore due volte.

Non possiamo disabilitare l'inserimento automatico di `drop` quando un valore esce dall'ambito, e non possiamo chiamare esplicitamente il metodo `drop`. Quindi, se abbiamo bisogno di forzare la pulizia anticipata di un valore, usiamo la funzione `std::mem::drop`.

La funzione `std::mem::drop` è diversa dal metodo `drop` nel trait `Drop`. La chiamiamo passando come argomento il valore che vogliamo forzare a eliminare. La funzione è nel prelude, quindi possiamo modificare `main` nella Listing 15-15 per chiamare la funzione `drop`, come mostrato nella Listing 15-16.

<Listing number="15-16" file-name="src/main.rs" caption="Chiamare `std::mem::drop` per eliminare esplicitamente un valore prima che esca dall'ambito">

```rust
{{#rustdoc_include ../listings/ch15-smart-pointers/listing-15-16/src/main.rs:here}}
```

</Listing>

Eseguendo questo codice verrà stampato quanto segue:

```console
{{#include ../listings/ch15-smart-pointers/listing-15-16/output.txt}}
```

Il testo ``Dropping CustomSmartPointer with data `some data`!`` viene stampato tra il testo `CustomSmartPointer created` e `CustomSmartPointer dropped before the end of main`, mostrando che il codice del metodo `drop` viene chiamato per eliminare `c` in quel punto.

Puoi usare il codice specificato in un'implementazione del trait `Drop` in molti modi per rendere la pulizia comoda e sicura: ad esempio, potresti usarlo per creare il tuo allocatore di memoria! Con il trait `Drop` e il sistema di ownership di Rust, non devi ricordare di pulire, perché Rust lo fa automaticamente.

Non devi nemmeno preoccuparti dei problemi derivanti dalla pulizia accidentale di valori ancora in uso: il sistema di ownership che assicura che i riferimenti siano sempre validi assicura anche che `drop` venga chiamato solo una volta quando il valore non è più in uso.

Ora che abbiamo esaminato `Box<T>` e alcune caratteristiche dei puntatori smart, diamo un'occhiata ad alcuni altri puntatori smart definiti nella libreria standard.

{{#quiz ../quizzes/ch15-03-drop.toml}}
