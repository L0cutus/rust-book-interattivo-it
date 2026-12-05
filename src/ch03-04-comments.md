## Commenti {#comments}

Tutti i programmatori si impegnano per rendere il proprio codice facile da capire, ma a volte è necessaria una spiegazione aggiuntiva. In questi casi, i programmatori lasciano dei _commenti_ nel codice sorgente che il compilatore ignorerà, ma che potrebbero risultare utili alle persone che leggono il codice.

Ecco un commento semplice:

```rust
// hello, world
```

In Rust, lo stile idiomatico per i commenti inizia con due barre, e il commento continua fino alla fine della riga. Per i commenti che si estendono oltre una singola riga, dovrai includere `//` su ogni riga, come in questo esempio:

```rust
// So we're doing something complicated here, long enough that we need
// multiple lines of comments to do it! Whew! Hopefully, this comment will
// explain what's going on.
```

Oppure puoi usare la sintassi per i commenti multiriga con `/*` e `*/`:

```rust
/* So we’re doing something complicated here, long enough that we need
   multiple lines of comments to do it! Whew! Hopefully, this comment will
   explain what’s going on. */
```

I commenti possono anche essere posizionati alla fine delle righe che contengono codice:

<span class="filename">Filename: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-24-comments-end-of-line/src/main.rs}}
```

Tuttavia, li vedrai più spesso utilizzati in questo formato, con il commento su una riga separata sopra il codice che annota:

<span class="filename">Filename: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-25-comments-above-line/src/main.rs}}
```

Rust ha anche un altro tipo di commento, i commenti di documentazione, di cui parleremo nella sezione [“Pubblicare una crate su Crates.io”][publishing]<!-- ignore --> del Capitolo 14.

[publishing]: ch14-02-publishing-to-crates-io.html
