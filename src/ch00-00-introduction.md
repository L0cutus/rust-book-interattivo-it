# Introduzione {#introduction}

> Nota: Questa edizione del libro è la stessa di [The Rust Programming
> Language][nsprust] disponibile in formato cartaceo ed ebook da [No Starch
> Press][nsp].

[nsprust]: https://nostarch.com/rust-programming-language-3rd-edition
[nsp]: https://nostarch.com/

Benvenuto in _The Rust Programming Language_, un libro introduttivo su Rust.
Il linguaggio di programmazione Rust ti aiuta a scrivere software più veloce e
più affidabile. L'ergonomia di alto livello e il controllo di basso livello
sono spesso in conflitto nella progettazione dei linguaggi di programmazione;
Rust sfida questo conflitto. Bilanciando una potente capacità tecnica e una
grande esperienza per lo sviluppatore, Rust ti offre la possibilità di
controllare i dettagli di basso livello (come l'uso della memoria) senza tutti
i grattacapi tradizionalmente associati a tale controllo.

## A chi è destinato Rust {#who-rust-is-for}

Rust è ideale per molte persone per una varietà di motivi. Diamo un'occhiata ad
alcuni dei gruppi più importanti.

### Team di sviluppatori {#teams-of-developers}

Rust si sta rivelando uno strumento produttivo per la collaborazione tra grandi
team di sviluppatori con diversi livelli di conoscenza della programmazione di
sistemi. Il codice di basso livello è soggetto a vari bug sottili, che nella
maggior parte degli altri linguaggi possono essere individuati solo tramite
test estesi e un'attenta revisione del codice da parte di sviluppatori
esperti. In Rust, il compilatore gioca un ruolo di guardiano rifiutandosi di
compilare codice con questi bug sfuggenti, inclusi i bug di concorrenza.
Lavorando a fianco del compilatore, il team può dedicare il suo tempo a
concentrarsi sulla logica del programma piuttosto che a inseguire i bug.

Rust porta anche strumenti di sviluppo contemporanei nel mondo della
programmazione di sistemi:

- Cargo, il gestore delle dipendenze e lo strumento di build incluso, rende
  l'aggiunta, la compilazione e la gestione delle dipendenze indolore e
  coerente in tutto l'ecosistema Rust.
- Lo strumento di formattazione `rustfmt` garantisce uno stile di codice
  coerente tra gli sviluppatori.
- Il Rust Language Server alimenta l'integrazione nell'ambiente di sviluppo
  integrato (IDE) per il completamento del codice e i messaggi di errore
  inline.

Utilizzando questi e altri strumenti nell'ecosistema Rust, gli sviluppatori
possono essere produttivi mentre scrivono codice a livello di sistema.

### Studenti {#students}

Rust è per gli studenti e per coloro che sono interessati a imparare i
concetti dei sistemi. Usando Rust, molte persone hanno imparato argomenti come
lo sviluppo di sistemi operativi. La comunità è molto accogliente e felice di
rispondere alle domande degli studenti. Attraverso sforzi come questo libro, i
team di Rust vogliono rendere i concetti dei sistemi più accessibili a più
persone, specialmente a quelle nuove alla programmazione.

### Aziende {#companies}

Centinaia di aziende, grandi e piccole, usano Rust in produzione per una
varietà di compiti, inclusi strumenti da riga di comando, servizi web,
strumenti DevOps, dispositivi embedded, analisi e transcodifica audio e video,
criptovalute, bioinformatica, motori di ricerca, applicazioni Internet of
Things, machine learning e persino parti importanti del browser web Firefox.

### Sviluppatori Open Source {#open-source-developers}

Rust è per le persone che vogliono costruire il linguaggio di programmazione
Rust, la comunità, gli strumenti di sviluppo e le librerie. Ci piacerebbe
averti come contributore al linguaggio Rust.

### Persone che apprezzano la velocità e la stabilità {#people-who-value-speed-and-stability}

Rust è per le persone che bramano velocità e stabilità in un linguaggio. Per
velocità, intendiamo sia la rapidità con cui il codice Rust può essere
eseguito sia la velocità con cui Rust ti permette di scrivere programmi. I
controlli del compilatore Rust garantiscono la stabilità attraverso l'aggiunta
di funzionalità e il refactoring. Questo è in contrasto con il codice legacy
fragile nei linguaggi senza questi controlli, che gli sviluppatori spesso hanno
paura di modificare. Aspirando ad astrazioni a costo zero—funzionalità di
livello superiore che compilano in codice di livello inferiore veloce quanto il
codice scritto manualmente—Rust si impegna a rendere il codice sicuro anche
veloce.

Il linguaggio Rust spera di supportare molti altri utenti; quelli menzionati
qui sono solo alcuni dei principali stakeholder. Nel complesso, la più grande
ambizione di Rust è eliminare i compromessi che i programmatori hanno accettato
per decenni fornendo sicurezza _e_ produttività, velocità _e_ ergonomia. Prova
Rust e vedi se le sue scelte funzionano per te.

## A chi è destinato questo libro {#who-this-book-is-for}

Questo libro presuppone che tu abbia scritto codice in un altro linguaggio di
programmazione, ma non fa alcuna assunzione su quale. Abbiamo cercato di
rendere il materiale ampiamente accessibile a persone provenienti da una vasta
gamma di background di programmazione. Non spendiamo molto tempo a parlare di
cosa _è_ la programmazione o di come pensarla. Se sei completamente nuovo alla
programmazione, sarebbe meglio leggere un libro che fornisca specificamente
un'introduzione alla programmazione.

## Come usare questo libro {#how-to-use-this-book}

In generale, questo libro presuppone che tu lo legga in sequenza dall'inizio
alla fine. I capitoli successivi si basano sui concetti dei capitoli
precedenti, e i capitoli precedenti potrebbero non approfondire i dettagli su
un argomento particolare ma torneranno sull'argomento in un capitolo successivo.

Troverai due tipi di capitoli in questo libro: capitoli sui concetti e capitoli
sul progetto. Nei capitoli sui concetti, imparerai un aspetto di Rust. Nei
capitoli sul progetto, costruiremo insieme piccoli programmi, applicando ciò
che hai imparato finora. Il Capitolo 2, il Capitolo 12 e il Capitolo 21 sono
capitoli sul progetto; gli altri sono capitoli sui concetti.

**Il Capitolo 1** spiega come installare Rust, come scrivere un programma
"Hello, world!" e come usare Cargo, il gestore di pacchetti e lo strumento di
build di Rust. **Il Capitolo 2** è un'introduzione pratica alla scrittura di un
programma in Rust, facendoti costruire un gioco in cui bisogna indovinare un numero.
Qui, trattiamo i concetti ad alto livello e i capitoli successivi forniranno
ulteriori dettagli. Se vuoi sporcarti le mani subito, il Capitolo 2 è il posto
giusto. Se sei un apprendista particolarmente meticoloso che preferisce
imparare ogni dettaglio prima di passare al successivo, potresti voler saltare
il Capitolo 2 e andare direttamente al **Capitolo 3**, che copre le
caratteristiche di Rust simili a quelle di altri linguaggi di programmazione;
poi, puoi tornare al Capitolo 2 quando vuoi lavorare su un progetto applicando
i dettagli che hai imparato.

Nel **Capitolo 4**, imparerai il sistema di ownership di Rust. **Il Capitolo
5** discute gli struct e i metodi. **Il Capitolo 6** copre gli enum, le
espressioni `match` e le costruzioni di flusso di controllo `if let` e
`let...else`. Userai gli struct e gli enum per creare tipi personalizzati.

Nel **Capitolo 7**, imparerai il sistema di moduli di Rust e le regole di
privacy per organizzare il tuo codice e la sua interfaccia di programmazione
delle applicazioni (API) pubblica. **Il Capitolo 8** discute alcune strutture
di dati di raccolta comuni fornite dalla libreria standard: vettori, stringhe
e mappe hash. **Il Capitolo 9** esplora la filosofia e le tecniche di gestione
degli errori di Rust.

**Il Capitolo 10** approfondisce i generici, i trait e i lifetime, che ti danno
il potere di definire codice che si applica a più tipi. **Il Capitolo 11** è
tutto incentrato sui test, che anche con le garanzie di sicurezza di Rust sono
necessari per garantire che la logica del tuo programma sia corretta. Nel
**Capitolo 12**, costruiremo la nostra implementazione di un sottoinsieme di
funzionalità dello strumento da riga di comando `grep` che cerca testo nei
file. Per questo, useremo molti dei concetti discussi nei capitoli precedenti.

**Il Capitolo 13** esplora le closure e gli iteratori: funzionalità di Rust
provenienti dai linguaggi di programmazione funzionali. Nel **Capitolo 14**,
esamineremo Cargo più in profondità e parleremo delle migliori pratiche per
condividere le tue librerie con altri. **Il Capitolo 15** discute i puntatori
intelligenti forniti dalla libreria standard e i trait che abilitano la loro
funzionalità.

Nel **Capitolo 16**, esamineremo diversi modelli di programmazione concorrente
e parleremo di come Rust ti aiuta a programmare in più thread senza paura. Nel
**Capitolo 17**, costruiamo su questo esplorando la sintassi async e await di
Rust, insieme a task, future e stream, e il modello di concorrenza leggero che
abilitano.

**Il Capitolo 18** esamina come gli idiomi Rust si confrontano con i principi
della programmazione orientata agli oggetti che potresti conoscere. **Il
Capitolo 19** è un riferimento sui pattern e sul pattern matching, che sono
modi potenti per esprimere idee nei programmi Rust. **Il Capitolo 20**
contiene un assortimento di argomenti avanzati di interesse, inclusi Rust
unsafe, macro e altro sui lifetime, i trait, i tipi, le funzioni e le closure.

Nel **Capitolo 21**, completeremo un progetto in cui implementeremo un server
web multithreaded di basso livello!

Infine, alcune appendici contengono informazioni utili sul linguaggio in un
formato più simile a un riferimento. **L'Appendice A** copre le parole chiave
di Rust, **l'Appendice B** copre gli operatori e i simboli di Rust,
**l'Appendice C** copre i trait derivabili forniti dalla libreria standard,
**l'Appendice D** copre alcuni utili strumenti di sviluppo e **l'Appendice E**
spiega le edizioni di Rust. Nell'**Appendice F**, puoi trovare traduzioni del
libro, e nell'**Appendice G** tratteremo come viene realizzato Rust e cosa è
Rust nightly.

Non c'è un modo sbagliato di leggere questo libro: se vuoi saltare avanti,
fallo! Potresti dover tornare ai capitoli precedenti se incontri confusione.
Ma fai ciò che funziona per te.

<span id="ferris"></span>

Una parte importante del processo di apprendimento di Rust è imparare a leggere
i messaggi di errore visualizzati dal compilatore: questi ti guideranno verso
codice funzionante. Pertanto, forniremo molti esempi che non compilano insieme
al messaggio di errore che il compilatore ti mostrerà in ogni situazione. Sappi
che se inserisci ed esegui un esempio casuale, potrebbe non compilare! Assicurati
di leggere il testo circostante per vedere se l'esempio che stai cercando di
eseguire è destinato a generare un errore. Nella maggior parte delle
situazioni, ti condurremo alla versione corretta di qualsiasi codice che non
compila. Ferris ti aiuterà anche a distinguere il codice che non è destinato a
funzionare:

| Ferris                                                                                                           | Significato                                      |
| ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------ |
| <img src="img/ferris/does_not_compile.svg" class="ferris-explain" alt="Ferris con un punto interrogativo"/>     | Questo codice non compila!                       |
| <img src="img/ferris/panics.svg" class="ferris-explain" alt="Ferris che alza le mani"/>                         | Questo codice va in panic!                       |
| <img src="img/ferris/not_desired_behavior.svg" class="ferris-explain" alt="Ferris con un artiglio alzato, che scrolla le spalle"/> | Questo codice non produce il comportamento desiderato. |

Nella maggior parte delle situazioni, ti condurremo alla versione corretta di
qualsiasi codice che non compila.

## Codice sorgente {#source-code}

I file sorgente da cui è generato questo libro si trovano su
[GitHub][book].

[book]: https://github.com/rust-lang/book/tree/main/src
