## Trait avanzati {#advanced-traits}

Abbiamo trattato i trait per la prima volta nella sezione [“Definire comportamenti condivisi con i trait”][traits]<!-- ignore --> del Capitolo 10, ma non abbiamo discusso i dettagli più avanzati. Ora che sai di più su Rust, possiamo addentrarci nei dettagli più complessi.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="specifying-placeholder-types-in-trait-definitions-with-associated-types"></a>
<a id="associated-types"></a>

### Definire trait con tipi associati {#defining-traits-with-associated-types}

I _tipi associati_ collegano un segnaposto di tipo a un trait in modo che le definizioni dei metodi del trait possano utilizzare questi segnaposto nelle loro firme. L'implementatore di un trait specificherà il tipo concreto da usare al posto del segnaposto per l'implementazione particolare. In questo modo, possiamo definire un trait che utilizza alcuni tipi senza dover sapere esattamente quali siano fino a quando il trait non viene implementato.

Abbiamo descritto la maggior parte delle funzionalità avanzate in questo capitolo come raramente necessarie. I tipi associati sono una via di mezzo: vengono usati meno frequentemente delle funzionalità spiegate nel resto del libro, ma più comunemente rispetto a molte delle altre funzionalità discusse in questo capitolo.

Un esempio di un trait con un tipo associato è il trait `Iterator` fornito dalla libreria standard. Il tipo associato si chiama `Item` e rappresenta il tipo dei valori su cui il tipo che implementa il trait `Iterator` sta iterando. La definizione del trait `Iterator` è mostrata nella Lista 20-13.

<Listing number="20-13" caption="La definizione del trait `Iterator` che ha un tipo associato `Item`">

```rust,noplayground
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-13/src/lib.rs}}
```

</Listing>

Il tipo `Item` è un segnaposto, e la definizione del metodo `next` mostra che restituirà valori di tipo `Option<Self::Item>`. Gli implementatori del trait `Iterator` specificheranno il tipo concreto per `Item`, e il metodo `next` restituirà un `Option` contenente un valore di quel tipo concreto.

I tipi associati potrebbero sembrare un concetto simile ai generici, in quanto questi ultimi ci permettono di definire una funzione senza specificare quali tipi può gestire. Per esaminare la differenza tra i due concetti, daremo un'occhiata a un'implementazione del trait `Iterator` su un tipo chiamato `Counter` che specifica che il tipo `Item` è `u32`:

<Listing file-name="src/lib.rs">

```rust,ignore
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-22-iterator-on-counter/src/lib.rs:ch19}}
```

</Listing>

Questa sintassi sembra paragonabile a quella dei generici. Quindi, perché non definire semplicemente il trait `Iterator` con i generici, come mostrato nella Lista 20-14?

<Listing number="20-14" caption="Una definizione ipotetica del trait `Iterator` usando i generici">

```rust,noplayground
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-14/src/lib.rs}}
```

</Listing>

La differenza è che quando si usano i generici, come nella Lista 20-14, dobbiamo annotare i tipi in ogni implementazione; poiché possiamo anche implementare `Iterator<String> for Counter` o qualsiasi altro tipo, potremmo avere più implementazioni di `Iterator` per `Counter`. In altre parole, quando un trait ha un parametro generico, può essere implementato per un tipo più volte, cambiando i tipi concreti dei parametri di tipo generico ogni volta. Quando usiamo il metodo `next` su `Counter`, dovremmo fornire annotazioni di tipo per indicare quale implementazione di `Iterator` vogliamo usare.

Con i tipi associati, non abbiamo bisogno di annotare i tipi, perché non possiamo implementare un trait su un tipo più volte. Nella Lista 20-13 con la definizione che usa i tipi associati, possiamo scegliere quale sarà il tipo di `Item` solo una volta perché può esserci solo un `impl Iterator for Counter`. Non dobbiamo specificare che vogliamo un iteratore di valori `u32` ogni volta che chiamiamo `next` su `Counter`.

I tipi associati diventano anche parte del contratto del trait: gli implementatori del trait devono fornire un tipo da usare al posto del segnaposto del tipo associato. I tipi associati spesso hanno un nome che descrive come verrà usato il tipo, e documentare il tipo associato nella documentazione dell'API è una buona pratica.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="default-generic-type-parameters-and-operator-overloading"></a>

### Usare parametri di tipo generico di default e sovraccarico degli operatori {#using-default-generic-parameters-and-operator-overloading}

