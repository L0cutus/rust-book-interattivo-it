<!-- Old headings. Do not remove or links may break. -->

<a id="defining-modules-to-control-scope-and-privacy"></a>

## Controllo dell'ambito (scope) e della privacy con i moduli {#control-scope-and-privacy-with-modules}

In questa sezione parleremo dei moduli e di altre parti del sistema dei moduli, ovvero i _percorsi_ (paths), che ti permettono di nominare gli elementi; la parola chiave `use` che porta un percorso nell'ambito (scope); e la parola chiave `pub` per rendere pubblici gli elementi. Discuteremo anche la parola chiave `as`, i pacchetti esterni e l'operatore glob.

### Foglio di riferimento rapido sui moduli {#modules-cheat-sheet}

Prima di entrare nei dettagli di moduli e percorsi, forniamo un rapido riferimento su come funzionano nel compilatore i moduli, i percorsi, la parola chiave `use` e la parola chiave `pub`, e su come la maggior parte degli sviluppatori organizza il proprio codice. Attraverseremo esempi di ciascuna di queste regole nel corso di questo capitolo, ma questo è un ottimo punto di riferimento per ricordare come funzionano i moduli.

- **Inizia dalla radice della crate**: quando compila una crate, il compilatore cerca prima nel file radice della crate (solitamente _src/lib.rs_ per una crate libreria e _src/main.rs_ per una crate binaria) il codice da compilare.
- **Dichiarazione dei moduli**: nel file radice della crate, puoi dichiarare nuovi moduli; ad esempio, se dichiari un modulo "garden" con `mod garden;`, il compilatore cercherà il codice del modulo in questi posti:
  - In linea, all'interno di parentesi graffe che sostituiscono il punto e virgola dopo `mod garden`
  - Nel file _src/garden.rs_
  - Nel file _src/garden/mod.rs_
- **Dichiarazione dei sottomoduli**: in qualsiasi file diverso dalla radice della crate, puoi dichiarare sottomoduli. Ad esempio, potresti dichiarare `mod vegetables;` in _src/garden.rs_. Il compilatore cercherà il codice del sottomodulo nella directory con il nome del modulo padre in questi posti:
  - In linea, direttamente dopo `mod vegetables`, all'interno di parentesi graffe invece del punto e virgola
  - Nel file _src/garden/vegetables.rs_
  - Nel file _src/garden/vegetables/mod.rs_
- **Percorsi al codice nei moduli**: una volta che un modulo fa parte della tua crate, puoi riferirti al codice in quel modulo da qualsiasi altra parte della stessa crate, purché le regole di privacy lo consentano, utilizzando il percorso al codice. Ad esempio, un tipo `Asparagus` nel modulo garden vegetables si troverebbe in `crate::garden::vegetables::Asparagus`.
- **Privato vs. pubblico**: il codice all'interno di un modulo è privato dai suoi moduli padre per impostazione predefinita. Per rendere pubblico un modulo, dichiaralo con `pub mod` invece di `mod`. Per rendere pubblici anche gli elementi all'interno di un modulo pubblico, usa `pub` prima delle loro dichiarazioni.
- **La parola chiave `use`**: all'interno di un ambito, la parola chiave `use` crea scorciatoie agli elementi per ridurre la ripetizione di percorsi lunghi. In qualsiasi ambito che possa riferirsi a `crate::garden::vegetables::Asparagus`, puoi creare una scorciatoia con `use crate::garden::vegetables::Asparagus;`, e da quel momento in poi dovrai scrivere solo `Asparagus` per utilizzare quel tipo nell'ambito.

Qui, creiamo una crate binaria chiamata `backyard` che illustra queste regole. La directory della crate, anch'essa chiamata _backyard_, contiene questi file e directory:

```text
backyard
├── Cargo.lock
├── Cargo.toml
└── src
    ├── garden
    │   └── vegetables.rs
    ├── garden.rs
    └── main.rs
```

Il file radice della crate in questo caso è _src/main.rs_, e contiene:

<Listing file-name="src/main.rs">

```rust,noplayground,ignore
{{#rustdoc_include ../listings/ch07-managing-growing-projects/quick-reference-example/src/main.rs}}
```

</Listing>

La riga `pub mod garden;` dice al compilatore di includere il codice che trova in _src/garden.rs_, che è:

<Listing file-name="src/garden.rs">

```rust,noplayground,ignore
{{#rustdoc_include ../listings/ch07-managing-growing-projects/quick-reference-example/src/garden.rs}}
```

</Listing>

Qui, `pub mod vegetables;` significa che anche il codice in _src/garden/vegetables.rs_ è incluso. Quel codice è:

