## Un programma di esempio che usa gli struct {#an-example-program-using-structs}

Per capire quando potremmo voler usare gli struct, scriviamo un programma che
calcola l'area di un rettangolo. Inizieremo usando singole variabili e poi
rifattorizzeremo il programma finché non useremo gli struct al loro posto.

Creiamo un nuovo progetto binario con Cargo chiamato _rectangles_ che prenderà
la larghezza e l'altezza di un rettangolo specificate in pixel e calcolerà
l'area del rettangolo. La Lista 5-8 mostra un breve programma con un modo per
fare esattamente questo nel file _src/main.rs_ del nostro progetto.

<Listing number="5-8" file-name="src/main.rs" caption="Calcolo dell'area di un rettangolo specificato da variabili separate di larghezza e altezza">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-08/src/main.rs:all}}
```

</Listing>

Ora, esegui questo programma usando `cargo run`:

```console
{{#include ../listings/ch05-using-structs-to-structure-related-data/listing-05-08/output.txt}}
```

Questo codice riesce a calcolare l'area del rettangolo chiamando la funzione
`area` con ciascuna dimensione, ma possiamo fare di più per rendere questo
codice chiaro e leggibile.

Il problema con questo codice è evidente nella firma di `area`:

```rust,ignore
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-08/src/main.rs:here}}
```

La funzione `area` dovrebbe calcolare l'area di un rettangolo, ma la funzione
che abbiamo scritto ha due parametri, e non è chiaro in nessun punto del nostro
programma che i parametri sono correlati. Sarebbe più leggibile e più gestibile
raggruppare larghezza e altezza insieme. Abbiamo già discusso un modo per farlo
nella sezione ["Il tipo Tuple"][the-tuple-type]<!-- ignore --> del Capitolo 3:
usando le tuple.

### Rifattorizzazione con le tuple {#refactoring-with-tuples}

La Lista 5-9 mostra un'altra versione del nostro programma che usa le tuple.

<Listing number="5-9" file-name="src/main.rs" caption="Specificare la larghezza e l'altezza del rettangolo con una tupla">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-09/src/main.rs}}
```

</Listing>

In un certo senso, questo programma è migliore. Le tuple ci permettono di
aggiungere un po' di struttura, e ora passiamo solo un argomento. Ma in un altro
senso, questa versione è meno chiara: le tuple non danno nomi ai loro elementi,
quindi dobbiamo indicizzare le parti della tupla, rendendo il nostro calcolo
meno ovvio.

Confondere la larghezza e l'altezza non avrebbe importanza per il calcolo
dell'area, ma se volessimo disegnare il rettangolo sullo schermo, sarebbe
importante! Dovremmo tenere a mente che `width` è l'indice `0` della tupla e
`height` è l'indice `1` della tupla. Sarebbe ancora più difficile per qualcun
altro capirlo e tenerlo a mente se dovesse usare il nostro codice. Poiché non
abbiamo comunicato il significato dei nostri dati nel codice, ora è più facile
introdurre errori.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="refactoring-with-structs-adding-more-meaning"></a>

### Rifattorizzazione con gli struct {#refactoring-with-structs}

Usiamo gli struct per aggiungere significato etichettando i dati. Possiamo
trasformare la tupla che stiamo usando in uno struct con un nome per l'insieme
e nomi per le parti, come mostrato nella Lista 5-10.

