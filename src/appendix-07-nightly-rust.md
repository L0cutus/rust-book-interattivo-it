## Appendice G - Come viene creato Rust e “Nightly Rust” {#appendix-g---how-rust-is-made-and-nightly-rust}

Questo appendice riguarda il modo in cui Rust viene creato e come ciò influisce su di te come sviluppatore Rust.

### Stabilità senza stagnazione {#stability-without-stagnation}

Come linguaggio, Rust tiene molto alla stabilità del tuo codice. Vogliamo che Rust sia una base solida su cui costruire, e se le cose cambiassero costantemente, ciò sarebbe impossibile. Allo stesso tempo, se non potessimo sperimentare con nuove funzionalità, potremmo non scoprire difetti importanti fino al loro rilascio, quando non possiamo più apportare modifiche.

La nostra soluzione a questo problema è ciò che chiamiamo “stabilità senza stagnazione”, e il nostro principio guida è questo: non dovresti mai temere di aggiornare a una nuova versione di Rust stabile. Ogni aggiornamento dovrebbe essere indolore, ma dovrebbe anche portarti nuove funzionalità, meno bug e tempi di compilazione più rapidi.

### Choo, Choo! Canali di rilascio e salire sui treni {#choo-choo-release-channels-and-riding-the-trains}

Lo sviluppo di Rust opera secondo un _orario dei treni_. Cioè, tutto lo sviluppo viene effettuato nel ramo principale del repository di Rust. I rilasci seguono un modello di treno di rilascio software, utilizzato da Cisco IOS e da altri progetti software. Esistono tre _canali di rilascio_ per Rust:

- Nightly
- Beta
- Stable

La maggior parte degli sviluppatori Rust utilizza principalmente il canale stable, ma coloro che vogliono provare nuove funzionalità sperimentali possono usare nightly o beta.

Ecco un esempio di come funziona il processo di sviluppo e rilascio: supponiamo che il team Rust stia lavorando al rilascio di Rust 1.5. Quel rilascio è avvenuto a dicembre 2015, ma ci fornirà numeri di versione realistici. Una nuova funzionalità viene aggiunta a Rust: un nuovo commit arriva nel ramo principale. Ogni notte, viene prodotta una nuova versione nightly di Rust. Ogni giorno è un giorno di rilascio, e questi rilasci vengono creati automaticamente dalla nostra infrastruttura di rilascio. Quindi, col passare del tempo, i nostri rilasci appaiono così, una volta per notte:

```text
nightly: * - - * - - *
```

Ogni sei settimane, è il momento di preparare un nuovo rilascio! Il ramo `beta` del repository di Rust si dirama dal ramo principale utilizzato da nightly. Ora, ci sono due rilasci:

```text
nightly: * - - * - - *
                     |
beta:                *
```

La maggior parte degli utenti di Rust non utilizza attivamente i rilasci beta, ma li testa nel proprio sistema CI per aiutare Rust a scoprire possibili regressioni. Nel frattempo, c’è ancora un rilascio nightly ogni notte:

```text
nightly: * - - * - - * - - * - - *
                     |
beta:                *
```

Supponiamo che venga trovata una regressione. Meno male che abbiamo avuto un po’ di tempo per testare il rilascio beta prima che la regressione si infilasse in un rilascio stable! La correzione viene applicata al ramo principale, in modo che nightly sia corretto, e poi la correzione viene retroportata nel ramo `beta`, e viene prodotto un nuovo rilascio di beta:

```text
nightly: * - - * - - * - - * - - * - - *
                     |
beta:                * - - - - - - - - *
```

Sei settimane dopo la creazione della prima beta, è il momento di un rilascio stable! Il ramo `stable` viene prodotto dal ramo `beta`:

```text
nightly: * - - * - - * - - * - - * - - * - * - *
                     |
beta:                * - - - - - - - - *
                                       |
stable:                                *
```

Evviva! Rust 1.5 è pronto! Tuttavia, abbiamo dimenticato una cosa: poiché sono passate sei settimane, abbiamo anche bisogno di una nuova beta della _prossima_ versione di Rust, 1.6. Quindi, dopo che `stable` si è diramato da `beta`, la prossima versione di `beta` si dirama di nuovo da `nightly`:

```text
nightly: * - - * - - * - - * - - * - - * - * - *
                     |                         |
beta:                * - - - - - - - - *       *
                                       |
stable:                                *
```

Questo è chiamato “modello a treno” perché ogni sei settimane, un rilascio “lascia la stazione”, ma deve ancora intraprendere un viaggio attraverso il canale beta prima di arrivare come rilascio stable.

Rust viene rilasciato ogni sei settimane, come un orologio. Se conosci la data di un rilascio di Rust, puoi conoscere la data del successivo: è sei settimane dopo. Un aspetto positivo dell’avere rilasci programmati ogni sei settimane è che il prossimo treno sta arrivando presto. Se una funzionalità capita di perdere un particolare rilascio, non c’è bisogno di preoccuparsi: un altro sta arrivando in poco tempo! Questo aiuta a ridurre la pressione per introdurre funzionalità forse non rifinite vicino alla scadenza del rilascio.

