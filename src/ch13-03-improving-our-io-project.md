## Migliorare il nostro progetto I/O {#improving-our-io-project}

Con questa nuova conoscenza sugli iteratori, possiamo migliorare il progetto I/O del Capitolo 12 utilizzando gli iteratori per rendere il codice più chiaro e conciso. Vediamo come gli iteratori possono migliorare la nostra implementazione della funzione `Config::build` e della funzione `search`.

### Rimuovere una `clone` usando un iteratore {#removing-a-clone-using-an-iterator}

Nella Lista 12-6, abbiamo aggiunto codice che prendeva una slice di valori `String` e creava un'istanza della struct `Config` indicizzando la slice e clonando i valori, permettendo alla struct `Config` di possedere quei valori. Nella Lista 13-17, abbiamo riprodotto l'implementazione della funzione `Config::build` così com'era nella Lista 12-23.

<Listing number="13-17" file-name="src/main.rs" caption="Riproduzione della funzione `Config::build` dalla Lista 12-23">

```rust,ignore
{{#rustdoc_include ../listings/ch13-functional-features/listing-12-23-reproduced/src/main.rs:ch13}}
```

</Listing>

A quel tempo, abbiamo detto di non preoccuparsi delle chiamate `clone` inefficienti perché le avremmo rimosse in futuro. Bene, quel momento è arrivato!

Avevamo bisogno di `clone` qui perché abbiamo una slice con elementi `String` nel parametro `args`, ma la funzione `build` non possiede `args`. Per restituire l'ownership di un'istanza `Config`, abbiamo dovuto clonare i valori dai campi `query` e `file_path` di `Config` in modo che l'istanza `Config` potesse possedere i suoi valori.

Con la nostra nuova conoscenza sugli iteratori, possiamo modificare la funzione `build` per accettare l'ownership di un iteratore come argomento invece di prendere in prestito una slice. Useremo la funzionalità degli iteratori invece del codice che controlla la lunghezza della slice e indicizza posizioni specifiche. Questo chiarirà cosa sta facendo la funzione `Config::build` perché l'iteratore accederà ai valori.

Una volta che `Config::build` accetta l'ownership dell'iteratore e smette di usare operazioni di indicizzazione che prendono in prestito, possiamo spostare i valori `String` dall'iteratore in `Config` invece di chiamare `clone` e creare una nuova allocazione.

#### Usare direttamente l'iteratore restituito {#using-the-returned-iterator-directly}

Apri il file _src/main.rs_ del tuo progetto I/O, che dovrebbe essere simile a questo:

<span class="filename">Nome file: src/main.rs</span>

```rust,ignore
{{#rustdoc_include ../listings/ch13-functional-features/listing-12-24-reproduced/src/main.rs:ch13}}
```

Per prima cosa, modificheremo l'inizio della funzione `main` che avevamo nella Lista 12-24 con il codice della Lista 13-18, che questa volta usa un iteratore. Questo non compilerà finché non aggiorneremo anche `Config::build`.

<Listing number="13-18" file-name="src/main.rs" caption="Passare il valore restituito di `env::args` a `Config::build`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-18/src/main.rs:here}}
```

</Listing>

La funzione `env::args` restituisce un iteratore! Invece di raccogliere i valori dell'iteratore in un vettore e poi passare una slice a `Config::build`, ora passiamo direttamente l'ownership dell'iteratore restituito da `env::args` a `Config::build`.

Successivamente, dobbiamo aggiornare la definizione di `Config::build`. Modifichiamo la firma di `Config::build` in modo che assomigli alla Lista 13-19. Questo ancora non compilerà, perché dobbiamo aggiornare il corpo della funzione.

<Listing number="13-19" file-name="src/main.rs" caption="Aggiornare la firma di `Config::build` per aspettarsi un iteratore">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-19/src/main.rs:here}}
```

</Listing>

La documentazione della libreria standard per la funzione `env::args` mostra che il tipo dell'iteratore che restituisce è `std::env::Args`, e che questo tipo implementa il trait `Iterator` e restituisce valori `String`.

Abbiamo aggiornato la firma della funzione `Config::build` in modo che il parametro `args` abbia un tipo generico con i vincoli di trait `impl Iterator<Item =
String>` invece di `&[String]`. Questo uso della sintassi `impl Trait` che abbiamo discusso nella sezione ["Usare i trait come parametri"][impl-trait]<!-- ignore --> del Capitolo 10 significa che `args` può essere qualsiasi tipo che implementa il trait `Iterator` e restituisce elementi `String`.

Poiché prendiamo l'ownership di `args` e modificheremo `args` iterando su di esso, possiamo aggiungere la parola chiave `mut` nella specifica del parametro `args` per renderlo mutabile.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="using-iterator-trait-methods-instead-of-indexing"></a>

#### Usare i metodi del trait `Iterator` {#using-iterator-trait-methods}