Quando usiamo i parametri di tipo generico, possiamo specificare un tipo concreto di default per il tipo generico. Questo elimina la necessità per gli implementatori del trait di specificare un tipo concreto se il tipo di default funziona. Si specifica un tipo di default quando si dichiara un tipo generico con la sintassi `<PlaceholderType=ConcreteType>`.

Un ottimo esempio di una situazione in cui questa tecnica è utile è con il _sovraccarico degli operatori_, in cui si personalizza il comportamento di un operatore (come `+`) in situazioni particolari.

Rust non ti permette di creare i tuoi operatori o di sovraccaricare operatori arbitrari. Ma puoi sovraccaricare le operazioni e i trait corrispondenti elencati in `std::ops` implementando i trait associati all'operatore. Ad esempio, nella Lista 20-15, sovraccarichiamo l'operatore `+` per sommare due istanze di `Point`. Lo facciamo implementando il trait `Add` su una struct `Point`.

<Listing number="20-15" file-name="src/main.rs" caption="Implementare il trait `Add` per sovraccaricare l'operatore `+` per le istanze di `Point`">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-15/src/main.rs}}
```

</Listing>

Il metodo `add` somma i valori `x` di due istanze di `Point` e i valori `y` di due istanze di `Point` per creare un nuovo `Point`. Il trait `Add` ha un tipo associato chiamato `Output` che determina il tipo restituito dal metodo `add`.

Il tipo generico di default in questo codice è all'interno del trait `Add`. Ecco la sua definizione:

```rust
trait Add<Rhs=Self> {
    type Output;

    fn add(self, rhs: Rhs) -> Self::Output;
}
```

Questo codice dovrebbe sembrarti generalmente familiare: un trait con un metodo e un tipo associato. La parte nuova è `Rhs=Self`: questa sintassi è chiamata _parametri di tipo di default_. Il parametro di tipo generico `Rhs` (abbreviazione di "right-hand side", lato destro) definisce il tipo del parametro `rhs` nel metodo `add`. Se non specifichiamo un tipo concreto per `Rhs` quando implementiamo il trait `Add`, il tipo di `Rhs` sarà di default `Self`, che sarà il tipo su cui stiamo implementando `Add`.

Quando abbiamo implementato `Add` per `Point`, abbiamo usato il default per `Rhs` perché volevamo sommare due istanze di `Point`. Vediamo un esempio di implementazione del trait `Add` in cui vogliamo personalizzare il tipo `Rhs` invece di usare il default.

Abbiamo due struct, `Millimeters` e `Meters`, che contengono valori in unità diverse. Questo sottile involucro di un tipo esistente in un'altra struct è noto come _pattern newtype_, che descriviamo in dettaglio nella sezione [“Implementare trait esterni con il pattern Newtype”][newtype]<!-- ignore -->. Vogliamo sommare valori in millimetri a valori in metri e far sì che l'implementazione di `Add` esegua la conversione correttamente. Possiamo implementare `Add` per `Millimeters` con `Meters` come `Rhs`, come mostrato nella Lista 20-16.

<Listing number="20-16" file-name="src/lib.rs" caption="Implementare il trait `Add` su `Millimeters` per sommare `Millimeters` e `Meters`">

```rust,noplayground
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-16/src/lib.rs}}
```

</Listing>

Per sommare `Millimeters` e `Meters`, specifichiamo `impl Add<Meters>` per impostare il valore del parametro di tipo `Rhs` invece di usare il default `Self`.

Userai i parametri di tipo di default in due modi principali:

1. Per estendere un tipo senza rompere il codice esistente
2. Per consentire la personalizzazione in casi specifici di cui la maggior parte degli utenti non avrà bisogno

Il trait `Add` della libreria standard è un esempio del secondo scopo: di solito sommi due tipi simili, ma il trait `Add` fornisce la possibilità di personalizzare oltre questo. Usare un parametro di tipo di default nella definizione del trait `Add` significa che non devi specificare il parametro extra la maggior parte delle volte. In altre parole, non è necessario un po' di boilerplate di implementazione, rendendo il trait più facile da usare.

Il primo scopo è simile al secondo ma al contrario: se vuoi aggiungere un parametro di tipo a un trait esistente, puoi dargli un default per consentire l'estensione della funzionalità del trait senza rompere il codice di implementazione esistente.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="fully-qualified-syntax-for-disambiguation-calling-methods-with-the-same-name"></a>
<a id="disambiguating-between-methods-with-the-same-name"></a>

### Disambiguare tra metodi con lo stesso nome {#disambiguating-between-identically-named-methods}

Niente in Rust impedisce a un trait di avere un metodo con lo stesso nome di un metodo di un altro trait, né Rust ti impedisce di implementare entrambi i trait su un tipo. È anche possibile implementare un metodo direttamente sul tipo con lo stesso nome dei metodi dei trait.

Quando chiami metodi con lo stesso nome, dovrai dire a Rust quale vuoi usare. Considera il codice nella Lista 20-17 dove abbiamo definito due trait, `Pilot` e `Wizard`, che hanno entrambi un metodo chiamato `fly`. Poi implementiamo entrambi i trait su un tipo `Human` che ha già un metodo chiamato `fly` implementato su di esso. Ogni metodo `fly` fa qualcosa di diverso.

<Listing number="20-17" file-name="src/main.rs" caption="Due trait sono definiti per avere un metodo `fly` e sono implementati sul tipo `Human`, e un metodo `fly` è implementato direttamente su `Human`.">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-17/src/main.rs:here}}
```

