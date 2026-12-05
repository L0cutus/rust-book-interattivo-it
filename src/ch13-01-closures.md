<!-- Old headings. Do not remove or links may break. -->

<a id="closures-anonymous-functions-that-can-capture-their-environment"></a>
<a id="closures-anonymous-functions-that-capture-their-environment"></a>

## Closure {#closures}

Le closure di Rust sono funzioni anonime che puoi salvare in una variabile o passare come argomenti ad altre funzioni. Puoi creare la closure in un punto e poi chiamarla altrove per valutarla in un contesto diverso. A differenza delle funzioni, le closure possono catturare valori dall'ambito (scope) in cui sono definite. Dimostreremo come queste caratteristiche delle closure consentano il riutilizzo del codice e la personalizzazione del comportamento.

<!-- Old headings. Do not remove or links may break. -->

<a id="creating-an-abstraction-of-behavior-with-closures"></a>
<a id="refactoring-using-functions"></a>
<a id="refactoring-with-closures-to-store-code"></a>
<a id="capturing-the-environment-with-closures"></a>

### Catturare l'ambiente {#capturing-the-environment}

Esamineremo prima come possiamo usare le closure per catturare valori dall'ambiente in cui sono definite, per un uso successivo. Ecco lo scenario: di tanto in tanto, la nostra azienda di magliette regala una maglietta esclusiva in edizione limitata a qualcuno nella nostra mailing list come promozione. Le persone nella mailing list possono opzionalmente aggiungere il loro colore preferito al loro profilo. Se la persona scelta per la maglietta gratuita ha impostato il suo colore preferito, riceve una maglietta di quel colore. Se la persona non ha specificato un colore preferito, riceve qualsiasi colore l'azienda abbia attualmente in maggiore quantità.

Ci sono molti modi per implementare questo. Per questo esempio, useremo un enum chiamato `ShirtColor` che ha le varianti `Red` e `Blue` (limitando il numero di colori disponibili per semplicità). Rappresentiamo l'inventario dell'azienda con una struct `Inventory` che ha un campo chiamato `shirts` che contiene un `Vec<ShirtColor>` che rappresenta i colori delle magliette attualmente in magazzino. Il metodo `giveaway` definito su `Inventory` riceve la preferenza opzionale del colore della maglietta del vincitore della maglietta gratuita e restituisce il colore della maglietta che la persona riceverà. Questa configurazione è mostrata nella Lista 13-1.

<Listing number="13-1" file-name="src/main.rs" caption="Situazione di giveaway dell'azienda di magliette">

```rust,noplayground
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-01/src/main.rs}}
```

</Listing>

Il `store` definito in `main` ha due magliette blu e una maglietta rossa rimanenti da distribuire per questa promozione in edizione limitata. Chiamiamo il metodo `giveaway` per un utente con una preferenza per una maglietta rossa e per un utente senza alcuna preferenza.

Ancora una volta, questo codice potrebbe essere implementato in molti modi e qui, per concentrarci sulle closure, ci siamo attenuti ai concetti che hai già imparato, ad eccezione del corpo del metodo `giveaway` che usa una closure. Nel metodo `giveaway`, otteniamo la preferenza dell'utente come parametro di tipo `Option<ShirtColor>` e chiamiamo il metodo `unwrap_or_else` su `user_preference`. Il [metodo `unwrap_or_else` su `Option<T>`][unwrap-or-else]<!-- ignore --> è definito dalla libreria standard. Prende un argomento: una closure senza argomenti che restituisce un valore `T` (lo stesso tipo memorizzato nella variante `Some` di `Option<T>`, in questo caso `ShirtColor`). Se l'`Option<T>` è la variante `Some`, `unwrap_or_else` restituisce il valore all'interno del `Some`. Se l'`Option<T>` è la variante `None`, `unwrap_or_else` chiama la closure e restituisce il valore restituito dalla closure.

Specifichiamo l'espressione di closure `|| self.most_stocked()` come argomento per `unwrap_or_else`. Questa è una closure che non prende parametri di per sé (se la closure avesse parametri, apparirebbero tra le due barre verticali). Il corpo della closure chiama `self.most_stocked()`. Stiamo definendo la closure qui, e l'implementazione di `unwrap_or_else` valuterà la closure in seguito se il risultato è necessario.

Eseguendo questo codice viene stampato quanto segue:

```console
{{#include ../listings/ch13-functional-features/listing-13-01/output.txt}}
```