Grazie a questo processo, puoi sempre controllare la prossima build di Rust e verificare tu stesso che è facile aggiornare: se un rilascio beta non funziona come previsto, puoi segnalarlo al team e farlo correggere prima che avvenga il prossimo rilascio stable! Le rotture in un rilascio beta sono relativamente rare, ma `rustc` è ancora un software, e i bug esistono.

### Tempo di manutenzione {#maintenance-time}

Il progetto Rust supporta la versione stable più recente. Quando viene rilasciata una nuova versione stable, la vecchia versione raggiunge la fine del suo ciclo di vita (EOL). Ciò significa che ogni versione è supportata per sei settimane.

### Funzionalità instabili {#unstable-features}

C’è un’altra insidia con questo modello di rilascio: le funzionalità instabili. Rust usa una tecnica chiamata “feature flag” per determinare quali funzionalità sono abilitate in un dato rilascio. Se una nuova funzionalità è in fase di sviluppo attivo, arriva nel ramo principale e quindi in nightly, ma dietro un _feature flag_. Se tu, come utente, desideri provare la funzionalità in corso d’opera, puoi farlo, ma devi usare una release nightly di Rust e annotare il tuo codice sorgente con il flag appropriato per optare.

Se stai usando una release beta o stable di Rust, non puoi usare alcun feature flag. Questa è la chiave che ci permette di ottenere un uso pratico delle nuove funzionalità prima di dichiararle stabili per sempre. Coloro che desiderano optare per la frontiera più avanzata possono farlo, e coloro che vogliono un’esperienza solida possono restare su stable e sapere che il loro codice non si romperà. Stabilità senza stagnazione.

Questo libro contiene solo informazioni sulle funzionalità stable, poiché le funzionalità in corso d’opera stanno ancora cambiando, e sicuramente saranno diverse tra quando questo libro è stato scritto e quando verranno abilitate nelle build stable. Puoi trovare la documentazione per le funzionalità solo-nightly online.

### Rustup e il ruolo di Rust Nightly {#rustup-and-the-role-of-rust-nightly}

Rustup rende facile passare tra i diversi canali di rilascio di Rust, a livello globale o per progetto. Per impostazione predefinita, avrai Rust stable installato. Per installare nightly, ad esempio:

```console
$ rustup toolchain install nightly
```

Puoi anche vedere tutti i _toolchain_ (rilasci di Rust e componenti associati) che hai installati con `rustup`. Ecco un esempio su un computer Windows di uno degli autori:

```powershell
> rustup toolchain list
stable-x86_64-pc-windows-msvc (default)
beta-x86_64-pc-windows-msvc
nightly-x86_64-pc-windows-msvc
```

Come puoi vedere, il toolchain stable è quello predefinito. La maggior parte degli utenti di Rust usa stable la maggior parte del tempo. Potresti voler usare stable la maggior parte del tempo, ma usare nightly in un progetto specifico, perché ti interessa una funzionalità all’avanguardia. Per farlo, puoi usare `rustup override` nella directory di quel progetto per impostare il toolchain nightly come quello che `rustup` dovrebbe usare quando sei in quella directory:

```console
$ cd ~/projects/needs-nightly
$ rustup override set nightly
```

Ora, ogni volta che chiami `rustc` o `cargo` dentro _~/projects/needs-nightly_, `rustup` si assicurerà che stai usando Rust nightly, piuttosto che il tuo default di Rust stable. Questo torna utile quando hai molti progetti Rust!

### Il processo RFC e i team {#the-rfc-process-and-teams}

Come fai a venire a conoscenza di queste nuove funzionalità? Il modello di sviluppo di Rust segue un _processo Request For Comments (RFC)_. Se desideri un miglioramento in Rust, puoi scrivere una proposta, chiamata RFC.

Chiunque può scrivere RFC per migliorare Rust, e le proposte vengono revisionate e discusse dal team Rust, che è composto da molti sottotemi tematici. C’è un elenco completo dei team [sul sito web di Rust](https://www.rust-lang.org/governance), che include team per ogni area del progetto: progettazione del linguaggio, implementazione del compilatore, infrastruttura, documentazione e altro ancora. Il team appropriato legge la proposta e i commenti, scrive alcuni commenti propri e, alla fine, c’è un consenso per accettare o rifiutare la funzionalità.

Se la funzionalità viene accettata, viene aperta una issue nel repository di Rust, e qualcuno può implementarla. La persona che la implementa potrebbe molto probabilmente non essere la stessa persona che ha proposto la funzionalità in primo luogo! Quando l’implementazione è pronta, arriva nel ramo principale dietro un feature gate, come abbiamo discusso nella sezione [“Funzionalità instabili”](#unstable-features)<!-- ignore -->.

Dopo un po’ di tempo, una volta che gli sviluppatori Rust che usano le release nightly hanno potuto provare la nuova funzionalità, i membri del team discuteranno la funzionalità, come ha funzionato in nightly, e decideranno se dovrebbe entrare in Rust stable o meno. Se la decisione è di procedere, il feature gate viene rimosso, e la funzionalità è ora considerata stabile! Sale sui treni verso un nuovo rilascio stable di Rust.