</Listing>

Quando chiamiamo `fly` su un'istanza di `Human`, il compilatore chiama di default il metodo che è implementato direttamente sul tipo, come mostrato nella Lista 20-18.

<Listing number="20-18" file-name="src/main.rs" caption="Chiamare `fly` su un'istanza di `Human`">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-18/src/main.rs:here}}
```

</Listing>

Eseguendo questo codice verrà stampato `*waving arms furiously*`, mostrando che Rust ha chiamato il metodo `fly` implementato direttamente su `Human`.

Per chiamare i metodi `fly` dal trait `Pilot` o dal trait `Wizard`, dobbiamo usare una sintassi più esplicita per specificare quale metodo `fly` intendiamo. La Lista 20-19 dimostra questa sintassi.

<Listing number="20-19" file-name="src/main.rs" caption="Specificare quale metodo `fly` del trait vogliamo chiamare">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-19/src/main.rs:here}}
```

</Listing>

Specificare il nome del trait prima del nome del metodo chiarisce a Rust quale implementazione di `fly` vogliamo chiamare. Potremmo anche scrivere `Human::fly(&person)`, che è equivalente a `person.fly()` che abbiamo usato nella Lista 20-19, ma è un po' più lungo da scrivere se non abbiamo bisogno di disambiguare.

Eseguendo questo codice viene stampato quanto segue:

```console
{{#include ../listings/ch20-advanced-features/listing-20-19/output.txt}}
```

Poiché il metodo `fly` prende un parametro `self`, se avessimo due _tipi_ che implementano entrambi un _trait_, Rust potrebbe capire quale implementazione di un trait usare in base al tipo di `self`.

Tuttavia, le funzioni associate che non sono metodi non hanno un parametro `self`. Quando ci sono più tipi o trait che definiscono funzioni non-metodo con lo stesso nome della funzione, Rust non sa sempre a quale tipo ti riferisci a meno che tu non usi la sintassi completamente qualificata. Ad esempio, nella Lista 20-20, creiamo un trait per un rifugio per animali che vuole chiamare tutti i cuccioli di cane Spot. Creiamo un trait `Animal` con una funzione associata non-metodo `baby_name`. Il trait `Animal` è implementato per la struct `Dog`, sulla quale forniamo anche una funzione associata non-metodo `baby_name` direttamente.