<Listing number="5-10" file-name="src/main.rs" caption="Definire uno struct `Rectangle`">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-10/src/main.rs}}
```

</Listing>

Qui, abbiamo definito uno struct e lo abbiamo chiamato `Rectangle`. All'interno
delle parentesi graffe, abbiamo definito i campi come `width` e `height`,
entrambi di tipo `u32`. Poi, in `main`, abbiamo creato una specifica istanza di
`Rectangle` che ha una larghezza di `30` e un'altezza di `50`.

La nostra funzione `area` è ora definita con un parametro, che abbiamo chiamato
`rectangle`, il cui tipo è un prestito (borrowing) immutabile di un'istanza
dello struct `Rectangle`. Come menzionato nel Capitolo 4, vogliamo prendere in
prestito lo struct piuttosto che assumerne l'ownership. In questo modo, `main`
mantiene la sua ownership e può continuare a usare `rect1`, ed è per questo che
usiamo il `&` nella firma della funzione e dove chiamiamo la funzione.

La funzione `area` accede ai campi `width` e `height` dell'istanza di
`Rectangle` (nota che accedere ai campi di un'istanza di uno struct preso in
prestito non sposta i valori dei campi, motivo per cui vedi spesso prestiti di
struct). La nostra firma della funzione per `area` ora dice esattamente ciò che
intendiamo: Calcola l'area di `Rectangle`, usando i suoi campi `width` e
`height`. Questo comunica che la larghezza e l'altezza sono correlate tra loro,
e dà nomi descrittivi ai valori invece di usare i valori di indice della tupla
`0` e `1`. Questo è un vantaggio per la chiarezza.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="adding-useful-functionality-with-derived-traits"></a>

### Aggiungere funzionalità con trait derivati {#adding-functionality-with-derived-traits}

Sarebbe utile poter stampare un'istanza di `Rectangle` mentre stiamo facendo il
debug del nostro programma e vedere i valori di tutti i suoi campi. La Lista
5-11 prova a usare la [`println!` macro][println]<!-- ignore --> come abbiamo
fatto nei capitoli precedenti. Questo non funzionerà, tuttavia.

<Listing number="5-11" file-name="src/main.rs" caption="Tentativo di stampare un'istanza di `Rectangle`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-11/src/main.rs}}
```

</Listing>

Quando compiliamo questo codice, otteniamo un errore con questo messaggio
principale:

```text
{{#include ../listings/ch05-using-structs-to-structure-related-data/listing-05-11/output.txt:3}}
```

La macro `println!` può fare molti tipi di formattazione, e per impostazione
predefinita, le parentesi graffe dicono a `println!` di usare una formattazione
nota come `Display`: output destinato al consumo diretto dell'utente finale. I
tipi primitivi che abbiamo visto finora implementano `Display` per impostazione
predefinita perché c'è solo un modo in cui vorresti mostrare un `1` o qualsiasi
altro tipo primitivo a un utente. Ma con gli struct, il modo in cui `println!`
dovrebbe formattare l'output è meno chiaro perché ci sono più possibilità di
visualizzazione: Vuoi le virgole o no? Vuoi stampare le parentesi graffe?
Dovrebbero essere mostrati tutti i campi? A causa di questa ambiguità, Rust non
cerca di indovinare cosa vogliamo, e gli struct non hanno un'implementazione
fornita di `Display` da usare con `println!` e il segnaposto `{}`.

Se continuiamo a leggere gli errori, troveremo questa nota utile:

```text
{{#include ../listings/ch05-using-structs-to-structure-related-data/listing-05-11/output.txt:9:10}}
```

Proviamolo! La chiamata alla macro `println!` ora assomiglierà a `println!("rect1 is
{rect1:?}");`. Mettere il specificatore `:?` dentro le parentesi graffe dice a
`println!` che vogliamo usare un formato di output chiamato `Debug`. Il trait
`Debug` ci permette di stampare il nostro struct in un modo utile per gli
sviluppatori, così possiamo vedere il suo valore mentre facciamo il debug del
nostro codice.

Compila il codice con questa modifica. Dannazione! Otteniamo ancora un errore:

```text
{{#include ../listings/ch05-using-structs-to-structure-related-data/output-only-01-debug/output.txt:3}}
```

Ma ancora una volta, il compilatore ci dà una nota utile:

```text
{{#include ../listings/ch05-using-structs-to-structure-related-data/output-only-01-debug/output.txt:9:10}}
```

Rust _include_ funzionalità per stampare informazioni di debug, ma dobbiamo
optare esplicitamente per rendere disponibile quella funzionalità per il nostro
struct. Per farlo, aggiungiamo l'attributo esterno `#[derive(Debug)]` appena
prima della definizione dello struct, come mostrato nella Lista 5-12.