Un aspetto interessante qui è che abbiamo passato una closure che chiama `self.most_stocked()` sull'istanza corrente di `Inventory`. La libreria standard non aveva bisogno di sapere nulla sui tipi `Inventory` o `ShirtColor` che abbiamo definito, o sulla logica che vogliamo usare in questo scenario. La closure cattura un riferimento immutabile all'istanza `self` di `Inventory` e lo passa con il codice che specifichiamo al metodo `unwrap_or_else`. Le funzioni, d'altra parte, non sono in grado di catturare il loro ambiente in questo modo.

<!-- Old headings. Do not remove or links may break. -->

<a id="closure-type-inference-and-annotation"></a>

### Inferenza e annotazione dei tipi di closure {#inferring-and-annotating-closure-types}

Ci sono altre differenze tra funzioni e closure. Le closure di solito non richiedono di annotare i tipi dei parametri o del valore restituito come fanno le funzioni `fn`. Le annotazioni di tipo sono richieste sulle funzioni perché i tipi fanno parte di un'interfaccia esplicita esposta agli utenti. Definire rigidamente questa interfaccia è importante per garantire che tutti siano d'accordo su quali tipi di valori una funzione usa e restituisce. Le closure, d'altra parte, non sono usate in un'interfaccia esposta in questo modo: sono memorizzate in variabili e sono usate senza nominarle ed esporle agli utenti della nostra libreria.

Le closure sono tipicamente brevi e rilevanti solo all'interno di un contesto ristretto piuttosto che in qualsiasi scenario arbitrario. All'interno di questi contesti limitati, il compilatore può inferire i tipi dei parametri e il tipo di ritorno, simile a come è in grado di inferire i tipi della maggior parte delle variabili (ci sono rari casi in cui il compilatore ha bisogno anche di annotazioni di tipo per le closure).

Come con le variabili, possiamo aggiungere annotazioni di tipo se vogliamo aumentare l'esplicità e la chiarezza al costo di essere più prolissi di quanto strettamente necessario. Annotare i tipi per una closure avrebbe l'aspetto della definizione mostrata nella Lista 13-2. In questo esempio, stiamo definendo una closure e memorizzandola in una variabile piuttosto che definendo la closure nel punto in cui la passiamo come argomento, come abbiamo fatto nella Lista 13-1.

<Listing number="13-2" file-name="src/main.rs" caption="Aggiunta di annotazioni di tipo opzionali per i tipi di parametro e di valore restituito nella closure">

```rust
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-02/src/main.rs:here}}
```

</Listing>

Con le annotazioni di tipo aggiunte, la sintassi delle closure sembra più simile alla sintassi delle funzioni. Qui, definiamo una funzione che aggiunge 1 al suo parametro e una closure che ha lo stesso comportamento, per confronto. Abbiamo aggiunto alcuni spazi per allineare le parti rilevanti. Questo illustra come la sintassi delle closure è simile alla sintassi delle funzioni tranne che per l'uso delle barre verticali e la quantità di sintassi che è opzionale:

```rust,ignore
fn  add_one_v1   (x: u32) -> u32 { x + 1 }
let add_one_v2 = |x: u32| -> u32 { x + 1 };
let add_one_v3 = |x|             { x + 1 };
let add_one_v4 = |x|               x + 1  ;
```

La prima riga mostra una definizione di funzione e la seconda riga mostra una definizione di closure completamente annotata. Nella terza riga, rimuoviamo le annotazioni di tipo dalla definizione della closure. Nella quarta riga, rimuoviamo le parentesi graffe, che sono opzionali perché il corpo della closure ha solo un'espressione. Queste sono tutte definizioni valide che produrranno lo stesso comportamento quando vengono chiamate. Le righe `add_one_v3` e `add_one_v4` richiedono che le closure vengano valutate per poter compilare perché i tipi saranno inferiti dal loro utilizzo. Questo è simile a `let v = Vec::new();` che necessita di annotazioni di tipo o di valori di qualche tipo da inserire nel `Vec` affinché Rust possa inferire il tipo.

Per le definizioni di closure, il compilatore inferirà un tipo concreto per ciascuno dei loro parametri e per il loro valore restituito. Ad esempio, la Lista 13-3 mostra la definizione di una breve closure che restituisce semplicemente il valore che riceve come parametro. Questa closure non è molto utile tranne che per gli scopi di questo esempio. Nota che non abbiamo aggiunto alcuna annotazione di tipo alla definizione. Poiché non ci sono annotazioni di tipo, possiamo chiamare la closure con qualsiasi tipo, cosa che abbiamo fatto qui con `String` la prima volta. Se poi proviamo a chiamare `example_closure` con un intero, otterremo un errore.

