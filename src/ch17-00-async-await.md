# Fondamenti della programmazione asincrona: Async, Await, Futures e Streams {#fundamentals-of-asynchronous-programming-async-await-futures-and-streams}

Molte operazioni che chiediamo al computer di eseguire possono richiedere tempo per completarsi. Sarebbe utile poter fare qualcos'altro mentre aspettiamo che questi processi a lunga esecuzione terminino. I computer moderni offrono due tecniche per lavorare su più operazioni contemporaneamente: il parallelismo e la concorrenza. La logica dei nostri programmi, tuttavia, è scritta in modo prevalentemente lineare. Vorremmo poter specificare le operazioni che un programma deve eseguire e i punti in cui una funzione potrebbe mettersi in pausa e un'altra parte del programma potrebbe essere eseguita al suo posto, senza dover specificare in anticipo esattamente l'ordine e il modo in cui ogni pezzo di codice dovrebbe essere eseguito. La _programmazione asincrona_ è un'astrazione che ci permette di esprimere il nostro codice in termini di potenziali punti di pausa e risultati finali, occupandosi dei dettagli del coordinamento per noi.

Questo capitolo si basa sull'uso dei thread per il parallelismo e la concorrenza introdotto nel Capitolo 16, presentando un approccio alternativo alla scrittura del codice: i futures, gli stream e la sintassi `async` e `await` di Rust, che ci permettono di esprimere come le operazioni potrebbero essere asincrone, e le crate di terze parti che implementano i runtime asincroni: codice che gestisce e coordina l'esecuzione delle operazioni asincrone.

Consideriamo un esempio. Supponiamo di esportare un video creato per una celebrazione familiare, un'operazione che può richiedere da minuti a ore. L'esportazione del video utilizzerà tutta la potenza CPU e GPU disponibile. Se si disponesse di un solo core CPU e il sistema operativo non sospendesse l'esportazione fino al suo completamento — ovvero, se la eseguisse in modo _sincrono_ — non si potrebbe fare nient'altro sul computer mentre quel task è in esecuzione. Sarebbe un'esperienza piuttosto frustrante. Fortunatamente, il sistema operativo del computer può, e lo fa, interrompere invisibilmente l'esportazione abbastanza spesso da permettere di svolgere altri lavori contemporaneamente.

Ora supponiamo di scaricare un video condiviso da qualcun altro, un'operazione che può anche richiedere tempo ma non occupa molto tempo CPU. In questo caso, la CPU deve attendere che i dati arrivino dalla rete. Sebbene si possa iniziare a leggere i dati non appena iniziano ad arrivare, potrebbe volerci del tempo perché tutti i dati siano disponibili. Anche una volta che tutti i dati sono presenti, se il video è piuttosto grande, potrebbe richiedere almeno un secondo o due per caricarlo completamente. Potrebbe non sembrare molto, ma è un tempo lunghissimo per un processore moderno, che può eseguire miliardi di operazioni al secondo. Ancora una volta, il sistema operativo interromperà invisibilmente il programma per permettere alla CPU di eseguire altri lavori mentre aspetta che la chiamata di rete finisca.

L'esportazione del video è un esempio di operazione _CPU-bound_ o _compute-bound_. È limitata dalla potenziale velocità di elaborazione dei dati del computer all'interno della CPU o della GPU, e da quanto di quella velocità può dedicare all'operazione. Il download del video è un esempio di operazione _I/O-bound_, perché è limitato dalla velocità dell'_input e output_ del computer; può procedere solo alla velocità con cui i dati possono essere inviati attraverso la rete.

In entrambi questi esempi, le interruzioni invisibili del sistema operativo forniscono una forma di concorrenza. Tuttavia, questa concorrenza avviene solo a livello dell'intero programma: il sistema operativo interrompe un programma per permettere ad altri programmi di svolgere il loro lavoro. In molti casi, poiché comprendiamo i nostri programmi a un livello molto più granulare rispetto al sistema operativo, possiamo individuare opportunità di concorrenza che il sistema operativo non può vedere.

Ad esempio, se stiamo costruendo uno strumento per gestire i download di file, dovremmo essere in grado di scrivere il nostro programma in modo che l'avvio di un download non blocchi l'interfaccia utente, e gli utenti dovrebbero essere in grado di avviare più download contemporaneamente. Tuttavia, molte API del sistema operativo per interagire con la rete sono _blocking_; ovvero, bloccano l'avanzamento del programma fino a quando i dati che stanno elaborando non sono completamente pronti.

> Nota: Questo è il modo in cui funzionano _la maggior parte_ delle chiamate di funzione, se ci si pensa. Tuttavia, il termine _blocking_ è solitamente riservato alle chiamate di funzione che interagiscono con file, la rete o altre risorse sul computer, perché sono i casi in cui un singolo programma beneficerebbe dell'operazione essere _non_-blocking.

Potremmo evitare di bloccare il thread principale generando un thread dedicato per scaricare ogni file. Tuttavia, l'overhead delle risorse di sistema utilizzate da quei thread diventerebbe eventualmente un problema. Sarebbe preferibile che la chiamata non bloccasse affatto, e invece potremmo definire un certo numero di task che vorremmo che il nostro programma completasse e permettere al runtime di scegliere il miglior ordine e modo in cui eseguirli.

