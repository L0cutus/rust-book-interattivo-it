## Memorizzare chiavi con valori associati nelle mappe hash {#storing-keys-with-associated-values-in-hash-maps}

L'ultima delle nostre collezioni comuni è la mappa hash. Il tipo `HashMap<K, V>` memorizza una mappatura di chiavi di tipo `K` a valori di tipo `V` utilizzando una _funzione di hashing_, che determina come disporre queste chiavi e valori in memoria. Molti linguaggi di programmazione supportano questo tipo di struttura dati, ma spesso usano un nome diverso, come _hash_, _map_, _object_, _hash table_, _dictionary_ o _associative array_, solo per citarne alcuni.

Le mappe hash sono utili quando si desidera cercare dati non utilizzando un indice, come si può fare con i vettori, ma utilizzando una chiave che può essere di qualsiasi tipo. Ad esempio, in un gioco, potresti tenere traccia del punteggio di ogni squadra in una mappa hash in cui ogni chiave è il nome di una squadra e i valori sono i punteggi di ciascuna squadra. Dato il nome di una squadra, puoi recuperare il suo punteggio.

In questa sezione esamineremo l'API di base delle mappe hash, ma molte altre funzionalità sono nascoste nelle funzioni definite su `HashMap<K, V>` dalla libreria standard. Come sempre, consulta la documentazione della libreria standard per ulteriori informazioni.

### Creare una nuova mappa hash {#creating-a-new-hash-map}

Un modo per creare una mappa hash vuota è usare `new` e aggiungere elementi con `insert`. Nell'Elenco 8-20, stiamo tenendo traccia dei punteggi di due squadre i cui nomi sono _Blue_ e _Yellow_. La squadra Blue inizia con 10 punti, e la squadra Yellow inizia con 50.

<Listing number="8-20" caption="Creare una nuova mappa hash e inserire alcune chiavi e valori">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-20/src/main.rs:here}}
```

</Listing>

Nota che dobbiamo prima usare `use` per importare `HashMap` dalla parte collections della libreria standard. Delle nostre tre collezioni comuni, questa è la meno utilizzata, quindi non è inclusa nelle funzionalità portate automaticamente nell'ambito (scope) nel prelude. Le mappe hash hanno anche meno supporto dalla libreria standard; ad esempio, non c'è una macro integrata per costruirle.

Proprio come i vettori, le mappe hash memorizzano i loro dati sull'heap. Questa `HashMap` ha chiavi di tipo `String` e valori di tipo `i32`. Come i vettori, le mappe hash sono omogenee: tutte le chiavi devono avere lo stesso tipo e tutti i valori devono avere lo stesso tipo.

### Accedere ai valori in una mappa hash {#accessing-values-in-a-hash-map}

Possiamo ottenere un valore dalla mappa hash fornendo la sua chiave al metodo `get`, come mostrato nell'Elenco 8-21.

<Listing number="8-21" caption="Accedere al punteggio della squadra Blue memorizzato nella mappa hash">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-21/src/main.rs:here}}
```

</Listing>

Qui, `score` avrà il valore associato alla squadra Blue, e il risultato sarà `10`. Il metodo `get` restituisce un `Option<&V>`; se non c'è un valore per quella chiave nella mappa hash, `get` restituirà `None`. Questo programma gestisce l'`Option` chiamando `copied` per ottenere un `Option<i32>` invece di un `Option<&i32>`, poi `unwrap_or` per impostare `score` a zero se `scores` non ha una voce per la chiave.

Possiamo iterare su ogni coppia chiave-valore in una mappa hash in modo simile a come facciamo con i vettori, usando un ciclo `for`:

```rust
{{#rustdoc_include ../listings/ch08-common-collections/no-listing-03-iterate-over-hashmap/src/main.rs:here}}
```

Questo codice stamperà ogni coppia in un ordine arbitrario:

```text
Yellow: 50
Blue: 10
```

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="hash-maps-and-ownership"></a>

### Gestire l'ownership nelle mappe hash {#managing-ownership-in-hash-maps}

Per i tipi che implementano il trait `Copy`, come `i32`, i valori vengono copiati nella mappa hash. Per i valori posseduti come `String`, i valori verranno spostati e la mappa hash sarà il proprietario di quei valori, come dimostrato nell'Elenco 8-22.

