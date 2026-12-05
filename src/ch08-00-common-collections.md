# Collezioni comuni {#common-collections}

La libreria standard di Rust include un certo numero di strutture dati molto utili chiamate _collezioni_. La maggior parte degli altri tipi di dati rappresenta un singolo valore specifico, ma le collezioni possono contenere più valori. A differenza dei tipi array e tuple integrati, i dati a cui puntano queste collezioni sono archiviati nell'heap, il che significa che la quantità di dati non deve essere nota al momento della compilazione e può crescere o ridursi durante l'esecuzione del programma. Ogni tipo di collezione ha diverse capacità e costi, e scegliere quella appropriata per la tua situazione attuale è un'abilità che svilupperai nel tempo. In questo capitolo, discuteremo tre collezioni utilizzate molto spesso nei programmi Rust:

- Un _vettore_ ti consente di memorizzare un numero variabile di valori uno accanto all'altro.
- Una _stringa_ è una collezione di caratteri. Abbiamo già menzionato il tipo `String` in precedenza, ma in questo capitolo ne parleremo in dettaglio.
- Una _hash map_ ti consente di associare un valore a una chiave specifica. È un'implementazione particolare della struttura dati più generale chiamata _map_.

Per conoscere gli altri tipi di collezioni forniti dalla libreria standard, consulta [la documentazione][collections].

Discuteremo come creare e aggiornare vettori, stringhe e hash map, nonché ciò che rende speciale ciascuna di esse.

[collections]: https://doc.rust-lang.org/std/collections/index.html
