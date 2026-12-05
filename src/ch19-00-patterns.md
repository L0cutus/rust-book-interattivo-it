# Pattern e matching {#patterns-and-matching}

I pattern sono una sintassi speciale di Rust per confrontare la struttura dei tipi, sia complessi che semplici. L'uso dei pattern in combinazione con le espressioni `match` e altre costruzioni ti offre un maggiore controllo sul flusso di controllo del programma. Un pattern è composto da una combinazione dei seguenti elementi:

- Letterali
- Array, enum, struct o tuple destrutturati
- Variabili
- Caratteri jolly (wildcard)
- Segnaposto

Alcuni esempi di pattern includono `x`, `(a, 3)` e `Some(Color::Red)`. Nei contesti in cui i pattern sono validi, questi componenti descrivono la forma dei dati. Il nostro programma confronta quindi i valori con i pattern per determinare se la forma dei dati è corretta per continuare l'esecuzione di una specifica porzione di codice.

Per utilizzare un pattern, lo confrontiamo con un certo valore. Se il pattern corrisponde al valore, utilizziamo le parti del valore nel nostro codice. Ricorda le espressioni `match` nel Capitolo 6 che utilizzavano i pattern, come l'esempio della macchina per ordinare le monete. Se il valore corrisponde alla forma del pattern, possiamo utilizzare le parti nominate. In caso contrario, il codice associato al pattern non verrà eseguito.

Questo capitolo è una guida di riferimento su tutto ciò che riguarda i pattern. Tratteremo i posti validi in cui usare i pattern, la differenza tra pattern refutabili e irrefutabili, e i diversi tipi di sintassi dei pattern che potresti incontrare. Alla fine del capitolo, saprai come usare i pattern per esprimere molti concetti in modo chiaro.