<Listing number="8-22" caption="Mostrare che le chiavi e i valori sono posseduti dalla mappa hash una volta inseriti">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-22/src/main.rs:here}}
```

</Listing>

Non siamo in grado di usare le variabili `field_name` e `field_value` dopo che sono state spostate nella mappa hash con la chiamata a `insert`.

Se inseriamo riferimenti ai valori nella mappa hash, i valori non verranno spostati nella mappa hash. I valori a cui i riferimenti puntano devono essere validi per almeno tanto tempo quanto la mappa hash è valida. Parleremo più estesamente di questi problemi in ["Validare i riferimenti con i lifetime"][validating-references-with-lifetimes]<!-- ignore --> nel Capitolo 10.

### Aggiornare una mappa hash {#updating-a-hash-map}

Sebbene il numero di coppie chiave-valore sia espandibile, ogni chiave unica può avere solo un valore associato alla volta (ma non viceversa: ad esempio, sia la squadra Blue che la squadra Yellow potrebbero avere il valore `10` memorizzato nella mappa hash `scores`).

Quando si desidera modificare i dati in una mappa hash, bisogna decidere come gestire il caso in cui una chiave ha già un valore assegnato. Potresti sostituire il vecchio valore con il nuovo valore, ignorando completamente il vecchio valore. Potresti mantenere il vecchio valore e ignorare il nuovo valore, aggiungendo il nuovo valore solo se la chiave _non_ ha già un valore. Oppure potresti combinare il vecchio valore e il nuovo valore. Vediamo come fare ciascuno di questi!

#### Sovrascrivere un valore {#overwriting-a-value}

Se inseriamo una chiave e un valore in una mappa hash e poi inseriamo la stessa chiave con un valore diverso, il valore associato a quella chiave verrà sostituito. Anche se il codice nell'Elenco 8-23 chiama `insert` due volte, la mappa hash conterrà solo una coppia chiave-valore perché stiamo inserendo il valore per la chiave della squadra Blue entrambe le volte.

<Listing number="8-23" caption="Sostituire un valore memorizzato con una chiave particolare">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-23/src/main.rs:here}}
```

</Listing>

Questo codice stamperà `{"Blue": 25}`. Il valore originale di `10` è stato sovrascritto.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="only-inserting-a-value-if-the-key-has-no-value"></a>

#### Aggiungere una chiave e un valore solo se la chiave non è presente {#adding-a-key-and-value-only-if-a-key-isnt-present}

È comune controllare se una particolare chiave esiste già nella mappa hash con un valore e poi intraprendere le seguenti azioni: se la chiave esiste nella mappa hash, il valore esistente dovrebbe rimanere così com'è; se la chiave non esiste, inserirla e un valore per essa.

Le mappe hash hanno un'API speciale per questo chiamata `entry` che prende la chiave che vuoi controllare come parametro. Il valore restituito dal metodo `entry` è un enum chiamato `Entry` che rappresenta un valore che potrebbe o meno esistere. Supponiamo di voler controllare se la chiave per la squadra Yellow ha un valore associato. Se non ce l'ha, vogliamo inserire il valore `50`, e lo stesso per la squadra Blue. Usando l'API `entry`, il codice sembra l'Elenco 8-24.

