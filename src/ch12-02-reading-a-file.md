## Leggere un file {#reading-a-file}

Ora aggiungeremo la funzionalità per leggere il file specificato nell'argomento `file_path`. Per prima cosa, ci serve un file di esempio con cui testarla: useremo un file con una piccola quantità di testo su più righe, con alcune parole ripetute. La Lista 12-3 contiene una poesia di Emily Dickinson che andrà benissimo! Crea un file chiamato _poem.txt_ al livello radice del tuo progetto e inserisci la poesia “I’m Nobody! Who are you?”

<Listing number="12-3" file-name="poem.txt" caption="Una poesia di Emily Dickinson è un buon caso di test.">

```text
{{#include ../listings/ch12-an-io-project/listing-12-03/poem.txt}}
```

</Listing>

Con il testo pronto, modifica _src/main.rs_ e aggiungi il codice per leggere il file, come mostrato nella Lista 12-4.

<Listing number="12-4" file-name="src/main.rs" caption="Leggere il contenuto del file specificato dal secondo argomento">

```rust,should_panic,noplayground
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-04/src/main.rs:here}}
```

</Listing>

Per prima cosa, importiamo una parte rilevante della libreria standard con un'istruzione `use`: abbiamo bisogno di `std::fs` per gestire i file.

In `main`, la nuova istruzione `fs::read_to_string` accetta il `file_path`, apre quel file e restituisce un valore di tipo `std::io::Result<String>` che contiene il contenuto del file.

Dopo di che, aggiungiamo di nuovo un'istruzione temporanea `println!` che stampa il valore di `contents` dopo che il file è stato letto, così possiamo verificare che il programma funzioni fino a questo punto.

Eseguiamo questo codice con qualsiasi stringa come primo argomento della riga di comando (perché non abbiamo ancora implementato la parte di ricerca) e il file _poem.txt_ come secondo argomento:

```console
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-04/output.txt}}
```

Ottimo! Il codice ha letto e poi stampato il contenuto del file. Ma il codice presenta alcuni difetti. Al momento, la funzione `main` ha più responsabilità: in generale, le funzioni sono più chiare e più facili da mantenere se ciascuna è responsabile di una sola idea. L'altro problema è che non gestiamo gli errori nel modo migliore possibile. Il programma è ancora piccolo, quindi questi difetti non sono un grande problema, ma man mano che il programma crescerà, sarà più difficile correggerli in modo pulito. È una buona pratica iniziare a fare refactoring presto durante lo sviluppo di un programma, perché è molto più facile fare refactoring su piccole quantità di codice. Lo faremo nel prossimo passo.
