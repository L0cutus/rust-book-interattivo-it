# Progetto finale: creazione di un server web multithread {#final-project-building-a-multithreaded-web-server}

È stato un lungo percorso, ma siamo giunti alla fine del libro. In questo capitolo, costruiremo insieme un ultimo progetto per dimostrare alcuni dei concetti trattati negli ultimi capitoli e per ripassare alcune lezioni precedenti.

Per il nostro progetto finale, creeremo un server web che visualizza “Hello!” e che appare come mostrato nella Figura 21-1 in un browser web.

Ecco il nostro piano per la costruzione del server web:

1. Imparare qualcosa su TCP e HTTP.
2. Ascoltare le connessioni TCP su un socket.
3. Analizzare un piccolo numero di richieste HTTP.
4. Creare una risposta HTTP corretta.
5. Migliorare la produttività del nostro server con un thread pool.

<img alt="Screenshot of a web browser visiting the address 127.0.0.1:8080 displaying a webpage with the text content “Hello! Hi from Rust”" src="img/trpl21-01.png" class="center" style="width: 50%;" />

<span class="caption">Figura 21-1: Il nostro progetto finale condiviso</span>

Prima di iniziare, dovremmo menzionare due dettagli. In primo luogo, il metodo che utilizzeremo non sarà il modo migliore per costruire un server web con Rust. I membri della community hanno pubblicato numerosi crate pronti per la produzione disponibili su [crates.io](https://crates.io/) che offrono implementazioni di server web e thread pool più complete di quelle che costruiremo noi. Tuttavia, la nostra intenzione in questo capitolo è aiutarti ad apprendere, non a scegliere la strada più facile. Poiché Rust è un linguaggio di programmazione di sistema, possiamo scegliere il livello di astrazione con cui lavorare e possiamo scendere a un livello inferiore rispetto a quanto sia possibile o pratico in altri linguaggi.

In secondo luogo, non utilizzeremo `async` e `await` qui. La costruzione di un thread pool è già una sfida abbastanza grande di per sé, senza aggiungere anche la costruzione di un runtime asincrono! Tuttavia, faremo notare come `async` e `await` potrebbero essere applicabili ad alcuni degli stessi problemi che vedremo in questo capitolo. In definitiva, come abbiamo notato nel Capitolo 17, molti runtime asincroni utilizzano thread pool per gestire il loro lavoro.

Scriveremo quindi il server HTTP di base e il thread pool manualmente, in modo che tu possa imparare le idee e le tecniche generali alla base dei crate che potresti usare in futuro.
