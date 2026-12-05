# Un progetto I/O: creare un programma da riga di comando {#an-io-project-building-a-command-line-program}

Questo capitolo è un riepilogo delle molte competenze acquisite finora e un'esplorazione di alcune altre funzionalità della libreria standard. Costruiremo uno strumento da riga di comando che interagisce con l'input/output dei file e della riga di comando per mettere in pratica alcuni dei concetti di Rust che ormai padroneggi.

> **Nota:** in questo capitolo non ci sono quiz, poiché si tratta semplicemente di una guida pratica passo dopo passo.

La velocità, la sicurezza, l'output in un singolo binario e il supporto multipiattaforma di Rust lo rendono un linguaggio ideale per creare strumenti da riga di comando; per il nostro progetto, quindi, creeremo una nostra versione del classico strumento di ricerca da riga di comando `grep` (**g**lobally search a **r**egular **e**xpression and **p**rint). Nel caso d'uso più semplice, `grep` cerca una stringa specificata in un file specificato. Per farlo, `grep` accetta come argomenti un percorso di file e una stringa. Quindi, legge il file, trova le righe che contengono la stringa argomento e le stampa.

Lungo il percorso, mostreremo come far sì che il nostro strumento da riga di comando utilizzi le funzionalità del terminale che molti altri strumenti da riga di comando impiegano. Leggeremo il valore di una variabile d'ambiente per consentire all'utente di configurare il comportamento del nostro strumento. Stamperemo anche i messaggi di errore sul flusso di console di errore standard (`stderr`) invece che sull'output standard (`stdout`), in modo che, ad esempio, l'utente possa reindirizzare l'output corretto a un file continuando a vedere i messaggi di errore sullo schermo.

Un membro della community di Rust, Andrew Gallant, ha già creato una versione completa e molto veloce di `grep`, chiamata `ripgrep`. Per confronto, la nostra versione sarà piuttosto semplice, ma questo capitolo ti fornirà alcune delle conoscenze di base necessarie per comprendere un progetto reale come `ripgrep`.

Il nostro progetto `grep` combinerà una serie di concetti che hai imparato finora:

- Organizzazione del codice ([Capitolo 7][ch7]<!-- ignore -->)
- Utilizzo di vettori e stringhe ([Capitolo 8][ch8]<!-- ignore -->)
- Gestione degli errori ([Capitolo 9][ch9]<!-- ignore -->)
- Utilizzo di trait e lifetime dove appropriato ([Capitolo 10][ch10]<!-- ignore -->)
- Scrittura di test ([Capitolo 11][ch11]<!-- ignore -->)

Introdurremo brevemente anche le closure, gli iteratori e gli oggetti trait, che il [Capitolo 13][ch13]<!-- ignore --> e il [Capitolo 18][ch18]<!-- ignore --> tratteranno in dettaglio.

[ch7]: ch07-00-managing-growing-projects-with-packages-crates-and-modules.html
[ch8]: ch08-00-common-collections.html
[ch9]: ch09-00-error-handling.html
[ch10]: ch10-00-generics.html
[ch11]: ch11-00-testing.html
[ch13]: ch13-00-functional-features.html
[ch18]: ch18-00-oop.html