```rust,noplayground,ignore
{{#rustdoc_include ../listings/ch07-managing-growing-projects/quick-reference-example/src/garden/vegetables.rs}}
```

Ora entriamo nei dettagli di queste regole e dimostriamole in azione!

### Raggruppare codice correlato nei moduli {#grouping-related-code-in-modules}

I _moduli_ ci permettono di organizzare il codice all'interno di una crate per una migliore leggibilità e un facile riutilizzo. I moduli ci permettono anche di controllare la _privacy_ degli elementi perché il codice all'interno di un modulo è privato per impostazione predefinita. Gli elementi privati sono dettagli di implementazione interni non disponibili per l'uso esterno. Possiamo scegliere di rendere pubblici i moduli e gli elementi al loro interno, esponendoli per consentire al codice esterno di utilizzarli e dipenderne.

Come esempio, scriviamo una crate libreria che fornisce la funzionalità di un ristorante. Definiremo le firme delle funzioni ma lasceremo i loro corpi vuoti per concentrarci sull'organizzazione del codice piuttosto che sull'implementazione di un ristorante.

Nel settore della ristorazione, alcune parti di un ristorante sono chiamate "front of house" (sala) e altre "back of house" (cucina). La _front of house_ è dove si trovano i clienti; questo comprende dove gli hostess fanno accomodare i clienti, i camerieri prendono gli ordini e i pagamenti, e i baristi preparano le bevande. La _back of house_ è dove chef e cuochi lavorano in cucina, i lavapiatti puliscono e i manager svolgono il lavoro amministrativo.

Per strutturare la nostra crate in questo modo, possiamo organizzare le sue funzioni in moduli annidati. Crea una nuova libreria chiamata `restaurant` eseguendo `cargo new restaurant --lib`. Quindi, inserisci il codice nella Listing 7-1 in _src/lib.rs_ per definire alcuni moduli e firme di funzioni; questo codice è la sezione front of house.

<Listing number="7-1" file-name="src/lib.rs" caption="Un modulo `front_of_house` contenente altri moduli che a loro volta contengono funzioni">

```rust,noplayground
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-01/src/lib.rs}}
```

</Listing>

Definiamo un modulo con la parola chiave `mod` seguita dal nome del modulo (in questo caso, `front_of_house`). Il corpo del modulo va poi all'interno delle parentesi graffe. All'interno dei moduli, possiamo inserire altri moduli, come in questo caso con i moduli `hosting` e `serving`. I moduli possono anche contenere definizioni per altri elementi, come struct, enum, costanti, trait e, come nella Listing 7-1, funzioni.

Utilizzando i moduli, possiamo raggruppare definizioni correlate insieme e nominare il motivo della loro correlazione. I programmatori che utilizzano questo codice possono navigare nel codice in base ai gruppi piuttosto che dover leggere tutte le definizioni, rendendo più facile trovare le definizioni rilevanti per loro. I programmatori che aggiungono nuove funzionalità a questo codice sapranno dove posizionare il codice per mantenere il programma organizzato.

In precedenza, abbiamo menzionato che _src/main.rs_ e _src/lib.rs_ sono chiamati _radici della crate_. Il motivo del loro nome è che i contenuti di uno di questi due file formano un modulo chiamato `crate` alla radice della struttura dei moduli della crate, noto come _albero dei moduli_.

La Listing 7-2 mostra l'albero dei moduli per la struttura nella Listing 7-1.

<Listing number="7-2" caption="L'albero dei moduli per il codice nella Listing 7-1">

```text
crate
 └── front_of_house
     ├── hosting
     │   ├── add_to_waitlist
     │   └── seat_at_table
     └── serving
         ├── take_order
         ├── serve_order
         └── take_payment
```

</Listing>

Questo albero mostra come alcuni moduli sono annidati all'interno di altri moduli; ad esempio, `hosting` è annidato dentro `front_of_house`. L'albero mostra anche che alcuni moduli sono _fratelli_, il che significa che sono definiti nello stesso modulo; `hosting` e `serving` sono fratelli definiti all'interno di `front_of_house`. Se il modulo A è contenuto nel modulo B, diciamo che il modulo A è il _figlio_ del modulo B e che il modulo B è il _genitore_ del modulo A. Nota che l'intero albero dei moduli ha la sua radice sotto il modulo implicito chiamato `crate`.

L'albero dei moduli potrebbe ricordarti l'albero delle directory del filesystem sul tuo computer; questo è un paragone molto appropriato! Proprio come le directory in un filesystem, usi i moduli per organizzare il tuo codice. E proprio come i file in una directory, abbiamo bisogno di un modo per trovare i nostri moduli.

{{#quiz ../quizzes/ch07-02-modules.toml}}