<Listing number="13-3" file-name="src/main.rs" caption="Tentativo di chiamare una closure i cui tipi sono inferiti con due tipi diversi">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-03/src/main.rs:here}}
```

</Listing>

Il compilatore ci dà questo errore:

```console
{{#include ../listings/ch13-functional-features/listing-13-03/output.txt}}
```

La prima volta che chiamiamo `example_closure` con il valore `String`, il compilatore inferisce il tipo di `x` e il tipo di ritorno della closure come `String`. Quei tipi sono poi bloccati nella closure in `example_closure`, e otteniamo un errore di tipo quando proviamo successivamente a usare un tipo diverso con la stessa closure.

{{#quiz ../quizzes/ch13-01-closures-sec1.toml}}

### Catturare riferimenti o spostare l'ownership {#capturing-references-or-moving-ownership}

Le closure possono catturare valori dal loro ambiente in tre modi, che corrispondono direttamente ai tre modi in cui una funzione può prendere un parametro: prestito (borrowing) immutabile, prestito mutabile e assunzione di ownership. La closure deciderà quale di questi usare in base a ciò che il corpo della funzione fa con i valori catturati.

Nella Lista 13-4, definiamo una closure che cattura un riferimento immutabile al vettore chiamato `list` perché ha bisogno solo di un riferimento immutabile per stampare il valore.

<Listing number="13-4" file-name="src/main.rs" caption="Definizione e chiamata di una closure che cattura un riferimento immutabile">

```rust
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-04/src/main.rs}}
```

</Listing>

Questo esempio illustra anche che una variabile può legarsi a una definizione di closure, e possiamo successivamente chiamare la closure usando il nome della variabile e le parentesi come se il nome della variabile fosse un nome di funzione.

Poiché possiamo avere più riferimenti immutabili a `list` allo stesso tempo, `list` è ancora accessibile dal codice prima della definizione della closure, dopo la definizione della closure ma prima che la closure venga chiamata, e dopo che la closure è stata chiamata. Questo codice compila, viene eseguito e stampa:

```console
{{#include ../listings/ch13-functional-features/listing-13-04/output.txt}}
```

Successivamente, nella Lista 13-5, modifichiamo il corpo della closure in modo che aggiunga un elemento al vettore `list`. La closure ora cattura un riferimento mutabile.

<Listing number="13-5" file-name="src/main.rs" caption="Definizione e chiamata di una closure che cattura un riferimento mutabile">

```rust
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-05/src/main.rs}}
```

</Listing>

Questo codice compila, viene eseguito e stampa:

```console
{{#include ../listings/ch13-functional-features/listing-13-05/output.txt}}
```

Nota che non c'è più un `println!` tra la definizione e la chiamata della closure `borrows_mutably`: quando `borrows_mutably` è definita, cattura un riferimento mutabile a `list`. Non usiamo la closure di nuovo dopo che la closure è stata chiamata, quindi il prestito mutabile termina. Tra la definizione della closure e la chiamata della closure, un prestito immutabile per stampare non è consentito, perché nessun altro prestito è consentito quando c'è un prestito mutabile. Prova ad aggiungere un `println!` lì per vedere quale messaggio di errore ottieni!

Se vuoi forzare la closure a prendere l'ownership dei valori che usa nell'ambiente anche se il corpo della closure non ha strettamente bisogno dell'ownership, puoi usare la parola chiave `move` prima della lista dei parametri.

Questa tecnica è principalmente utile quando si passa una closure a un nuovo thread per spostare i dati in modo che siano di proprietà del nuovo thread. Discuteremo i thread e perché vorresti usarli in dettaglio nel Capitolo 16 quando parleremo di concorrenza, ma per ora, esploriamo brevemente l'avvio di un nuovo thread usando una closure che ha bisogno della parola chiave `move`. La Lista 13-6 mostra la Lista 13-4 modificata per stampare il vettore in un nuovo thread piuttosto che nel thread principale.

<Listing number="13-6" file-name="src/main.rs" caption="Uso di `move` per forzare la closure per il thread a prendere l'ownership di `list`">

```rust
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-06/src/main.rs}}
```

</Listing>

Avviamo un nuovo thread, dando al thread una closure da eseguire come argomento. Il corpo della closure stampa la lista. Nella Lista 13-4, la closure catturava solo `list` usando un riferimento immutabile perché quella era la minima quantità di accesso a `list` necessaria per stamparla. In questo esempio, anche se il corpo della closure ha ancora bisogno solo di un riferimento immutabile, dobbiamo specificare che `list` dovrebbe essere spostato nella closure mettendo la parola chiave `move` all'inizio della definizione della closure. Se il thread principale avesse eseguito più operazioni prima di chiamare `join` sul nuovo thread, il nuovo thread potrebbe finire prima che il resto del thread principale finisca, o il thread principale potrebbe finire per primo. Se il thread principale avesse mantenuto l'ownership di `list` ma fosse terminato prima del nuovo thread e avesse rilasciato `list`, il riferimento immutabile nel thread sarebbe stato invalido. Pertanto, il compilatore richiede che `list` sia spostato nella closure data al nuovo thread in modo che il riferimento sia valido. Prova a rimuovere la parola chiave `move` o a usare `list` nel thread principale dopo che la closure è definita per vedere quali errori del compilatore ottieni!

<!-- Old headings. Do not remove or links may break. -->

<a id="storing-closures-using-generic-parameters-and-the-fn-traits"></a>
<a id="limitations-of-the-cacher-implementation"></a>
<a id="moving-captured-values-out-of-the-closure-and-the-fn-traits"></a>
<a id="moving-captured-values-out-of-closures-and-the-fn-traits"></a>

### Spostare i valori catturati fuori dalle closure {#moving-captured-values-out-of-closures}

Una volta che una closure ha catturato un riferimento o ha catturato l'ownership di un valore dall'ambiente in cui la closure è definita (influenzando così cosa, se qualcosa, viene spostato _dentro_ la closure), il codice nel corpo della closure definisce cosa succede ai riferimenti o ai valori quando la closure viene valutata in seguito (influenzando così cosa, se qualcosa, viene spostato _fuori_ dalla closure).

Un corpo di closure può fare una delle seguenti cose: spostare un valore catturato fuori dalla closure, mutare il valore catturato, non spostare né mutare il valore, o non catturare nulla dall'ambiente per iniziare.

Il modo in cui una closure cattura e gestisce i valori dall'ambiente influenza quali trait la closure implementa, e i trait sono il modo in cui funzioni e struct possono specificare quali tipi di closure possono usare. Le closure implementeranno automaticamente uno, due o tutti e tre di questi trait `Fn`, in modo additivo, a seconda di come il corpo della closure gestisce i valori:

* `FnOnce` si applica alle closure che possono essere chiamate una volta. Tutte le closure implementano almeno questo trait perché tutte le closure possono essere chiamate. Una closure che sposta i valori catturati fuori dal suo corpo implementerà solo `FnOnce` e nessuno degli altri trait `Fn` perché può essere chiamata solo una volta.
* `FnMut` si applica alle closure che non spostano i valori catturati fuori dal loro corpo ma potrebbero mutare i valori catturati. Queste closure possono essere chiamate più di una volta.
* `Fn` si applica alle closure che non spostano i valori catturati fuori dal loro corpo e non mutano i valori catturati, così come alle closure che non catturano nulla dal loro ambiente. Queste closure possono essere chiamate più di una volta senza mutare il loro ambiente, il che è importante in casi come chiamare una closure più volte contemporaneamente.

Diamo un'occhiata alla definizione del metodo `unwrap_or_else` su `Option<T>` che abbiamo usato nella Lista 13-1:

```rust,ignore
impl<T> Option<T> {
    pub fn unwrap_or_else<F>(self, f: F) -> T
    where
        F: FnOnce() -> T
    {
        match self {
            Some(x) => x,
            None => f(),
        }
    }
}
```

Ricorda che `T` è il tipo generico che rappresenta il tipo del valore nella variante `Some` di un `Option`. Quel tipo `T` è anche il tipo di ritorno della funzione `unwrap_or_else`: il codice che chiama `unwrap_or_else` su un `Option<String>`, ad esempio, otterrà una `String`.

Successivamente, nota che la funzione `unwrap_or_else` ha il parametro di tipo generico aggiuntivo `F`. Il tipo `F` è il tipo del parametro chiamato `f`, che è la closure che forniamo quando chiamiamo `unwrap_or_else`.

Il vincolo di trait specificato sul tipo generico `F` è `FnOnce() -> T`, il che significa che `F` deve essere in grado di essere chiamato una volta, non prendere argomenti e restituire un `T`. L'uso di `FnOnce` nel vincolo di trait esprime il vincolo che `unwrap_or_else` non chiamerà `f` più di una volta. Nel corpo di `unwrap_or_else`, possiamo vedere che se l'`Option` è `Some`, `f` non sarà chiamata. Se l'`Option` è `None`, `f` sarà chiamata una volta. Poiché tutte le closure implementano `FnOnce`, `unwrap_or_else` accetta tutti e tre i tipi di closure ed è il più flessibile possibile.

> Nota: Se ciò che vogliamo fare non richiede di catturare un valore dall'ambiente, possiamo usare il nome di una funzione piuttosto che una closure dove abbiamo bisogno di qualcosa che implementi uno dei trait `Fn`. Ad esempio, su un valore `Option<Vec<T>>`, potremmo chiamare `unwrap_or_else(Vec::new)` per ottenere un nuovo vettore vuoto se il valore è `None`. Il compilatore implementa automaticamente quale dei trait `Fn` è applicabile per una definizione di funzione.

Ora diamo un'occhiata al metodo della libreria standard `sort_by_key`, definito sulle slice, per vedere come differisce da `unwrap_or_else` e perché `sort_by_key` usa `FnMut` invece di `FnOnce` per il vincolo di trait. La closure riceve un argomento sotto forma di riferimento all'elemento corrente nella slice considerata e restituisce un valore di tipo `K` che può essere ordinato. Questa funzione è utile quando si vuole ordinare una slice per un particolare attributo di ogni elemento. Nella Lista 13-7, abbiamo una lista di istanze `Rectangle` e usiamo `sort_by_key` per ordinarle per il loro attributo `width` dal basso verso l'alto.

<Listing number="13-7" file-name="src/main.rs" caption="Uso di `sort_by_key` per ordinare i rettangoli per larghezza">

```rust
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-07/src/main.rs}}
```

</Listing>

Questo codice stampa:

```console
{{#include ../listings/ch13-functional-features/listing-13-07/output.txt}}
```

La ragione per cui `sort_by_key` è definito per prendere una closure `FnMut` è che chiama la closure più volte: una volta per ogni elemento nella slice. La closure `|r| r.width` non cattura, muta o sposta nulla fuori dal suo ambiente, quindi soddisfa i requisiti del vincolo di trait.

Al contrario, la Lista 13-8 mostra un esempio di una closure che implementa solo il trait `FnOnce`, perché sposta un valore fuori dall'ambiente. Il compilatore non ci permetterà di usare questa closure con `sort_by_key`.

<Listing number="13-8" file-name="src/main.rs" caption="Tentativo di usare una closure `FnOnce` con `sort_by_key`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-08/src/main.rs}}
```

</Listing>

Questo è un modo contorto e complicato (che non funziona) per provare a contare il numero di volte in cui `sort_by_key` chiama la closure quando ordina `list`. Questo codice tenta di fare questo conteggio spingendo `value`—una `String` dall'ambiente della closure—nel vettore `sort_operations`. La closure cattura `value` e poi sposta `value` fuori dalla closure trasferendo l'ownership di `value` al vettore `sort_operations`. Questa closure può essere chiamata una volta; provare a chiamarla una seconda volta non funzionerebbe, perché `value` non sarebbe più nell'ambiente per essere spinto di nuovo in `sort_operations`! Pertanto, questa closure implementa solo `FnOnce`. Quando proviamo a compilare questo codice, otteniamo questo errore che `value` non può essere spostato fuori dalla closure perché la closure deve implementare `FnMut`:

```console
{{#include ../listings/ch13-functional-features/listing-13-08/output.txt}}
```

L'errore punta alla riga nel corpo della closure che sposta `value` fuori dall'ambiente. Per correggere questo, dobbiamo cambiare il corpo della closure in modo che non sposti valori fuori dall'ambiente. Mantenere un contatore nell'ambiente e incrementare il suo valore nel corpo della closure è un modo più diretto per contare il numero di volte in cui la closure viene chiamata. La closure nella Lista 13-9 funziona con `sort_by_key` perché cattura solo un riferimento mutabile al contatore `num_sort_operations` e può quindi essere chiamata più di una volta.

<Listing number="13-9" file-name="src/main.rs" caption="L'uso di una closure `FnMut` con `sort_by_key` è consentito.">

```rust
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-09/src/main.rs}}
```

</Listing>

<!-- TODO: consider adding a section on the use<> operator -->

In sintesi, i trait `Fn` sono importanti quando si definiscono o usano funzioni o tipi che fanno uso di closure. Nella prossima sezione, discuteremo gli iteratori. Molti metodi degli iteratori prendono argomenti closure, quindi tieni a mente questi dettagli sulle closure mentre continuiamo!

{{#quiz ../quizzes/ch13-01-closures-sec2.toml}}

[unwrap-or-else]: https://doc.rust-lang.org/std/option/enum.Option.html#method.unwrap_or_else
[lifetime elision]: ch10-03-lifetime-syntax.html#lifetime-elision