Successivamente, correggeremo il corpo di `Config::build`. Poiché `args` implementa il trait `Iterator`, sappiamo di poter chiamare il metodo `next` su di esso! La Lista 13-20 aggiorna il codice dalla Lista 12-23 per usare il metodo `next`.

<Listing number="13-20" file-name="src/main.rs" caption="Modificare il corpo di `Config::build` per usare i metodi dell'iteratore">

```rust,ignore,noplayground
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-20/src/main.rs:here}}
```

</Listing>

Ricorda che il primo valore nel valore restituito di `env::args` è il nome del programma. Vogliamo ignorarlo e passare al valore successivo, quindi per prima cosa chiamiamo `next` e non facciamo nulla con il valore restituito. Poi, chiamiamo `next` per ottenere il valore che vogliamo mettere nel campo `query` di `Config`. Se `next` restituisce `Some`, usiamo un `match` per estrarre il valore. Se restituisce `None`, significa che non sono stati forniti abbastanza argomenti, e restituiamo in anticipo un valore `Err`. Facciamo la stessa cosa per il valore `file_path`.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="making-code-clearer-with-iterator-adapters"></a>

### Chiarire il codice con gli adattatori di iteratore {#clarifying-code-with-iterator-adapters}

Possiamo anche sfruttare gli iteratori nella funzione `search` del nostro progetto I/O, che è riprodotta qui nella Lista 13-21 così com'era nella Lista 12-19.

<Listing number="13-21" file-name="src/lib.rs" caption="L'implementazione della funzione `search` dalla Lista 12-19">

```rust,ignore
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-19/src/lib.rs:ch13}}
```

</Listing>

Possiamo scrivere questo codice in modo più conciso usando i metodi degli adattatori di iteratore. Facendo ciò, evitiamo anche di avere un vettore intermedio `results` mutabile. Lo stile di programmazione funzionale preferisce minimizzare la quantità di stato mutabile per rendere il codice più chiaro. Rimuovere lo stato mutabile potrebbe abilitare un futuro miglioramento per rendere la ricerca parallela, perché non dovremmo gestire l'accesso concorrente al vettore `results`. La Lista 13-22 mostra questa modifica.

<Listing number="13-22" file-name="src/lib.rs" caption="Usare i metodi degli adattatori di iteratore nell'implementazione della funzione `search`">

```rust,ignore
{{#rustdoc_include ../listings/ch13-functional-features/listing-13-22/src/lib.rs:here}}
```

</Listing>

Ricorda che lo scopo della funzione `search` è restituire tutte le righe in `contents` che contengono la `query`. Simile all'esempio di `filter` nella Lista 13-16, questo codice usa l'adattatore `filter` per mantenere solo le righe per le quali `line.contains(query)` restituisce `true`. Poi raccogliamo le righe corrispondenti in un altro vettore con `collect`. Molto più semplice! Sentiti libero di fare la stessa modifica per usare i metodi dell'iteratore anche nella funzione `search_case_insensitive`.

Per un ulteriore miglioramento, restituisci un iteratore dalla funzione `search` rimuovendo la chiamata a `collect` e cambiando il tipo di ritorno in `impl Iterator<Item = &'a str>` in modo che la funzione diventi un adattatore di iteratore. Nota che dovrai anche aggiornare i test! Cerca in un file grande usando il tuo strumento `minigrep` prima e dopo aver apportato questa modifica per osservare la differenza nel comportamento. Prima di questa modifica, il programma non stamperà alcun risultato finché non avrà raccolto tutti i risultati, ma dopo la modifica, i risultati verranno stampati man mano che ogni riga corrispondente viene trovata perché il ciclo `for` nella funzione `run` è in grado di sfruttare la pigrizia (laziness) dell'iteratore.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="choosing-between-loops-or-iterators"></a>

### Scegliere tra cicli e iteratori {#choosing-between-loops-and-iterators}

La prossima domanda logica è quale stile dovresti scegliere nel tuo codice e perché: l'implementazione originale nella Lista 13-21 o la versione che usa gli iteratori nella Lista 13-22 (assumendo che stiamo raccogliendo tutti i risultati prima di restituirli invece di restituire l'iteratore). La maggior parte dei programmatori Rust preferisce usare lo stile degli iteratori. È un po' più difficile da padroneggiare all'inizio, ma una volta che prendi confidenza con i vari adattatori di iteratore e cosa fanno, gli iteratori possono essere più facili da capire. Invece di armeggiare con i vari aspetti dei cicli e la costruzione di nuovi vettori, il codice si concentra sull'obiettivo di alto livello del ciclo. Questo astrae via parte del codice comune, rendendo più facile vedere i concetti che sono unici per questo codice, come la condizione di filtro che ogni elemento nell'iteratore deve superare.

Ma le due implementazioni sono davvero equivalenti? L'assunzione intuitiva potrebbe essere che il ciclo di basso livello sarà più veloce. Parliamo di prestazioni.

[impl-trait]: ch10-02-traits.html#traits-as-parameters
