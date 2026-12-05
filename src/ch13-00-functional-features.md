# Funzionalità dei linguaggi funzionali: iteratori e closure {#functional-language-features-iterators-and-closures}

Il design di Rust ha attinto ispirazione da molti linguaggi e tecniche esistenti, e una delle influenze più significative è la _programmazione funzionale_. La programmazione in stile funzionale prevede spesso l'uso delle funzioni come valori, passando le funzioni come argomenti, restituendole da altre funzioni, assegnandole a variabili per un'esecuzione successiva e così via.

In questo capitolo non discuteremo su cosa sia o non sia la programmazione funzionale, ma discuteremo invece alcune funzionalità di Rust simili a quelle presenti in molti linguaggi spesso definiti funzionali.

Più nello specifico, tratteremo:

- Le _closure_, una costrutto simile a una funzione che puoi memorizzare in una variabile
- Gli _iteratori_, un modo per elaborare una serie di elementi
- Come usare le closure e gli iteratori per migliorare il progetto I/O nel Capitolo 12
- Le prestazioni delle closure e degli iteratori (spoiler: sono più veloci di quanto potresti pensare!)

Abbiamo già trattato altre funzionalità di Rust, come il pattern matching e gli enum, che sono anch'esse influenzate dallo stile funzionale. Poiché padroneggiare le closure e gli iteratori è una parte importante della scrittura di codice Rust veloce e idiomatico, dedicheremo l'intero capitolo a questi argomenti.
