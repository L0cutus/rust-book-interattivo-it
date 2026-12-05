## `panic!` o no `panic!` {#to-panic-or-not-to-panic}

Quindi, come si decide quando chiamare `panic!` e quando restituire un `Result`? Quando il codice va in panic, non c'è modo di recuperare. Potresti chiamare `panic!` per qualsiasi situazione di errore, che ci sia o meno un modo possibile per recuperare, ma in tal caso stai prendendo tu la decisione che una situazione è irrecuperabile per conto del codice chiamante. Quando scegli di restituire un valore `Result`, offri al codice chiamante delle opzioni. Il codice chiamante potrebbe scegliere di tentare un recupero in un modo appropriato per la sua situazione, oppure potrebbe decidere che un valore `Err` in questo caso è irrecuperabile, quindi può chiamare `panic!` e trasformare il tuo errore recuperabile in uno irrecuperabile. Pertanto, restituire `Result` è una buona scelta predefinita quando stai definendo una funzione che potrebbe fallire.

In situazioni come esempi, codice prototipale e test, è più appropriato scrivere codice che va in panic invece di restituire un `Result`. Esploriamo perché, poi discuteremo le situazioni in cui il compilatore non può stabilire che il fallimento è impossibile, ma tu come essere umano puoi. Il capitolo si concluderà con alcune linee guida generali su come decidere se andare in panic nel codice di una libreria.

### Esempi, Codice Prototipale e Test {#examples-prototype-code-and-tests}

Quando stai scrivendo un esempio per illustrare un concetto, includere anche codice robusto per la gestione degli errori può rendere l'esempio meno chiaro. Negli esempi, si intende che una chiamata a un metodo come `unwrap` che potrebbe andare in panic è un segnaposto per il modo in cui vorresti che la tua applicazione gestisse gli errori, il che può variare in base a ciò che il resto del tuo codice sta facendo.

Allo stesso modo, i metodi `unwrap` e `expect` sono molto utili quando stai prototipando e non sei ancora pronto a decidere come gestire gli errori. Lasciano marcatori chiari nel tuo codice per quando sarai pronto a rendere il tuo programma più robusto.

Se una chiamata a un metodo fallisce in un test, vorresti che l'intero test fallisse, anche se quel metodo non è la funzionalità sotto test. Poiché `panic!` è il modo in cui un test viene contrassegnato come fallito, chiamare `unwrap` o `expect` è esattamente ciò che dovrebbe accadere.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="cases-in-which-you-have-more-information-than-the-compiler"></a>

### Quando Hai Più Informazioni del Compilatore {#when-you-have-more-information-than-the-compiler}

Sarebbe anche appropriato chiamare `expect` quando hai qualche altra logica che garantisce che il `Result` avrà un valore `Ok`, ma la logica non è qualcosa che il compilatore comprende. Avrai comunque un valore `Result` che devi gestire: qualunque operazione tu stia chiamando ha ancora la possibilità di fallire in generale, anche se è logicamente impossibile nella tua situazione particolare. Se puoi garantire ispezionando manualmente il codice che non avrai mai una variante `Err`, è perfettamente accettabile chiamare `expect` e documentare il motivo per cui pensi che non avrai mai una variante `Err` nel testo dell'argomento. Ecco un esempio:

```rust
{{#rustdoc_include ../listings/ch09-error-handling/no-listing-08-unwrap-that-cant-fail/src/main.rs:here}}
```

Stiamo creando un'istanza `IpAddr` analizzando una stringa hardcoded. Possiamo vedere che `127.0.0.1` è un indirizzo IP valido, quindi è accettabile usare `expect` qui. Tuttavia, avere una stringa hardcoded valida non cambia il tipo di ritorno del metodo `parse`: otteniamo ancora un valore `Result`, e il compilatore ci farà comunque gestire il `Result` come se la variante `Err` fosse una possibilità perché il compilatore non è abbastanza intelligente da vedere che questa stringa è sempre un indirizzo IP valido. Se la stringa dell'indirizzo IP provenisse da un utente invece di essere hardcoded nel programma e quindi _avesse_ una possibilità di fallimento, vorremmo definitely gestire il `Result` in un modo più robusto. Menzionare l'assunzione che questo indirizzo IP è hardcoded ci spingerà a cambiare `expect` con codice di gestione degli errori migliore se, in futuro, dovremo ottenere l'indirizzo IP da un'altra fonte.

### Linee Guida per la Gestione degli Errori {#guidelines-for-error-handling}

È consigliabile far andare in panic il tuo codice quando è possibile che il tuo codice finisca in uno stato errato. In questo contesto, uno _stato errato_ è quando qualche assunzione, garanzia, contratto o invariante è stato violato, come quando valori non validi, valori contraddittori o valori mancanti vengono passati al tuo codice, più una o più delle seguenti condizioni:

- Lo stato errato è qualcosa di inaspettato, a differenza di qualcosa che probabilmente accadrà occasionalmente, come un utente che inserisce dati nel formato sbagliato.
- Il tuo codice dopo questo punto deve fare affidamento sul non essere in questo stato errato, piuttosto che controllare il problema a ogni passo.
- Non c'è un buon modo per codificare queste informazioni nei tipi che usi. Lavoreremo attraverso un esempio di cosa intendiamo in ["Codificare Stati e Comportamenti come Tipi"][encoding]<!-- ignore --> nel Capitolo 18.

Se qualcuno chiama il tuo codice e passa valori che non hanno senso, è meglio restituire un errore se possibile, così che l'utente della libreria possa decidere cosa vuole fare in quel caso. Tuttavia, nei casi in cui continuare potrebbe essere insicuro o dannoso, la scelta migliore potrebbe essere chiamare `panic!` e avvisare la persona che usa la tua libreria del bug nel suo codice, così che possa correggerlo durante lo sviluppo. Allo stesso modo, `panic!` è spesso appropriato se stai chiamando codice esterno che è fuori dal tuo controllo e restituisce uno stato non valido che non hai modo di correggere.

Tuttavia, quando il fallimento è previsto, è più appropriato restituire un `Result` piuttosto che fare una chiamata `panic!`. Esempi includono un parser a cui vengono dati dati malformati o una richiesta HTTP che restituisce uno stato che indica che hai raggiunto un limite di frequenza. In questi casi, restituire un `Result` indica che il fallimento è una possibilità prevista che il codice chiamante deve decidere come gestire.

Quando il tuo codice esegue un'operazione che potrebbe mettere a rischio un utente se chiamata usando valori non validi, il tuo codice dovrebbe verificare che i valori siano validi prima e andare in panic se i valori non sono validi. Questo è principalmente per motivi di sicurezza: tentare di operare su dati non validi può esporre il tuo codice a vulnerabilità. Questa è la ragione principale per cui la libreria standard chiamerà `panic!` se tenti un accesso alla memoria fuori dai limiti: tentare di accedere alla memoria che non appartiene alla struttura dati corrente è un comune problema di sicurezza. Le funzioni hanno spesso _contratti_: il loro comportamento è garantito solo se gli input soddisfano requisiti particolari. Andare in panic quando il contratto è violato ha senso perché una violazione del contratto indica sempre un bug lato chiamante, e non è un tipo di errore che vuoi che il codice chiamante debba gestire esplicitamente. In effetti, non c'è un modo ragionevole per il codice chiamante di recuperare; i _programmer_ chiamanti devono correggere il codice. I contratti per una funzione, specialmente quando una violazione causerà un panic, dovrebbero essere spiegati nella documentazione API della funzione.

Tuttavia, avere molti controlli di errore in tutte le tue funzioni sarebbe verboso e fastidioso. Fortunatamente, puoi usare il sistema di tipi di Rust (e quindi il controllo dei tipi fatto dal compilatore) per fare molti dei controlli per te. Se la tua funzione ha un tipo particolare come parametro, puoi procedere con la logica del tuo codice sapendo che il compilatore ha già garantito che hai un valore valido. Per esempio, se hai un tipo invece di un `Option`, il tuo programma si aspetta di avere _qualcosa_ piuttosto che _niente_. Il tuo codice quindi non deve gestire due casi per le varianti `Some` e `None`: avrà solo un caso per avere definitivamente un valore. Il codice che cerca di passare niente alla tua funzione non compilerà nemmeno, quindi la tua funzione non deve controllare quel caso a runtime. Un altro esempio è usare un tipo intero senza segno come `u32`, che garantisce che il parametro non sia mai negativo.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="creating-custom-types-for-validation"></a>

### Tipi Personalizzati per la Validazione {#custom-types-for-validation}

Portiamo l'idea di usare il sistema di tipi di Rust per garantire di avere un valore valido un passo oltre e guardiamo alla creazione di un tipo personalizzato per la validazione. Ricorda il gioco per indovinare il numero nel Capitolo 2 in cui il nostro codice chiedeva all'utente di indovinare un numero tra 1 e 100. Non abbiamo mai validato che il tentativo dell'utente fosse tra quei numeri prima di controllarlo contro il nostro numero segreto; abbiamo solo validato che il tentativo fosse positivo. In questo caso, le conseguenze non erano molto gravi: la nostra uscita "Troppo alto" o "Troppo basso" sarebbe comunque stata corretta. Ma sarebbe stato un miglioramento utile guidare l'utente verso tentativi validi e avere un comportamento diverso quando l'utente indovina un numero fuori gamma rispetto a quando l'utente digita, per esempio, lettere invece.

Un modo per farlo sarebbe analizzare il tentativo come un `i32` invece che solo un `u32` per permettere numeri potenzialmente negativi, e poi aggiungere un controllo che il numero sia nella gamma, così:

<Listing file-name="src/main.rs">

```rust,ignore
{{#rustdoc_include ../listings/ch09-error-handling/no-listing-09-guess-out-of-range/src/main.rs:here}}
```

