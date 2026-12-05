# Compromessi di progettazione {#design-trade-offs}

Questa sezione riguarda i **compromessi di progettazione** in Rust. Per essere un ingegnere Rust efficace, non basta sapere come funziona Rust. Devi decidere quali tra i molti strumenti di Rust siano appropriati per un dato compito. In questa sezione, ti proporremo una serie di quiz sulla tua comprensione dei compromessi di progettazione in Rust. Dopo ogni quiz, spiegheremo in dettaglio la nostra motivazione per ogni domanda.

Ecco un esempio di come apparirà una domanda. Inizierà descrivendo un caso di studio software con uno spazio di progetti:

> **Contesto:** Stai progettando un'applicazione con una configurazione globale, ad esempio contenente flag da riga di comando.
>
> **Funzionalità:** L'applicazione deve passare riferimenti immutabili a questa configurazione in tutta l'applicazione.
>
> **Progetti:** Di seguito sono riportati diversi progetti proposti per implementare la funzionalità.
>
> ```rust,ignore
> use std::rc::Rc;
> use std::sync::Arc;
>
> struct Config { 
>     flags: Flags,
>     // .. more fields ..
> }
> 
> // Option 1: use a reference
> struct ConfigRef<'a>(&'a Config);
> 
> // Option 2: use a reference-counted pointer
> struct ConfigRef(Rc<Config>);
> 
> // Option 3: use an atomic reference-counted pointer
> struct ConfigRef(Arc<Config>);
> ```

Dato solo il contesto e la funzionalità chiave, tutti e tre i progetti sono potenziali candidati.
Abbiamo bisogno di più informazioni sugli obiettivi del sistema per decidere quali abbiano più senso.
Pertanto, forniamo un nuovo requisito:

> Seleziona ogni opzione di progetto che soddisfa il seguente requisito:
>
> **Requisito:** Il riferimento alla configurazione deve essere condivisibile tra più thread.
>
> **Risposta:**
>
> <input type="checkbox" checked disabled> Opzione 1 <br>
> <input type="checkbox" disabled> Opzione 2 <br>
> <input type="checkbox" checked disabled> Opzione 3 <br>

In termini formali, questo significa che `ConfigRef` implementa [`Send`] e [`Sync`]. 
Assumendo che `Config: Send + Sync`, sia `&Config` che `Arc<Config>` soddisfano questo requisito,
ma [`Rc`] no (perché i puntatori a conteggio di riferimenti non atomici non sono thread-safe). Quindi l'Opzione 2 non soddisfa il requisito, mentre l'Opzione 3 sì.

Potremmo anche essere tentati di concludere che l'Opzione 1 non soddisfa il requisito perché funzioni come [`thread::spawn`] richiedono che tutti i dati spostati in un thread possano contenere solo riferimenti con lifetime `'static`. Tuttavia, ciò non esclude l'Opzione 1 per due motivi:
1.  La `Config` potrebbe essere memorizzata come variabile statica globale (ad esempio, usando [`OnceLock`]), quindi si potrebbero costruire riferimenti `&'static Config`.
2. Non tutti i meccanismi di concorrenza richiedono lifetime `'static`, come ad esempio [`thread::scope`]. 

Pertanto, il requisito così come enunciato esclude solo i tipi non-[`Send`], e consideriamo le Opzioni 1 e 3 come le risposte corrette.

[`thread::spawn`]: https://doc.rust-lang.org/std/thread/fn.spawn.html
[`Send`]: https://doc.rust-lang.org/std/marker/trait.Send.html
[`Sync`]: https://doc.rust-lang.org/std/marker/trait.Sync.html
[`Rc`]: https://doc.rust-lang.org/std/rc/struct.Rc.html
[`OnceLock`]: https://doc.rust-lang.org/std/sync/struct.OnceLock.html
[`thread::scope`]: https://doc.rust-lang.org/std/thread/fn.scope.html

<hr>

Ora prova tu con le domande qui sotto! Ogni sezione contiene un quiz incentrato su un singolo scenario. Completa il quiz e assicurati di leggere il contesto della risposta dopo ogni quiz.
 <!-- These questions are both experimental and opinionated &mdash; please leave us feedback via the bug button 🐞 if you disagree with our answers. -->

Insieme a ogni quiz, abbiamo anche fornito link a crate Rust popolari che hanno ispirato il quiz.

## Riferimenti {#references}

*Ispirazione:* [Bevy assets], [Petgraph node indices], [Cargo units]

{{#quiz ../quizzes/ch17-05-design-challenge-references.toml}}


[Bevy assets]: https://docs.rs/bevy/0.11.2/bevy/asset/struct.Assets.html
[Petgraph node indices]: https://docs.rs/petgraph/0.6.4/petgraph/graph/struct.NodeIndex.html
[Cargo units]: https://docs.rs/cargo/0.73.1/cargo/core/compiler/struct.Unit.html

## Alberi di trait {#trait-trees}

*Ispirazione:* [Yew components], [Druid widgets]

{{#quiz ../quizzes/ch17-05-design-challenge-trait-trees.toml}}

[Yew components]: https://docs.rs/yew/0.20.0/yew/html/trait.Component.html
[Druid widgets]: https://docs.rs/druid/0.8.3/druid/trait.Widget.html

## Dispatch {#dispatch}

*Ispirazione:* [Bevy systems], [Diesel queries], [Axum handlers]

{{#quiz ../quizzes/ch17-05-design-challenge-dispatch.toml}}

[Bevy systems]: https://docs.rs/bevy_ecs/0.11.2/bevy_ecs/system/trait.IntoSystem.html
[Diesel queries]: https://docs.diesel.rs/2.1.x/diesel/query_dsl/trait.BelongingToDsl.html
[Axum handlers]: https://docs.rs/axum/0.6.20/axum/handler/trait.Handler.html

## Intermediari {#intermediates}

*Ispirazione:* [Serde] e [miniserde]

{{#quiz ../quizzes/ch17-05-design-challenge-intermediates.toml}}

[Serde]: https://docs.rs/serde/1.0.188/serde/trait.Serialize.html
[miniserde]: https://docs.rs/miniserde/0.1.34/miniserde/trait.Serialize.html