È esattamente ciò che l'astrazione _async_ (abbreviazione di _asynchronous_) di Rust ci offre. In questo capitolo, imparerai tutto sull'async mentre tratteremo i seguenti argomenti:

- Come usare la sintassi `async` e `await` di Rust ed eseguire funzioni asincrone con un runtime
- Come usare il modello async per risolvere alcune delle stesse sfide che abbiamo esaminato nel Capitolo 16
- Come il multithreading e l'async forniscano soluzioni complementari che si possono combinare in molti casi

Prima di vedere come funziona l'async in pratica, però, dobbiamo fare una breve deviazione per discutere le differenze tra parallelismo e concorrenza.

## Parallelismo e Concorrenza {#parallelism-and-concurrency}

Finora abbiamo trattato parallelismo e concorrenza come termini intercambiabili. Ora dobbiamo distinguerli più precisamente, perché le differenze emergeranno quando inizieremo a lavorare.

Consideriamo i diversi modi in cui un team potrebbe suddividere il lavoro su un progetto software. Si potrebbe assegnare a un singolo membro più task, assegnare a ogni membro un task, o usare un mix dei due approcci.

Quando un individuo lavora su diversi task diversi prima che uno di essi sia completo, questa è _concorrenza_. Un modo per implementare la concorrenza è simile ad avere due progetti diversi aperti sul computer, e quando ci si annoia o si è bloccati su un progetto, si passa all'altro. Si è solo una persona, quindi non si può fare progresso su entrambi i task esattamente nello stesso momento, ma si può fare multitasking, facendo progresso su uno alla volta passando dall'uno all'altro (vedi Figura 17-1).

<figure>

<img src="img/trpl17-01.svg" class="center" alt="A diagram with stacked boxes labeled Task A and Task B, with diamonds in them representing subtasks. Arrows point from A1 to B1, B1 to A2, A2 to B2, B2 to A3, A3 to A4, and A4 to B3. The arrows between the subtasks cross the boxes between Task A and Task B." />

<figcaption>Figura 17-1: Un flusso di lavoro concorrente, che alterna tra il Task A e il Task B</figcaption>

</figure>

Quando il team suddivide un gruppo di task facendo sì che ogni membro ne prenda uno e ci lavori da solo, questo è _parallelismo_. Ogni persona nel team può fare progresso esattamente nello stesso momento (vedi Figura 17-2).

<figure>

<img src="img/trpl17-02.svg" class="center" alt="A diagram with stacked boxes labeled Task A and Task B, with diamonds in them representing subtasks. Arrows point from A1 to A2, A2 to A3, A3 to A4, B1 to B2, and B2 to B3. No arrows cross between the boxes for Task A and Task B." />

<figcaption>Figura 17-2: Un flusso di lavoro parallelo, dove il lavoro avviene sul Task A e sul Task B indipendentemente</figcaption>

</figure>

In entrambi questi flussi di lavoro, potrebbe essere necessario coordinarsi tra task diversi. Magari si pensava che il task assegnato a una persona fosse totalmente indipendente dal lavoro degli altri, ma in realtà richiede che un'altra persona nel team finisca prima il suo task. Parte del lavoro potrebbe essere fatto in parallelo, ma parte di esso era in realtà _seriale_: poteva avvenire solo in una serie, un task dopo l'altro, come nella Figura 17-3.

<figure>

<img src="img/trpl17-03.svg" class="center" alt="A diagram with stacked boxes labeled Task A and Task B, with diamonds in them representing subtasks. In Task A, arrows point from A1 to A2, from A2 to a pair of thick vertical lines like a “pause” symbol, and from that symbol to A3. In task B, arrows point from B1 to B2, from B2 to B3, from B3 to A3, and from B3 to B4." />

<figcaption>Figura 17-3: Un flusso di lavoro parzialmente parallelo, dove il lavoro avviene sul Task A e sul Task B indipendentemente fino a quando il Task A3 è bloccato sui risultati del Task B3.</figcaption>

</figure>

Allo stesso modo, potresti renderti conto che uno dei tuoi task dipende da un altro dei tuoi task. Ora il tuo lavoro concorrente è diventato anche seriale.

Il parallelismo e la concorrenza possono intersecarsi tra loro. Se scopri che un collega è bloccato fino a quando non finisci uno dei tuoi task, probabilmente concentrerai tutti i tuoi sforzi su quel task per "sbloccare" il collega. Tu e il tuo collega non siete più in grado di lavorare in parallelo, e non sei più in grado di lavorare in modo concorrente sui tuoi task.

Le stesse dinamiche di base entrano in gioco con software e hardware. Su una macchina con un singolo core CPU, la CPU può eseguire solo un'operazione alla volta, ma può comunque lavorare in modo concorrente. Utilizzando strumenti come thread, processi e async, il computer può mettere in pausa un'attività e passare ad altre prima di tornare eventualmente a quella prima attività. Su una macchina con più core CPU, può anche lavorare in parallelo. Un core può eseguire un task mentre un altro core esegue un task completamente non correlato, e quelle operazioni avvengono effettivamente nello stesso momento.

L'esecuzione di codice async in Rust avviene solitamente in modo concorrente. A seconda dell'hardware, del sistema operativo e del runtime async che stiamo usando (ne parleremo più avanti), quella concorrenza potrebbe anche usare il parallelismo sotto il cofano.

Ora, addentriamoci nel funzionamento effettivo della programmazione async in Rust.
