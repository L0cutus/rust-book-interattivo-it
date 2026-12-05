# Tipi generici, trait e lifetime {#generic-types-traits-and-lifetimes}

Ogni linguaggio di programmazione dispone di strumenti per gestire efficacemente la duplicazione dei concetti. In Rust, uno di questi strumenti è rappresentato dai _generics_: sostituti astratti per tipi concreti o altre proprietà. Possiamo esprimere il comportamento dei generics o come si relazionano ad altri generics senza sapere cosa ci sarà al loro posto durante la compilazione e l'esecuzione del codice.

Le funzioni possono accettare parametri di un certo tipo generico, invece di un tipo concreto come `i32` o `String`, nello stesso modo in cui accettano parametri con valori sconosciuti per eseguire lo stesso codice su più valori concreti. In effetti, abbiamo già usato i generics nel Capitolo 6 con `Option<T>`, nel Capitolo 8 con `Vec<T>` e `HashMap<K, V>`, e nel Capitolo 9 con `Result<T, E>`. In questo capitolo, esplorerai come definire i tuoi tipi, funzioni e metodi con i generics!

Per prima cosa, ripasseremo come estrarre una funzione per ridurre la duplicazione del codice. Useremo poi la stessa tecnica per creare una funzione generica a partire da due funzioni che differiscono solo per i tipi dei loro parametri. Spiegheremo anche come usare i tipi generici nelle definizioni di struct ed enum.

Successivamente, imparerai come usare i trait per definire il comportamento in modo generico. Puoi combinare i trait con i tipi generici per vincolare un tipo generico ad accettare solo quei tipi che hanno un particolare comportamento, invece di qualsiasi tipo.

Infine, discuteremo le _lifetime_: una varietà di generics che fornisce al compilatore informazioni su come i riferimenti si relazionano tra loro. Le lifetime ci permettono di fornire al compilatore informazioni sufficienti sui valori presi in prestito (borrowed) in modo che possa garantire che i riferimenti saranno validi in più situazioni rispetto a quanto potrebbe fare senza il nostro aiuto.

## Rimuovere la duplicazione estraendo una funzione {#removing-duplication-by-extracting-a-function}

I generics ci permettono di sostituire tipi specifici con un segnaposto che rappresenta più tipi per rimuovere la duplicazione del codice. Prima di addentrarci nella sintassi dei generics, diamo prima un'occhiata a come rimuovere la duplicazione in un modo che non coinvolga tipi generici, estraendo una funzione che sostituisce valori specifici con un segnaposto che rappresenta più valori. Poi, applicheremo la stessa tecnica per estrarre una funzione generica! Guardando come riconoscere il codice duplicato che puoi estrarre in una funzione, inizierai a riconoscere il codice duplicato che può usare i generics.

Inizieremo con il breve programma nell'Elenco 10-1 che trova il numero più grande in una lista.

<Listing number="10-1" file-name="src/main.rs" caption="Trovare il numero più grande in una lista di numeri">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-01/src/main.rs:here}}
```

</Listing>

Salviamo una lista di interi nella variabile `number_list` e mettiamo un riferimento al primo numero della lista in una variabile chiamata `largest`. Iteriamo poi attraverso tutti i numeri della lista, e se il numero corrente è maggiore del numero memorizzato in `largest`, sostituiamo il riferimento in quella variabile. Tuttavia, se il numero corrente è minore o uguale al numero più grande visto finora, la variabile non cambia e il codice passa al numero successivo nella lista. Dopo aver considerato tutti i numeri nella lista, `largest` dovrebbe riferirsi al numero più grande, che in questo caso è 100.

Ci è stato ora incaricato di trovare il numero più grande in due diverse liste di numeri. Per farlo, possiamo scegliere di duplicare il codice nell'Elenco 10-1 e usare la stessa logica in due punti diversi del programma, come mostrato nell'Elenco 10-2.

<Listing number="10-2" file-name="src/main.rs" caption="Codice per trovare il numero più grande in *due* liste di numeri">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-02/src/main.rs}}
```

</Listing>

Sebbene questo codice funzioni, duplicare il codice è noioso e soggetto a errori. Dobbiamo anche ricordarci di aggiornare il codice in più punti quando vogliamo modificarlo.

Per eliminare questa duplicazione, creeremo un'astrazione definendo una funzione che opera su qualsiasi lista di interi passata come parametro. Questa soluzione rende il nostro codice più chiaro e ci permette di esprimere il concetto di trovare il numero più grande in una lista in modo astratto.

Nell'Elenco 10-3, estraiamo il codice che trova il numero più grande in una funzione chiamata `largest`. Poi, chiamiamo la funzione per trovare il numero più grande nelle due liste dell'Elenco 10-2. Potremmo anche usare la funzione su qualsiasi altra lista di valori `i32` che potremmo avere in futuro.

<Listing number="10-3" file-name="src/main.rs" caption="Codice astratto per trovare il numero più grande in due liste">

```rust
{{#rustdoc_include ../listings/ch10-generic-types-traits-and-lifetimes/listing-10-03/src/main.rs:here}}
```

</Listing>

La funzione `largest` ha un parametro chiamato `list`, che rappresenta qualsiasi slice concreta di valori `i32` che potremmo passare alla funzione. Di conseguenza, quando chiamiamo la funzione, il codice viene eseguito sui valori specifici che passiamo.

In sintesi, ecco i passaggi che abbiamo seguito per cambiare il codice dall'Elenco 10-2 all'Elenco 10-3:

1. Identificare il codice duplicato.
2. Estrarre il codice duplicato nel corpo della funzione, e specificare gli input e i valori di ritorno di quel codice nella firma della funzione.
3. Aggiornare le due istanze di codice duplicato per chiamare la funzione invece.

Successivamente, useremo questi stessi passaggi con i generics per ridurre la duplicazione del codice. Nello stesso modo in cui il corpo della funzione può operare su una `list` astratta invece che su valori specifici, i generics permettono al codice di operare su tipi astratti.

Ad esempio, supponiamo di avere due funzioni: una che trova l'elemento più grande in una slice di valori `i32` e una che trova l'elemento più grande in una slice di valori `char`. Come elimineremmo quella duplicazione? Vediamolo!