<Listing number="20-20" file-name="src/main.rs" caption="Un trait con una funzione associata e un tipo con una funzione associata dello stesso nome che implementa anche il trait">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-20/src/main.rs}}
```

</Listing>

Implementiamo il codice per chiamare tutti i cuccioli Spot nella funzione associata `baby_name` che è definita su `Dog`. Il tipo `Dog` implementa anche il trait `Animal`, che descrive le caratteristiche che tutti gli animali hanno. I cuccioli di cane sono chiamati puppies, e questo è espresso nell'implementazione del trait `Animal` su `Dog` nella funzione `baby_name` associata al trait `Animal`.

In `main`, chiamiamo la funzione `Dog::baby_name`, che chiama la funzione associata definita su `Dog` direttamente. Questo codice stampa quanto segue:

```console
{{#include ../listings/ch20-advanced-features/listing-20-20/output.txt}}
```

Questa uscita non è ciò che volevamo. Vogliamo chiamare la funzione `baby_name` che fa parte del trait `Animal` che abbiamo implementato su `Dog` in modo che il codice stampi `A baby dog is called a puppy`. La tecnica di specificare il nome del trait che abbiamo usato nella Lista 20-19 non aiuta qui; se cambiamo `main` nel codice della Lista 20-21, otterremo un errore di compilazione.

<Listing number="20-21" file-name="src/main.rs" caption="Tentativo di chiamare la funzione `baby_name` dal trait `Animal`, ma Rust non sa quale implementazione usare">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-21/src/main.rs:here}}
```

</Listing>

Poiché `Animal::baby_name` non ha un parametro `self`, e potrebbero esserci altri tipi che implementano il trait `Animal`, Rust non può capire quale implementazione di `Animal::baby_name` vogliamo. Otterremo questo errore del compilatore:

```console
{{#include ../listings/ch20-advanced-features/listing-20-21/output.txt}}
```

Per disambiguare e dire a Rust che vogliamo usare l'implementazione di `Animal` per `Dog` invece dell'implementazione di `Animal` per qualche altro tipo, dobbiamo usare la sintassi completamente qualificata. La Lista 20-22 dimostra come usare la sintassi completamente qualificata.

<Listing number="20-22" file-name="src/main.rs" caption="Usare la sintassi completamente qualificata per specificare che vogliamo chiamare la funzione `baby_name` dal trait `Animal` come implementato su `Dog`">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-22/src/main.rs:here}}
```

</Listing>

Stiamo fornendo a Rust un'annotazione di tipo dentro le parentesi angolari, che indica che vogliamo chiamare il metodo `baby_name` dal trait `Animal` come implementato su `Dog` dicendo che vogliamo trattare il tipo `Dog` come un `Animal` per questa chiamata di funzione. Questo codice ora stamperà ciò che vogliamo:

```console
{{#include ../listings/ch20-advanced-features/listing-20-22/output.txt}}
```

In generale, la sintassi completamente qualificata è definita come segue:

```rust,ignore
<Type as Trait>::function(receiver_if_method, next_arg, ...);
```

Per le funzioni associate che non sono metodi, non ci sarebbe un `receiver`: ci sarebbe solo l'elenco degli altri argomenti. Potresti usare la sintassi completamente qualificata ovunque tu chiami funzioni o metodi. Tuttavia, ti è permesso omettere qualsiasi parte di questa sintassi che Rust può capire da altre informazioni nel programma. Devi usare questa sintassi più verbosa solo nei casi in cui ci sono più implementazioni che usano lo stesso nome e Rust ha bisogno di aiuto per identificare quale implementazione vuoi chiamare.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="using-supertraits-to-require-one-traits-functionality-within-another-trait"></a>

### Usare i supertrait {#using-supertraits}

A volte potresti scrivere una definizione di trait che dipende da un altro trait: per far sì che un tipo implementi il primo trait, vuoi richiedere che quel tipo implementi anche il secondo trait. Lo faresti così che la tua definizione di trait possa fare uso degli elementi associati del secondo trait. Il trait su cui la tua definizione di trait si basa è chiamato _supertrait_ del tuo trait.

Ad esempio, diciamo che vogliamo creare un trait `OutlinePrint` con un metodo `outline_print` che stamperà un dato valore formattato in modo che sia incorniciato da asterischi. Cioè, data una struct `Point` che implementa il trait `Display` della libreria standard per risultare in `(x, y)`, quando chiamiamo `outline_print` su un'istanza di `Point` che ha `1` per `x` e `3` per `y`, dovrebbe stampare quanto segue:

```text
**********
*        *
* (1, 3) *
*        *
**********
```

Nell'implementazione del metodo `outline_print`, vogliamo usare la funzionalità del trait `Display`. Pertanto, dobbiamo specificare che il trait `OutlinePrint` funzionerà solo per i tipi che implementano anche `Display` e forniscono la funzionalità di cui `OutlinePrint` ha bisogno. Possiamo farlo nella definizione del trait specificando `OutlinePrint: Display`. Questa tecnica è simile all'aggiunta di un vincolo di trait al trait. La Lista 20-23 mostra un'implementazione del trait `OutlinePrint`.

<Listing number="20-23" file-name="src/main.rs" caption="Implementare il trait `OutlinePrint` che richiede la funzionalità da `Display`">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-23/src/main.rs:here}}
```

</Listing>

Poiché abbiamo specificato che `OutlinePrint` richiede il trait `Display`, possiamo usare la funzione `to_string` che è implementata automaticamente per qualsiasi tipo che implementa `Display`. Se provassimo a usare `to_string` senza aggiungere i due punti e specificare il trait `Display` dopo il nome del trait, otterremmo un errore che dice che non è stato trovato alcun metodo chiamato `to_string` per il tipo `&Self` nell'ambito (scope) corrente.

Vediamo cosa succede quando proviamo a implementare `OutlinePrint` su un tipo che non implementa `Display`, come la struct `Point`:

<Listing file-name="src/main.rs">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-02-impl-outlineprint-for-point/src/main.rs:here}}
```

</Listing>

Otteniamo un errore che dice che `Display` è richiesto ma non implementato:

```console
{{#include ../listings/ch20-advanced-features/no-listing-02-impl-outlineprint-for-point/output.txt}}
```

Per correggere questo, implementiamo `Display` su `Point` e soddisfiamo il vincolo che `OutlinePrint` richiede, così:

<Listing file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/no-listing-03-impl-display-for-point/src/main.rs:here}}
```

</Listing>

Poi, implementare il trait `OutlinePrint` su `Point` compilerà con successo, e possiamo chiamare `outline_print` su un'istanza di `Point` per visualizzarla all'interno di un contorno di asterischi.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="using-the-newtype-pattern-to-implement-external-traits-on-external-types"></a>
<a id="using-the-newtype-pattern-to-implement-external-traits"></a>

### Implementare trait esterni con il pattern Newtype {#implementing-external-traits-with-the-newtype-pattern}

Nella sezione [“Implementare un trait su un tipo”][implementing-a-trait-on-a-type]<!-- ignore --> del Capitolo 10, abbiamo menzionato la regola dell'orfano che afferma che ci è permesso implementare un trait su un tipo solo se il trait o il tipo, o entrambi, sono locali alla nostra crate. È possibile aggirare questa restrizione usando il pattern newtype, che comporta la creazione di un nuovo tipo in una tuple struct. (Abbiamo trattato le tuple struct nella sezione [“Creare tipi diversi con le tuple struct”][tuple-structs]<!-- ignore --> del Capitolo 5.) La tuple struct avrà un campo e sarà un sottile involucro attorno al tipo per cui vogliamo implementare un trait. Poi, il tipo involucro è locale alla nostra crate, e possiamo implementare il trait sull'involucro. _Newtype_ è un termine che ha origine dal linguaggio di programmazione Haskell. Non c'è penalità di prestazioni a runtime per l'uso di questo pattern, e il tipo involucro è eliso al momento della compilazione.

Come esempio, diciamo che vogliamo implementare `Display` su `Vec<T>`, cosa che la regola dell'orfano ci impedisce di fare direttamente perché il trait `Display` e il tipo `Vec<T>` sono definiti fuori dalla nostra crate. Possiamo creare una struct `Wrapper` che contiene un'istanza di `Vec<T>`; poi, possiamo implementare `Display` su `Wrapper` e usare il valore `Vec<T>`, come mostrato nella Lista 20-24.

<Listing number="20-24" file-name="src/main.rs" caption="Creating a `Wrapper` type around `Vec<String>` per implementare `Display`">

```rust
{{#rustdoc_include ../listings/ch20-advanced-features/listing-20-24/src/main.rs}}
```

</Listing>

L'implementazione di `Display` usa `self.0` per accedere al `Vec<T>` interno perché `Wrapper` è una tuple struct e `Vec<T>` è l'elemento all'indice 0 nella tupla. Poi, possiamo usare la funzionalità del trait `Display` su `Wrapper`.

Lo svantaggio dell'uso di questa tecnica è che `Wrapper` è un nuovo tipo, quindi non ha i metodi del valore che contiene. Dovremmo implementare tutti i metodi di `Vec<T>` direttamente su `Wrapper` in modo che i metodi delegino a `self.0`, il che ci permetterebbe di trattare `Wrapper` esattamente come un `Vec<T>`. Se volessimo che il nuovo tipo avesse ogni metodo che il tipo interno ha, implementare il trait `Deref` su `Wrapper` per restituire il tipo interno sarebbe una soluzione (abbiamo discusso l'implementazione del trait `Deref` nella sezione [“Trattare i puntatori intelligenti come riferimenti regolari”][smart-pointer-deref]<!-- ignore --> del Capitolo 15). Se non volessimo che il tipo `Wrapper` avesse tutti i metodi del tipo interno, ad esempio per limitare il comportamento del tipo `Wrapper`, dovremmo implementare manualmente solo i metodi che vogliamo.

Questo pattern newtype è utile anche quando i trait non sono coinvolti. Cambiamo focus e diamo un'occhiata ad alcuni modi avanzati per interagire con il sistema di tipi di Rust.

{{#quiz ../quizzes/ch19-03-advanced-traits.toml}}

[newtype]: ch20-02-advanced-traits.html#implementing-external-traits-with-the-newtype-pattern
[implementing-a-trait-on-a-type]: ch10-02-traits.html#implementing-a-trait-on-a-type
[traits]: ch10-02-traits.html
[smart-pointer-deref]: ch15-02-deref.html#treating-smart-pointers-like-regular-references
[tuple-structs]: ch05-01-defining-structs.html#creating-different-types-with-tuple-structs
