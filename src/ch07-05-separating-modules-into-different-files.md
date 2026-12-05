## Separare i moduli in file diversi {#separating-modules-into-different-files}

Finora, tutti gli esempi in questo capitolo hanno definito più moduli in un unico file.
Quando i moduli diventano grandi, potresti voler spostare le loro definizioni in un file
separato per rendere il codice più facile da navigare.

Ad esempio, partiamo dal codice della Lista 7-17 che aveva più moduli `restaurant`.
Estrarremo i moduli in file invece di avere tutti i moduli definiti nel file radice della
crate. In questo caso, il file radice della crate è _src/lib.rs_, ma questa procedura
funziona anche con le crate binarie il cui file radice è _src/main.rs_.

Per prima cosa, estrarremo il modulo `front_of_house` nel proprio file. Rimuovi il
codice all'interno delle parentesi graffe per il modulo `front_of_house`, lasciando solo
la dichiarazione `mod front_of_house;`, in modo che _src/lib.rs_ contenga il codice
mostrato nella Lista 7-21. Nota che questo non verrà compilato finché non creeremo il
file _src/front_of_house.rs_ nella Lista 7-22.

<Listing number="7-21" file-name="src/lib.rs" caption="Dichiarazione del modulo `front_of_house` il cui corpo sarà in *src/front_of_house.rs*">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-21-and-22/src/lib.rs}}
```

</Listing>

Successivamente, posiziona il codice che era nelle parentesi graffe in un nuovo file
chiamato _src/front_of_house.rs_, come mostrato nella Lista 7-22. Il compiler sa di
cercare in questo file perché ha incontrato la dichiarazione del modulo nel radice della
crate con il nome `front_of_house`.

<Listing number="7-22" file-name="src/front_of_house.rs" caption="Definizioni all'interno del modulo `front_of_house` in *src/front_of_house.rs*">

```rust,ignore
{{#rustdoc_include ../listings/ch07-managing-growing-projects/listing-07-21-and-22/src/front_of_house.rs}}
```

</Listing>

Nota che devi caricare un file utilizzando una dichiarazione `mod` _una sola volta_
nell'albero dei moduli. Una volta che il compiler sa che il file fa parte del progetto
(e sa dove risiede il codice nell'albero dei moduli a causa di dove hai messo
l'istruzione `mod`), gli altri file nel tuo progetto dovrebbero fare riferimento al
codice del file caricato utilizzando un percorso verso dove è stato dichiarato, come
trattato nella sezione ["Percorsi per riferirsi a un elemento nell'albero dei moduli"][paths]<!-- ignore -->.
In altre parole, `mod` _non_ è un'operazione di "include" che potresti aver visto in
altri linguaggi di programmazione.

Successivamente, estrarremo il modulo `hosting` nel proprio file. Il processo è un po'
diverso perché `hosting` è un modulo figlio di `front_of_house`, non del modulo radice.
Posizioneremo il file per `hosting` in una nuova directory che sarà nominata per i suoi
antenati nell'albero dei moduli, in questo caso _src/front_of_house_.

Per iniziare a spostare `hosting`, modifichiamo _src/front_of_house.rs_ per contenere
solo la dichiarazione del modulo `hosting`:

<Listing file-name="src/front_of_house.rs">

```rust,ignore
{{#rustdoc_include ../listings/ch07-managing-growing-projects/no-listing-02-extracting-hosting/src/front_of_house.rs}}
```

</Listing>

Quindi, creiamo una directory _src/front_of_house_ e un file _hosting.rs_ per contenere
le definizioni fatte nel modulo `hosting`:

<Listing file-name="src/front_of_house/hosting.rs">

```rust,ignore
{{#rustdoc_include ../listings/ch07-managing-growing-projects/no-listing-02-extracting-hosting/src/front_of_house/hosting.rs}}
```

</Listing>

Se invece avessimo messo _hosting.rs_ nella directory _src_, il compiler si aspetterebbe
che il codice in _hosting.rs_ fosse in un modulo `hosting` dichiarato nella radice della
crate e non dichiarato come figlio del modulo `front_of_house`. Le regole del compiler
su quali file controllare per il codice di quali moduli significano che le directory e i
file corrispondono più strettamente all'albero dei moduli.

> ### Percorsi dei file alternativi {#alternate-file-paths}
>
> Finora abbiamo trattato i percorsi dei file più idiomatici utilizzati dal compiler Rust,
> ma Rust supporta anche uno stile più vecchio di percorso dei file. Per un modulo chiamato
> `front_of_house` dichiarato nella radice della crate, il compiler cercherà il codice del
> modulo in:
>
> - _src/front_of_house.rs_ (quello che abbiamo trattato)
> - _src/front_of_house/mod.rs_ (stile più vecchio, percorso ancora supportato)
>
> Per un modulo chiamato `hosting` che è un sotto-modulo di `front_of_house`, il compiler
> cercherà il codice del modulo in:
>
> - _src/front_of_house/hosting.rs_ (quello che abbiamo trattato)
> - _src/front_of_house/hosting/mod.rs_ (stile più vecchio, percorso ancora supportato)
>
> Se usi entrambi gli stili per lo stesso modulo, otterrai un errore del compiler. Usare
> un mix di entrambi gli stili per moduli diversi nello stesso progetto è permesso ma
> potrebbe essere confuso per le persone che navigano nel tuo progetto.
>
> Il principale svantaggio dello stile che utilizza file chiamati _mod.rs_ è che il tuo
> progetto può finire con molti file chiamati _mod.rs_, il che può diventare confuso quando
> li hai aperti nel tuo editor allo stesso tempo.

Abbiamo spostato il codice di ogni modulo in un file separato, e l'albero dei moduli
rimane lo stesso. Le chiamate alle funzioni in `eat_at_restaurant` funzioneranno senza
alcuna modifica, anche se le definizioni risiedono in file diversi. Questa tecnica ti
permette di spostare i moduli in nuovi file man mano che crescono in dimensione.

Nota che anche l'istruzione `pub use crate::front_of_house::hosting` in _src/lib.rs_
non è cambiata, né `use` ha alcun impatto su quali file vengono compilati come parte
della crate. La parola chiave `mod` dichiara i moduli, e Rust cerca in un file con lo
stesso nome del modulo il codice che va in quel modulo.

{{#quiz ../quizzes/ch07-05-files.toml}}

## Riepilogo {#summary}

Rust ti permette di dividere un package in più crate e una crate in moduli in modo da
poter fare riferimento agli elementi definiti in un modulo da un altro modulo. Puoi farlo
specificando percorsi assoluti o relativi. Questi percorsi possono essere portati
nell'ambito (scope) con un'istruzione `use` in modo da poter usare un percorso più breve
per usi multipli dell'elemento in quell'ambito. Il codice del modulo è privato per
default, ma puoi rendere pubbliche le definizioni aggiungendo la parola chiave `pub`.

Nel prossimo capitolo, esamineremo alcune strutture dati di raccolta nella libreria
standard che puoi usare nel tuo codice ordinato.

[paths]: ch07-03-paths-for-referring-to-an-item-in-the-module-tree.html
