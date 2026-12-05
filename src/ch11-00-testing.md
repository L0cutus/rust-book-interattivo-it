# Scrivere test automatizzati

Nel suo saggio del 1972 “The Humble Programmer”, Edsger W. Dijkstra affermava che “il testing dei programmi può essere un modo molto efficace per dimostrare la presenza di bug, ma è disperatamente inadeguato per dimostrarne l’assenza”. Questo non significa che non dovremmo provare a testare il più possibile!

La _correttezza_ nei nostri programmi indica quanto il nostro codice faccia ciò che intendiamo che faccia. Rust è progettato con una forte attenzione alla correttezza dei programmi, ma la correttezza è complessa e non è facile da dimostrare. Il sistema di tipi di Rust si fa carico di gran parte di questo onere, ma il sistema di tipi non può rilevare tutto. Per questo motivo, Rust include il supporto per la scrittura di test software automatizzati.

Supponiamo di scrivere una funzione `add_two` che aggiunge 2 al numero che le viene passato. La firma di questa funzione accetta un intero come parametro e restituisce un intero come risultato. Quando implementiamo e compiliamo quella funzione, Rust esegue tutti i controlli dei tipi e i controlli del borrow checker che hai imparato finora per garantire che, ad esempio, non stiamo passando un valore `String` o un riferimento non valido a questa funzione. Ma Rust _non può_ verificare che questa funzione faccia esattamente ciò che intendiamo, ovvero restituire il parametro più 2 anziché, ad esempio, il parametro più 10 o il parametro meno 50! È qui che entrano in gioco i test.

Possiamo scrivere test che asseriscono, ad esempio, che quando passiamo `3` alla funzione `add_two`, il valore restituito è `5`. Possiamo eseguire questi test ogni volta che apportiamo modifiche al nostro codice per assicurarci che il comportamento corretto esistente non sia cambiato.

Il testing è un’abilità complessa: sebbene non possiamo coprire in un solo capitolo ogni dettaglio su come scrivere buoni test, in questo capitolo discuteremo la meccanica delle funzionalità di testing di Rust. Parleremo delle annotazioni e delle macro disponibili quando scrivi i tuoi test, del comportamento predefinito e delle opzioni fornite per eseguire i tuoi test, e di come organizzare i test in unit test e integration test.
