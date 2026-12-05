## Personalizzare le build con i profili di rilascio {#customizing-builds-with-release-profiles}

In Rust, i _profili di rilascio_ sono profili predefiniti e personalizzabili con configurazioni diverse che consentono a un programmatore di avere un maggiore controllo su varie opzioni per la compilazione del codice. Ogni profilo è configurato indipendentemente dagli altri.

Cargo ha due profili principali: il profilo `dev` che Cargo utilizza quando esegui `cargo build`, e il profilo `release` che Cargo utilizza quando esegui `cargo build --release`. Il profilo `dev` è definito con buoni valori predefiniti per lo sviluppo, mentre il profilo `release` ha buoni valori predefiniti per le build di rilascio.

Questi nomi di profilo potrebbero esserti familiari dall'output delle tue build:

<!-- manual-regeneration
anywhere, run:
cargo build
cargo build --release
and ensure output below is accurate
-->

```console
$ cargo build
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.00s
$ cargo build --release
    Finished `release` profile [optimized] target(s) in 0.32s
```

`dev` e `release` sono questi diversi profili utilizzati dal compilatore.

Cargo ha impostazioni predefinite per ciascuno dei profili che si applicano quando non hai aggiunto esplicitamente alcuna sezione `[profile.*]` nel file _Cargo.toml_ del progetto. Aggiungendo sezioni `[profile.*]` per qualsiasi profilo che desideri personalizzare, sovrascrivi un sottoinsieme delle impostazioni predefinite. Ad esempio, ecco i valori predefiniti per l'impostazione `opt-level` per i profili `dev` e `release`:

<span class="filename">Filename: Cargo.toml</span>

```toml
[profile.dev]
opt-level = 0

[profile.release]
opt-level = 3
```

L'impostazione `opt-level` controlla il numero di ottimizzazioni che Rust applicherà al tuo codice, con un intervallo da 0 a 3. Applicare più ottimizzazioni estende i tempi di compilazione, quindi se sei in fase di sviluppo e compili spesso il tuo codice, vorrai meno ottimizzazioni per compilare più velocemente, anche se il codice risultante verrà eseguito più lentamente. Il valore predefinito di `opt-level` per `dev` è quindi `0`. Quando sei pronto per rilasciare il tuo codice, è meglio dedicare più tempo alla compilazione. Compilerai in modalità release solo una volta, ma eseguirai il programma compilato molte volte, quindi la modalità release scambia tempi di compilazione più lunghi con codice che viene eseguito più velocemente. Ecco perché il valore predefinito di `opt-level` per il profilo `release` è `3`.

Puoi sovrascrivere un'impostazione predefinita aggiungendo un valore diverso per essa in _Cargo.toml_. Ad esempio, se vogliamo usare il livello di ottimizzazione 1 nel profilo di sviluppo, possiamo aggiungere queste due righe al file _Cargo.toml_ del nostro progetto:

<span class="filename">Filename: Cargo.toml</span>

```toml
[profile.dev]
opt-level = 1
```

Questo codice sovrascrive l'impostazione predefinita di `0`. Ora, quando eseguiamo `cargo build`, Cargo utilizzerà i valori predefiniti per il profilo `dev` più la nostra personalizzazione per `opt-level`. Poiché abbiamo impostato `opt-level` su `1`, Cargo applicherà più ottimizzazioni rispetto al predefinito, ma non tante quante in una build di rilascio.

Per l'elenco completo delle opzioni di configurazione e dei valori predefiniti per ciascun profilo, consulta la [documentazione di Cargo](https://doc.rust-lang.org/cargo/reference/profiles.html).

{{#quiz ../quizzes/ch14-01-release-profiles.toml}}
