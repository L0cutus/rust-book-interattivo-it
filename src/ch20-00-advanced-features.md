# Funzionalità avanzate {#advanced-features}

A questo punto, hai imparato le parti più comunemente usate del linguaggio di programmazione Rust. Prima di realizzare un altro progetto, nel Capitolo 21, esamineremo alcuni aspetti del linguaggio che potresti incontrare ogni tanto, ma che probabilmente non userai ogni giorno. Puoi usare questo capitolo come riferimento quando ti imbatti in qualcosa di sconosciuto. Le funzionalità trattate qui sono utili in situazioni molto specifiche. Anche se potresti non farvi ricorso spesso, vogliamo assicurarci che tu abbia una comprensione completa di tutte le funzionalità offerte da Rust.

In questo capitolo tratteremo:

- Unsafe Rust: come disattivare alcune delle garanzie di Rust e assumersi la responsabilità di mantenerle manualmente
- Trait avanzati: tipi associati, parametri di tipo predefiniti, sintassi completamente qualificata, supertrait e il pattern newtype in relazione ai trait
- Tipi avanzati: ulteriori dettagli sul pattern newtype, alias di tipo, il tipo `never` e i tipi a dimensione dinamica
- Funzioni e closure avanzate: puntatori a funzione e restituzione di closure
- Macro: modi per definire codice che genera altro codice in fase di compilazione

È un ventaglio di funzionalità Rust con qualcosa per tutti! Immergiamoci!