<Listing number="8-24" caption="Usare il metodo `entry` per inserire solo se la chiave non ha già un valore">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-24/src/main.rs:here}}
```

</Listing>

Il metodo `or_insert` su `Entry` è definito per restituire un riferimento mutabile al valore per la chiave `Entry` corrispondente se quella chiave esiste, e se non esiste, inserisce il parametro come nuovo valore per questa chiave e restituisce un riferimento mutabile al nuovo valore. Questa tecnica è molto più pulita che scrivere la logica da soli e, inoltre, si integra meglio con il borrow checker.

Eseguire il codice nell'Elenco 8-24 stamperà `{"Yellow": 50, "Blue": 10}`. La prima chiamata a `entry` inserirà la chiave per la squadra Yellow con il valore `50` perché la squadra Yellow non ha già un valore. La seconda chiamata a `entry` non cambierà la mappa hash, perché la squadra Blue ha già il valore `10`.

#### Aggiornare un valore in base al vecchio valore {#updating-a-value-based-on-the-old-value}

Un altro caso d'uso comune per le mappe hash è cercare il valore di una chiave e poi aggiornarlo in base al vecchio valore. Ad esempio, l'Elenco 8-25 mostra codice che conta quante volte ogni parola appare in un certo testo. Usiamo una mappa hash con le parole come chiavi e incrementiamo il valore per tenere traccia di quante volte abbiamo visto quella parola. Se è la prima volta che vediamo una parola, inseriremo prima il valore `0`.

<Listing number="8-25" caption="Contare le occorrenze delle parole usando una mappa hash che memorizza parole e conteggi">

```rust
{{#rustdoc_include ../listings/ch08-common-collections/listing-08-25/src/main.rs:here}}
```

</Listing>

Questo codice stamperà `{"world": 2, "hello": 1, "wonderful": 1}`. Potresti vedere le stesse coppie chiave-valore stampate in un ordine diverso: ricorda da ["Accedere ai valori in una mappa hash"][access]<!-- ignore --> che l'iterazione su una mappa hash avviene in un ordine arbitrario.

Il metodo `split_whitespace` restituisce un iteratore su subslice, separate da spazi, del valore in `text`. Il metodo `or_insert` restituisce un riferimento mutabile (`&mut V`) al valore per la chiave specificata. Qui, memorizziamo quel riferimento mutabile nella variabile `count`, quindi per assegnare a quel valore, dobbiamo prima dereferenziare `count` usando l'asterisco (`*`). Il riferimento mutabile esce dall'ambito (scope) alla fine del ciclo `for`, quindi tutte queste modifiche sono sicure e consentite dalle regole del prestito (borrowing).

### Funzioni di hashing {#hashing-functions}

Per impostazione predefinita, `HashMap` usa una funzione di hashing chiamata _SipHash_ che può fornire resistenza agli attacchi di negazione del servizio (DoS) che coinvolgono le tabelle hash[^siphash]<!-- ignore -->. Questo non è l'algoritmo di hashing più veloce disponibile, ma il compromesso per una maggiore sicurezza che deriva dalla perdita di prestazioni ne vale la pena. Se profili il tuo codice e scopri che la funzione di hashing predefinita è troppo lenta per i tuoi scopi, puoi passare a un'altra funzione specificando un hasher diverso. Un _hasher_ è un tipo che implementa il trait `BuildHasher`. Parleremo dei trait e di come implementarli nel [Capitolo 10][traits]<!-- ignore -->. Non è necessariamente necessario implementare il proprio hasher da zero; [crates.io](https://crates.io/)<!-- ignore --> ha librerie condivise da altri utenti Rust che forniscono hasher che implementano molti algoritmi di hashing comuni.

[^siphash]: [https://en.wikipedia.org/wiki/SipHash](https://en.wikipedia.org/wiki/SipHash)

{{#quiz ../quizzes/ch08-03-hashmap.toml}}

## Riepilogo {#summary}

I vettori, le stringhe e le mappe hash forniranno una grande quantità di funzionalità necessaria nei programmi quando devi memorizzare, accedere e modificare i dati. Ecco alcuni esercizi che ora dovresti essere in grado di risolvere:

1. Data una lista di interi, usa un vettore e restituisci la mediana (quando ordinata, il valore nella posizione centrale) e la moda (il valore che si verifica più spesso; una mappa hash sarà utile qui) della lista.
1. Converti le stringhe in Pig Latin. La prima consonante di ogni parola viene spostata alla fine della parola e viene aggiunto _ay_, quindi _first_ diventa _irst-fay_. Le parole che iniziano con una vocale hanno _hay_ aggiunto alla fine invece (_apple_ diventa _apple-hay_). Tieni presente i dettagli sulla codifica UTF-8!
1. Usando una mappa hash e vettori, crea un'interfaccia testuale che permetta a un utente di aggiungere nomi di dipendenti a un dipartimento in un'azienda; ad esempio, "Add Sally to Engineering" o "Add Amir to Sales". Poi, lascia che l'utente recuperi una lista di tutte le persone in un dipartimento o tutte le persone nell'azienda per dipartimento, ordinate alfabeticamente.

La documentazione dell'API della libreria standard descrive i metodi che vettori, stringhe e mappe hash hanno che saranno utili per questi esercizi!

Stiamo entrando in programmi più complessi in cui le operazioni possono fallire, quindi è il momento perfetto per discutere la gestione degli errori. Lo faremo nel prossimo capitolo!

[validating-references-with-lifetimes]: ch10-03-lifetime-syntax.html#validating-references-with-lifetimes
[access]: #accessing-values-in-a-hash-map
[traits]: ch10-02-traits.html