</Listing>

L'espressione `if` controlla se il nostro valore è fuori gamma, informa l'utente del problema e chiama `continue` per iniziare la prossima iterazione del ciclo e chiedere un altro tentativo. Dopo l'espressione `if`, possiamo procedere con i confronti tra `guess` e il numero segreto sapendo che `guess` è tra 1 e 100.

Tuttavia, questa non è una soluzione ideale: se fosse assolutamente critico che il programma operi solo su valori tra 1 e 100, e avesse molte funzioni con questo requisito, avere un controllo come questo in ogni funzione sarebbe noioso (e potrebbe impattare le prestazioni).

Invece, possiamo creare un nuovo tipo in un modulo dedicato e mettere le validazioni in una funzione per creare un'istanza del tipo piuttosto che ripetere le validazioni ovunque. In questo modo, è sicuro per le funzioni usare il nuovo tipo nelle loro firme e usare con sicurezza i valori che ricevono. La Lista 9-13 mostra un modo per definire un tipo `Guess` che creerà un'istanza di `Guess` solo se la funzione `new` riceve un valore tra 1 e 100.

<Listing number="9-13" caption="Un tipo `Guess` che continuerà solo con valori tra 1 e 100" file-name="src/guessing_game.rs">

```rust
{{#rustdoc_include ../listings/ch09-error-handling/listing-09-13/src/guessing_game.rs}}
```

</Listing>

Nota che questo codice in *src/guessing_game.rs* dipende dall'aggiunta di una dichiarazione di modulo `mod guessing_game;` in *src/lib.rs* che non abbiamo mostrato qui. All'interno del file di questo nuovo modulo, definiamo una struct chiamata `Guess` che ha un campo chiamato `value` che contiene un `i32`. È qui che il numero verrà memorizzato.

Poi, implementiamo una funzione associata chiamata `new` su `Guess` che crea istanze di valori `Guess`. La funzione `new` è definita per avere un parametro chiamato `value` di tipo `i32` e per restituire un `Guess`. Il codice nel corpo della funzione `new` testa `value` per assicurarsi che sia tra 1 e 100. Se `value` non supera questo test, facciamo una chiamata `panic!`, che avviserà il programmatore che sta scrivendo il codice chiamante che ha un bug che deve correggere, perché creare un `Guess` con un `value` fuori da questa gamma violerebbe il contratto su cui `Guess::new` fa affidamento. Le condizioni in cui `Guess::new` potrebbe andare in panic dovrebbero essere discusse nella sua documentazione API pubblica; tratteremo le convenzioni di documentazione che indicano la possibilità di un `panic!` nella documentazione API che crei nel Capitolo 14. Se `value` supera il test, creiamo un nuovo `Guess` con il suo campo `value` impostato al parametro `value` e restituiamo il `Guess`.

Poi, implementiamo un metodo chiamato `value` che prende in prestito `self`, non ha altri parametri e restituisce un `i32`. Questo tipo di metodo è talvolta chiamato _getter_ perché il suo scopo è ottenere alcuni dati dai suoi campi e restituirli. Questo metodo pubblico è necessario perché il campo `value` della struct `Guess` è privato. È importante che il campo `value` sia privato così che il codice che usa la struct `Guess` non sia permesso impostare `value` direttamente: il codice fuori dal modulo `guessing_game` _deve_ usare la funzione `Guess::new` per creare un'istanza di `Guess`, garantendo così che non ci sia modo per un `Guess` di avere un `value` che non sia stato controllato dalle condizioni nella funzione `Guess::new`.

Una funzione che ha un parametro o restituisce solo numeri tra 1 e 100 potrebbe quindi dichiarare nella sua firma che prende o restituisce un `Guess` piuttosto che un `i32` e non avrebbe bisogno di fare ulteriori controlli nel suo corpo.

{{#quiz ../quizzes/ch09-03-panic-or-not.toml}}

## Riepilogo {#summary}

Le funzionalità di gestione degli errori di Rust sono progettate per aiutarti a scrivere codice più robusto. La macro `panic!` segnala che il tuo programma è in uno stato che non può gestire e ti permette di dire al processo di fermarsi invece di provare a procedere con valori non validi o errati. L'enum `Result` usa il sistema di tipi di Rust per indicare che le operazioni potrebbero fallire in un modo da cui il tuo codice potrebbe recuperare. Puoi usare `Result` per dire al codice che chiama il tuo codice che deve gestire il potenziale successo o fallimento. Usare `panic!` e `Result` nelle situazioni appropriate renderà il tuo codice più affidabile di fronte a problemi inevitabili.

Ora che hai visto modi utili in cui la libreria standard usa i generici con gli enum `Option` e `Result`, parleremo di come funzionano i generici e come puoi usarli nel tuo codice.

[encoding]: ch18-03-oo-design-patterns.html#encoding-states-and-behavior-as-types
