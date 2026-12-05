<!-- Old headings. Do not remove or links may break. -->

<a id="managing-growing-projects-with-packages-crates-and-modules"></a>

# Package, Crate e Moduli {#packages-crates-and-modules}

Man mano che scrivi programmi di grandi dimensioni, organizzare il tuo codice diventerà sempre più importante. Raggruppando funzionalità correlate e separando il codice con caratteristiche distinte, chiarirai dove trovare il codice che implementa una particolare funzionalità e dove andare per modificare il modo in cui una funzionalità funziona.

I programmi che abbiamo scritto finora si trovavano tutti in un unico modulo in un unico file. Man mano che un progetto cresce, dovresti organizzare il codice dividendolo in più moduli e poi in più file. Un package può contenere più crate binari e opzionalmente una crate libreria. Man mano che un package cresce, puoi estrarre parti in crate separate che diventano dipendenze esterne. Questo capitolo copre tutte queste tecniche. Per progetti molto grandi composti da un insieme di package interconnessi che evolvono insieme, Cargo fornisce i workspace, che tratteremo in [“Cargo Workspaces”][workspaces]<!-- ignore --> nel Capitolo 14.

Discuteremo anche dell'incapsulamento dei dettagli di implementazione, che ti consente di riutilizzare il codice a un livello superiore: una volta implementata un'operazione, altro codice può chiamare il tuo codice tramite la sua interfaccia pubblica senza dover sapere come funziona l'implementazione. Il modo in cui scrivi il codice definisce quali parti sono pubbliche per l'uso da parte di altro codice e quali parti sono dettagli di implementazione privati di cui ti riservi il diritto di modificare. Questo è un altro modo per limitare la quantità di dettagli che devi tenere a mente.

Un concetto correlato è l'ambito (scope): il contesto annidato in cui viene scritto il codice ha un insieme di nomi definiti come "nell'ambito". Quando si legge, si scrive e si compila il codice, i programmatori e i compilatori devono sapere se un particolare nome in un particolare punto si riferisce a una variabile, una funzione, una struct, un enum, un modulo, una costante o un altro elemento e cosa significa quell'elemento. Puoi creare ambiti e cambiare quali nomi sono dentro o fuori dall'ambito. Non puoi avere due elementi con lo stesso nome nello stesso ambito; sono disponibili strumenti per risolvere i conflitti di nomi.

Rust ha una serie di funzionalità che ti consentono di gestire l'organizzazione del tuo codice, inclusi quali dettagli sono esposti, quali dettagli sono privati e quali nomi sono in ciascun ambito nei tuoi programmi. Queste funzionalità, talvolta indicate collettivamente come il _sistema dei moduli_, includono:

* **Package**: Una funzionalità di Cargo che ti consente di costruire, testare e condividere crate
* **Crate**: Un albero di moduli che produce una libreria o un eseguibile
* **Moduli e use**: Ti consentono di controllare l'organizzazione, l'ambito e la privacy dei percorsi
* **Percorsi**: Un modo per nominare un elemento, come una struct, una funzione o un modulo

In questo capitolo, tratteremo tutte queste funzionalità, discuteremo come interagiscono e spiegheremo come usarle per gestire l'ambito. Alla fine, dovresti avere una solida comprensione del sistema dei moduli ed essere in grado di lavorare con gli ambiti come un professionista!

[workspaces]: ch14-03-cargo-workspaces.html