<Listing number="5-12" file-name="src/main.rs" caption="Aggiungere l'attributo per derivare il trait `Debug` e stampare l'istanza di `Rectangle` usando la formattazione debug">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-12/src/main.rs}}
```

</Listing>

Ora quando eseguiamo il programma, non otterremo errori, e vedremo il seguente
output:

```console
{{#include ../listings/ch05-using-structs-to-structure-related-data/listing-05-12/output.txt}}
```

Bene! Non è l'output più bello, ma mostra i valori di tutti i campi per questa
istanza, il che aiuterebbe sicuramente durante il debug. Quando abbiamo struct
più grandi, è utile avere un output che sia un po' più facile da leggere; in
quei casi, possiamo usare `{:#?}` invece di `{:?}` nella stringa `println!`. In
questo esempio, usare lo stile `{:#?}` produrrà il seguente output:

```console
{{#include ../listings/ch05-using-structs-to-structure-related-data/output-only-02-pretty-debug/output.txt}}
```

Un altro modo per stampare un valore usando il formato `Debug` è usare la
[`dbg!` macro][dbg]<!-- ignore -->, che assume l'ownership di un'espressione (a
differenza di `println!`, che prende un riferimento), stampa il nome del file e
il numero di riga dove quella chiamata alla macro `dbg!` avviene nel tuo codice
insieme al valore risultante di quell'espressione, e restituisce l'ownership
del valore.

> Nota: Chiamare la macro `dbg!` stampa sullo stream di console di errore
> standard (`stderr`), a differenza di `println!`, che stampa sullo stream di
> console di output standard (`stdout`). Parleremo più di `stderr` e `stdout`
> nella [sezione "Reindirizzare gli errori allo stderr" nel Capitolo
> 12][err]<!-- ignore -->.

Ecco un esempio in cui siamo interessati al valore che viene assegnato al campo
`width`, così come al valore dell'intero struct in `rect1`:

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/no-listing-05-dbg-macro/src/main.rs}}
```

Possiamo mettere `dbg!` attorno all'espressione `30 * scale` e, poiché `dbg!`
restituisce l'ownership del valore dell'espressione, il campo `width` otterrà lo
stesso valore come se non avessimo la chiamata `dbg!` lì. Non vogliamo che
`dbg!` assuma l'ownership di `rect1`, quindi usiamo un riferimento a `rect1`
nella chiamata successiva. Ecco come appare l'output di questo esempio:

```console
{{#include ../listings/ch05-using-structs-to-structure-related-data/no-listing-05-dbg-macro/output.txt}}
```

Possiamo vedere che la prima parte dell'output proviene dalla riga 10 di
_src/main.rs_ dove stiamo facendo il debug dell'espressione `30 * scale`, e il
suo valore risultante è `60` (la formattazione `Debug` implementata per gli
interi è stampare solo il loro valore). La chiamata `dbg!` alla riga 14 di
_src/main.rs_ stampa il valore di `&rect1`, che è lo struct `Rectangle`. Questo
output usa la formattazione `Debug` carina del tipo `Rectangle`. La macro `dbg!`
può essere davvero utile quando stai cercando di capire cosa sta facendo il tuo
codice!

Oltre al trait `Debug`, Rust ha fornito una serie di trait che possiamo usare
con l'attributo `derive` che possono aggiungere comportamenti utili ai nostri
tipi personalizzati. Quei trait e i loro comportamenti sono elencati
nell'[Appendice C][app-c]<!-- ignore -->. Tratteremo come implementare questi
trait con comportamenti personalizzati e come creare i tuoi propri trait nel
Capitolo 10. Ci sono anche molti altri attributi oltre a `derive`; per ulteriori
informazioni, vedi [la sezione "Attributi" della Rust Reference][attributes].

La nostra funzione `area` è molto specifica: calcola solo l'area dei rettangoli.
Sarebbe utile legare questo comportamento più strettamente al nostro struct
`Rectangle` perché non funzionerà con nessun altro tipo. Vediamo come possiamo
continuare a rifattorizzare questo codice trasformando la funzione `area` in un
metodo `area` definito sul nostro tipo `Rectangle`.

{{#quiz ../quizzes/ch05-02-example-structs.toml}}

[the-tuple-type]: ch03-02-data-types.html#the-tuple-type
[app-c]: appendix-03-derivable-traits.md
[println]: https://doc.rust-lang.org/std/macro.println.html
[dbg]: https://doc.rust-lang.org/std/macro.dbg.html
[err]: ch12-06-writing-to-stderr-instead-of-stdout.html
[attributes]: https://doc.rust-lang.org/reference/attributes.html
