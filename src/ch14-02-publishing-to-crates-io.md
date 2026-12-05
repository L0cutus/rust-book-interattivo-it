## Pubblicare una crate su Crates.io {#publishing-a-crate-to-cratesio}

Abbiamo usato pacchetti da [crates.io](https://crates.io/)<!-- ignore --> come dipendenze del nostro progetto, ma puoi anche condividere il tuo codice con altre persone pubblicando i tuoi pacchetti. Il registro delle crate su [crates.io](https://crates.io/)<!-- ignore --> distribuisce il codice sorgente dei tuoi pacchetti, quindi ospita principalmente codice open source.

Rust e Cargo offrono funzionalità che rendono i tuoi pacchetti pubblicati più facili da trovare e usare. Discuteremo alcune di queste funzionalità e poi spiegheremo come pubblicare un pacchetto.

### Creare commenti di documentazione utili {#making-useful-documentation-comments}

Documentare accuratamente i tuoi pacchetti aiuterà gli altri utenti a sapere come e quando usarli, quindi vale la pena investire tempo nella scrittura della documentazione. Nel Capitolo 3, abbiamo discusso come commentare il codice Rust usando due barre, `//`. Rust ha anche un tipo particolare di commento per la documentazione, noto convenientemente come _commento di documentazione_, che genererà documentazione HTML. L'HTML mostra il contenuto dei commenti di documentazione per gli elementi dell'API pubblica destinati ai programmatori interessati a sapere come _usare_ la tua crate, piuttosto che come la tua crate è _implementata_.

I commenti di documentazione usano tre barre, `///`, invece di due e supportano la notazione Markdown per formattare il testo. Posiziona i commenti di documentazione appena prima dell'elemento che stanno documentando. La Listing 14-1 mostra i commenti di documentazione per una funzione `add_one` in una crate chiamata `my_crate`.

<Listing number="14-1" file-name="src/lib.rs" caption="Un commento di documentazione per una funzione">

```rust,ignore
{{#rustdoc_include ../listings/ch14-more-about-cargo/listing-14-01/src/lib.rs}}
```

</Listing>

Qui, diamo una descrizione di ciò che fa la funzione `add_one`, iniziamo una sezione con l'intestazione `Examples` e poi forniamo codice che dimostra come usare la funzione `add_one`. Possiamo generare la documentazione HTML da questo commento di documentazione eseguendo `cargo doc`. Questo comando esegue lo strumento `rustdoc` distribuito con Rust e mette la documentazione HTML generata nella directory _target/doc_.

Per comodità, eseguire `cargo doc --open` costruirà l'HTML per la documentazione della tua crate attuale (così come la documentazione per tutte le dipendenze della tua crate) e aprirà il risultato in un browser web. Naviga fino alla funzione `add_one` e vedrai come il testo nei commenti di documentazione viene renderizzato, come mostrato nella Figura 14-1.

<img alt="Documentazione HTML renderizzata per la funzione `add_one` di `my_crate`" src="img/trpl14-01.png" class="center" />

<span class="caption">Figura 14-1: La documentazione HTML per la funzione `add_one`</span>

#### Sezioni comunemente usate {#commonly-used-sections}

Abbiamo usato l'intestazione Markdown `# Examples` nella Listing 14-1 per creare una sezione nell'HTML con il titolo "Examples". Ecco alcune altre sezioni che gli autori delle crate usano comunemente nella loro documentazione:

- **Panics**: Questi sono gli scenari in cui la funzione documentata potrebbe andare in panic. I chiamanti della funzione che non vogliono che i loro programmi vadano in panic dovrebbero assicurarsi di non chiamare la funzione in queste situazioni.
- **Errors**: Se la funzione restituisce un `Result`, descrivere i tipi di errori che potrebbero verificarsi e quali condizioni potrebbero causare il ritorno di quegli errori può essere utile per i chiamanti, così che possano scrivere codice per gestire i diversi tipi di errori in modi diversi.
- **Safety**: Se la funzione è `unsafe` da chiamare (discutiamo l'unsafe nel Capitolo 20), dovrebbe esserci una sezione che spiega perché la funzione è unsafe e che copre gli invarianti che la funzione si aspetta che i chiamanti rispettino.

La maggior parte dei commenti di documentazione non ha bisogno di tutte queste sezioni, ma questa è una buona checklist per ricordarti gli aspetti del tuo codice di cui gli utenti saranno interessati a sapere.

#### Commenti di documentazione come test {#documentation-comments-as-tests}

Aggiungere blocchi di codice di esempio nei tuoi commenti di documentazione può aiutare a dimostrare come usare la tua libreria e ha un bonus aggiuntivo: eseguire `cargo test` eseguirà gli esempi di codice nella tua documentazione come test! Niente è meglio di una documentazione con esempi. Ma niente è peggio di esempi che non funzionano perché il codice è cambiato da quando la documentazione è stata scritta. Se eseguiamo `cargo test` con la documentazione per la funzione `add_one` dalla Listing 14-1, vedremo una sezione nei risultati dei test che assomiglia a questa:

<!-- manual-regeneration
cd listings/ch14-more-about-cargo/listing-14-01/
cargo test
copy just the doc-tests section below
-->

```text
   Doc-tests my_crate

running 1 test
test src/lib.rs - add_one (line 5) ... ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.27s
```

Ora, se modifichiamo sia la funzione che l'esempio in modo che l'`assert_eq!` nell'esempio vada in panic, ed eseguiamo di nuovo `cargo test`, vedremo che i doc test rilevano che l'esempio e il codice non sono sincronizzati tra loro!

<!-- Old headings. Do not remove or links may break. -->

<a id="commenting-contained-items"></a>

#### Commenti per elementi contenuti {#contained-item-comments}

Lo stile del commento di documentazione `//!` aggiunge documentazione all'elemento che *contiene* i commenti piuttosto che agli elementi che *seguono* i commenti. Tipicamente usiamo questi commenti di documentazione all'interno del file radice della crate (_src/lib.rs_ per convenzione) o all'interno di un modulo per documentare la crate o il modulo nel suo insieme.

Per esempio, per aggiungere documentazione che descrive lo scopo della crate `my_crate` che contiene la funzione `add_one`, aggiungiamo commenti di documentazione che iniziano con `//!` all'inizio del file _src/lib.rs_, come mostrato nella Listing 14-2.

<Listing number="14-2" file-name="src/lib.rs" caption="La documentazione per la crate `my_crate` nel suo insieme">

```rust,ignore
{{#rustdoc_include ../listings/ch14-more-about-cargo/listing-14-02/src/lib.rs:here}}
```

</Listing>

Nota che non c'è codice dopo l'ultima riga che inizia con `//!`. Poiché abbiamo iniziato i commenti con `//!` invece di `///`, stiamo documentando l'elemento che contiene questo commento piuttosto che un elemento che segue questo commento. In questo caso, quell'elemento è il file _src/lib.rs_, che è la radice della crate. Questi commenti descrivono l'intera crate.

Quando eseguiamo `cargo doc --open`, questi commenti verranno visualizzati nella pagina principale della documentazione per `my_crate` sopra l'elenco degli elementi pubblici nella crate, come mostrato nella Figura 14-2.

I commenti di documentazione all'interno degli elementi sono utili per descrivere crate e moduli in particolare. Usali per spiegare lo scopo generale del contenitore per aiutare i tuoi utenti a capire l'organizzazione della crate.

<img alt="Documentazione HTML renderizzata con un commento per la crate nel suo insieme" src="img/trpl14-02.png" class="center" />

<span class="caption">Figura 14-2: La documentazione renderizzata per `my_crate`, incluso il commento che descrive la crate nel suo insieme</span>

{{#quiz ../quizzes/ch14-02-publishing-to-crates-io-sec1.toml}}

<!-- Old headings. Do not remove or links may break. -->

<a id="exporting-a-convenient-public-api-with-pub-use"></a>

### Esportare un'API pubblica conveniente {#exporting-a-convenient-public-api}

La struttura della tua API pubblica è una considerazione importante quando pubblichi una crate. Le persone che usano la tua crate hanno meno familiarità con la struttura rispetto a te e potrebbero avere difficoltà a trovare i pezzi che vogliono usare se la tua crate ha una gerarchia di moduli ampia.

Nel Capitolo 7, abbiamo trattato come rendere pubblici gli elementi usando la parola chiave `pub`, e come portare gli elementi in un ambito (scope) con la parola chiave `use`. Tuttavia, la struttura che ha senso per te mentre sviluppi una crate potrebbe non essere molto conveniente per i tuoi utenti. Potresti voler organizzare le tue struct in una gerarchia contenente più livelli, ma poi le persone che vogliono usare un tipo che hai definito in profondità nella gerarchia potrebbero avere difficoltà a scoprire che quel tipo esiste. Potrebbero anche essere infastidite dal dover inserire `use my_crate::some_module::another_module::UsefulType;` piuttosto che `use my_crate::UsefulType;`.

La buona notizia è che se la struttura _non_ è comoda da usare da un'altra libreria, non devi riorganizzare la tua organizzazione interna: invece, puoi riesportare gli elementi per creare una struttura pubblica diversa dalla tua struttura privata usando `pub use`. La *riesportazione* prende un elemento pubblico in una posizione e lo rende pubblico in un'altra posizione, come se fosse definito nell'altra posizione invece.

Per esempio, supponiamo di aver creato una libreria chiamata `art` per modellare concetti artistici. All'interno di questa libreria ci sono due moduli: un modulo `kinds` contenente due enum chiamate `PrimaryColor` e `SecondaryColor` e un modulo `utils` contenente una funzione chiamata `mix`, come mostrato nella Listing 14-3.

<Listing number="14-3" file-name="src/lib.rs" caption="Una libreria `art` con elementi organizzati nei moduli `kinds` e `utils`">

```rust,noplayground,test_harness
{{#rustdoc_include ../listings/ch14-more-about-cargo/listing-14-03/src/lib.rs:here}}
```

</Listing>

La Figura 14-3 mostra come apparirebbe la pagina principale della documentazione per questa crate generata da `cargo doc`.

<img alt="Documentazione renderizzata per la crate `art` che elenca i moduli `kinds` e `utils`" src="img/trpl14-03.png" class="center" />

<span class="caption">Figura 14-3: La pagina principale della documentazione per `art` che elenca i moduli `kinds` e `utils`</span>

Nota che i tipi `PrimaryColor` e `SecondaryColor` non sono elencati nella pagina principale, né lo è la funzione `mix`. Dobbiamo cliccare su `kinds` e `utils` per vederli.

Un'altra crate che dipende da questa libreria avrebbe bisogno di istruzioni `use` che portino gli elementi da `art` nell'ambito, specificando la struttura del modulo attualmente definita. La Listing 14-4 mostra un esempio di una crate che usa gli elementi `PrimaryColor` e `mix` dalla crate `art`.

<Listing number="14-4" file-name="src/main.rs" caption="Una crate che usa gli elementi della crate `art` con la sua struttura interna esportata">

```rust,ignore
{{#rustdoc_include ../listings/ch14-more-about-cargo/listing-14-04/src/main.rs}}
```

</Listing>

L'autore del codice nella Listing 14-4, che usa la crate `art`, ha dovuto capire che `PrimaryColor` è nel modulo `kinds` e `mix` è nel modulo `utils`. La struttura dei moduli della crate `art` è più rilevante per gli sviluppatori che lavorano sulla crate `art` che per quelli che la usano. La struttura interna non contiene alcuna informazione utile per qualcuno che cerca di capire come usare la crate `art`, ma piuttosto causa confusione perché gli sviluppatori che la usano devono capire dove guardare, e devono specificare i nomi dei moduli nelle istruzioni `use`.

Per rimuovere l'organizzazione interna dall'API pubblica, possiamo modificare il codice della crate `art` nella Listing 14-3 per aggiungere istruzioni `pub use` per riesportare gli elementi al livello superiore, come mostrato nella Listing 14-5.

<Listing number="14-5" file-name="src/lib.rs" caption="Aggiungere istruzioni `pub use` per riesportare gli elementi">

```rust,ignore
{{#rustdoc_include ../listings/ch14-more-about-cargo/listing-14-05/src/lib.rs:here}}
```

</Listing>

La documentazione dell'API che `cargo doc` genera per questa crate ora elencherà e collegherà le riesportazioni nella pagina principale, come mostrato nella Figura 14-4, rendendo i tipi `PrimaryColor` e `SecondaryColor` e la funzione `mix` più facili da trovare.

<img alt="Documentazione renderizzata per la crate `art` con le riesportazioni nella pagina principale" src="img/trpl14-04.png" class="center" />

<span class="caption">Figura 14-4: La pagina principale della documentazione per `art` che elenca le riesportazioni</span>

Gli utenti della crate `art` possono ancora vedere e usare la struttura interna dalla Listing 14-3 come dimostrato nella Listing 14-4, oppure possono usare la struttura più conveniente nella Listing 14-5, come mostrato nella Listing 14-6.

<Listing number="14-6" file-name="src/main.rs" caption="Un programma che usa gli elementi riesportati dalla crate `art`">

```rust,ignore
{{#rustdoc_include ../listings/ch14-more-about-cargo/listing-14-06/src/main.rs:here}}
```

</Listing>

Nei casi in cui ci sono molti moduli annidati, riesportare i tipi al livello superiore con `pub use` può fare una differenza significativa nell'esperienza delle persone che usano la crate. Un altro uso comune di `pub use` è riesportare le definizioni di una dipendenza nella crate attuale per rendere le definizioni di quella crate parte dell'API pubblica della tua crate.

Creare una struttura di API pubblica utile è più un'arte che una scienza, e puoi iterare per trovare l'API che funziona meglio per i tuoi utenti. Scegliere `pub use` ti dà flessibilità su come strutturi la tua crate internamente e disaccoppia quella struttura interna da ciò che presenti ai tuoi utenti. Guarda un po' di codice delle crate che hai installato per vedere se la loro struttura interna differisce dalla loro API pubblica.

### Configurare un account su Crates.io {#setting-up-a-cratesio-account}

Prima di poter pubblicare qualsiasi crate, devi creare un account su [crates.io](https://crates.io/)<!-- ignore --> e ottenere un token API. Per farlo, visita la pagina principale su [crates.io](https://crates.io/)<!-- ignore --> e accedi tramite un account GitHub. (L'account GitHub è attualmente un requisito, ma il sito potrebbe supportare altri modi di creare un account in futuro.) Una volta effettuato l'accesso, visita le impostazioni del tuo account su [https://crates.io/me/](https://crates.io/me/)<!-- ignore --> e recupera la tua chiave API. Poi, esegui il comando `cargo login` e incolla la tua chiave API quando richiesto, così:

```console
$ cargo login
abcdefghijklmnopqrstuvwxyz012345
```

Questo comando informerà Cargo del tuo token API e lo memorizzerà localmente in _~/.cargo/credentials.toml_. Nota che questo token è un segreto: non condividerlo con nessun altro. Se lo condividi con qualcuno per qualsiasi motivo, dovresti revocarlo e generare un nuovo token su [crates.io](https://crates.io/)<!-- ignore -->.

### Aggiungere metadati a una nuova crate {#adding-metadata-to-a-new-crate}

Supponiamo di avere una crate che vuoi pubblicare. Prima di pubblicare, dovrai aggiungere alcuni metadati nella sezione `[package]` del file _Cargo.toml_ della crate.

La tua crate avrà bisogno di un nome univoco. Mentre lavori su una crate localmente, puoi chiamare la crate come preferisci. Tuttavia, i nomi delle crate su [crates.io](https://crates.io/)<!-- ignore --> sono assegnati su base first-come, first-served. Una volta che un nome di crate è stato preso, nessun altro può pubblicare una crate con quel nome. Prima di tentare di pubblicare una crate, cerca il nome che vuoi usare. Se il nome è stato usato, dovrai trovare un altro nome e modificare il campo `name` nel file _Cargo.toml_ sotto la sezione `[package]` per usare il nuovo nome per la pubblicazione, così:

<span class="filename">Nome file: Cargo.toml</span>

```toml
[package]
name = "guessing_game"
```

Anche se hai scelto un nome univoco, quando esegui `cargo publish` per pubblicare la crate a questo punto, riceverai un avvertimento e poi un errore:

<!-- manual-regeneration
Create a new package with an unregistered name, making no further modifications
  to the generated package, so it is missing the description and license fields.
cargo publish
copy just the relevant lines below
-->

```console
$ cargo publish
    Updating crates.io index
warning: manifest has no description, license, license-file, documentation, homepage or repository.
See https://doc.rust-lang.org/cargo/reference/manifest.html#package-metadata for more info.
--snip--
error: failed to publish to registry at https://crates.io

Caused by:
  the remote server responded with an error (status 400 Bad Request): missing or empty metadata fields: description, license. Please see https://doc.rust-lang.org/cargo/reference/manifest.html for more information on configuring these fields
```

Questo risulta in un errore perché ti mancano alcune informazioni cruciali: una descrizione e una licenza sono richieste affinché le persone sappiano cosa fa la tua crate e a quali condizioni possono usarla. In _Cargo.toml_, aggiungi una descrizione che sia solo una o due frasi, perché apparirà con la tua crate nei risultati di ricerca. Per il campo `license`, devi dare un _valore identificatore di licenza_. Il [Linux Foundation’s Software Package Data Exchange (SPDX)][spdx] elenca gli identificatori che puoi usare per questo valore. Per esempio, per specificare che hai licenziato la tua crate usando la Licenza MIT, aggiungi l'identificatore `MIT`:

<span class="filename">Nome file: Cargo.toml</span>

```toml
[package]
name = "guessing_game"
license = "MIT"
```

Se vuoi usare una licenza che non appare nella SPDX, devi mettere il testo di quella licenza in un file, includere il file nel tuo progetto, e poi usare `license-file` per specificare il nome di quel file invece di usare la chiave `license`.

Le indicazioni su quale licenza sia appropriata per il tuo progetto sono oltre l'ambito di questo libro. Molte persone nella comunità Rust licenziano i loro progetti nello stesso modo in cui Rust usa una doppia licenza di `MIT OR Apache-2.0`. Questa pratica dimostra che puoi anche specificare più identificatori di licenza separati da `OR` per avere più licenze per il tuo progetto.

Con un nome univoco, la versione, la tua descrizione e una licenza aggiunti, il file _Cargo.toml_ per un progetto pronto per la pubblicazione potrebbe assomigliare a questo:

<span class="filename">Nome file: Cargo.toml</span>

```toml
[package]
name = "guessing_game"
version = "0.1.0"
edition = "2024"
description = "A fun game where you guess what number the computer has chosen."
license = "MIT OR Apache-2.0"

[dependencies]
```

[La documentazione di Cargo](https://doc.rust-lang.org/cargo/) descrive altri metadati che puoi specificare per garantire che altri possano scoprire e usare la tua crate più facilmente.

### Pubblicare su Crates.io {#publishing-to-cratesio}

Ora che hai creato un account, salvato il tuo token API, scelto un nome per la tua crate e specificato i metadati richiesti, sei pronto per pubblicare! Pubblicare una crate carica una versione specifica su [crates.io](https://crates.io/)<!-- ignore --> per l'uso da parte di altri.

Fai attenzione, perché una pubblicazione è _permanente_. La versione non può mai essere sovrascritta, e il codice non può essere cancellato tranne in certe circostanze. Un obiettivo principale di Crates.io è agire come un archivio permanente di codice affinché le build di tutti i progetti che dipendono dalle crate da [crates.io](https://crates.io/)<!-- ignore --> continuino a funzionare. Permettere la cancellazione delle versioni renderebbe impossibile raggiungere quell'obiettivo. Tuttavia, non c'è limite al numero di versioni di crate che puoi pubblicare.

Esegui di nuovo il comando `cargo publish`. Dovrebbe avere successo ora:

<!-- manual-regeneration
go to some valid crate, publish a new version
cargo publish
copy just the relevant lines below
-->

```console
$ cargo publish
    Updating crates.io index
   Packaging guessing_game v0.1.0 (file:///projects/guessing_game)
    Packaged 6 files, 1.2KiB (895.0B compressed)
   Verifying guessing_game v0.1.0 (file:///projects/guessing_game)
   Compiling guessing_game v0.1.0
(file:///projects/guessing_game/target/package/guessing_game-0.1.0)
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.19s
   Uploading guessing_game v0.1.0 (file:///projects/guessing_game)
    Uploaded guessing_game v0.1.0 to registry `crates-io`
note: waiting for `guessing_game v0.1.0` to be available at registry
`crates-io`.
You may press ctrl-c to skip waiting; the crate should be available shortly.
   Published guessing_game v0.1.0 at registry `crates-io`
```

Congratulazioni! Ora hai condiviso il tuo codice con la comunità Rust, e chiunque può facilmente aggiungere la tua crate come dipendenza del loro progetto.

### Pubblicare una nuova versione di una crate esistente {#publishing-a-new-version-of-an-existing-crate}

Quando hai apportato modifiche alla tua crate e sei pronto per rilasciare una nuova versione, cambi il valore `version` specificato nel tuo file _Cargo.toml_ e ripubblichi. Usa le [regole di Versionamento Semantico][semver] per decidere quale sia un appropriato numero di versione successivo, basato sui tipi di modifiche che hai apportato. Poi, esegui `cargo publish` per caricare la nuova versione.

<!-- Old headings. Do not remove or links may break. -->

<a id="removing-versions-from-cratesio-with-cargo-yank"></a>
<a id="deprecating-versions-from-cratesio-with-cargo-yank"></a>

### Deprecare versioni da Crates.io {#deprecating-versions-from-cratesio}

Sebbene tu non possa rimuovere versioni precedenti di una crate, puoi impedire a qualsiasi progetto futuro di aggiungerle come nuova dipendenza. Questo è utile quando una versione di una crate è rotta per una ragione o per l'altra. In tali situazioni, Cargo supporta lo yanking di una versione di crate.

Lo _yanking_ di una versione impedisce a nuovi progetti di dipendere da quella versione mentre permette a tutti i progetti esistenti che dipendono da essa di continuare. Essenzialmente, uno yank significa che tutti i progetti con un _Cargo.lock_ non si romperanno, e qualsiasi futuro file _Cargo.lock_ generato non userà la versione yanked.

Per yankare una versione di una crate, nella directory della crate che hai precedentemente pubblicato, esegui `cargo yank` e specifica quale versione vuoi yankare. Per esempio, se abbiamo pubblicato una crate chiamata `guessing_game` versione 1.0.1 e vogliamo yankarla, allora eseguiremmo il seguente nella directory del progetto per `guessing_game`:

<!-- manual-regeneration:
cargo yank carol-test --version 2.1.0
cargo yank carol-test --version 2.1.0 --undo
-->

```console
$ cargo yank --vers 1.0.1
    Updating crates.io index
        Yank guessing_game@1.0.1
```

Aggiungendo `--undo` al comando, puoi anche annullare uno yank e permettere ai progetti di iniziare a dipendere di nuovo da una versione:

```console
$ cargo yank --vers 1.0.1 --undo
    Updating crates.io index
      Unyank guessing_game@1.0.1
```

Uno yank _non_ cancella alcun codice. Non può, per esempio, cancellare segreti caricati accidentalmente. Se ciò accade, devi reimpostare quei segreti immediatamente.

{{#quiz ../quizzes/ch14-02-publishing-to-crates-io-sec2.toml}}

[spdx]: https://spdx.org/licenses/
[semver]: https://semver.org/
