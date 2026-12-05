## Futures e la sintassi Async {#futures-and-the-async-syntax}

Gli elementi chiave della programmazione asincrona in Rust sono i _futures_ e le parole chiave `async` e `await` di Rust.

Un _future_ è un valore che potrebbe non essere pronto ora, ma che diventerà pronto in un certo punto del futuro. (Questo stesso concetto appare in molti linguaggi, a volte con altri nomi come _task_ o _promise_.) Rust fornisce un trait `Future` come blocco di costruzione in modo che diverse operazioni asincrone possano essere implementate con diverse strutture dati ma con un'interfaccia comune. In Rust, i futures sono tipi che implementano il trait `Future`. Ogni future contiene le proprie informazioni sui progressi compiuti e su cosa significhi "pronto".

Puoi applicare la parola chiave `async` a blocchi e funzioni per specificare che possono essere interrotti e ripresi. All'interno di un blocco async o di una funzione async, puoi usare la parola chiave `await` per _attendere un future_ (ovvero, aspettare che diventi pronto). Qualsiasi punto in cui attendi un future all'interno di un blocco o di una funzione async è un potenziale punto in cui quel blocco o quella funzione può mettersi in pausa e riprendere. Il processo di verifica con un future per vedere se il suo valore è già disponibile è chiamato _polling_.

Alcuni altri linguaggi, come C# e JavaScript, usano anche le parole chiave `async` e `await` per la programmazione asincrona. Se hai familiarità con quei linguaggi, potresti notare alcune differenze significative nel modo in cui Rust gestisce la sintassi. C'è un buon motivo, come vedremo!

Quando scriviamo Rust asincrono, usiamo le parole chiave `async` e `await` la maggior parte delle volte. Rust le compila in codice equivalente usando il trait `Future`, proprio come compila i cicli `for` in codice equivalente usando il trait `Iterator`. Tuttavia, poiché Rust fornisce il trait `Future`, puoi anche implementarlo per i tuoi tipi di dati quando ne hai bisogno. Molte delle funzioni che vedremo in questo capitolo restituiscono tipi con le proprie implementazioni di `Future`. Torneremo alla definizione del trait alla fine del capitolo e approfondiremo come funziona, ma questo è un livello di dettaglio sufficiente per andare avanti.

Tutto ciò potrebbe sembrare un po' astratto, quindi scriviamo il nostro primo programma asincrono: un piccolo web scraper. Passeremo due URL dalla riga di comando, li recupereremo contemporaneamente e restituirò il risultato di quello che finisce per primo. Questo esempio avrà una buona quantità di nuova sintassi, ma non preoccuparti: spiegheremo tutto ciò che devi sapere man mano che procediamo.

## Il nostro primo programma asincrono {#our-first-async-program}

Per mantenere il focus di questo capitolo sull'apprendimento dell'asincrono piuttosto che sul destreggiarsi tra parti dell'ecosistema, abbiamo creato la crate `trpl` (`trpl` sta per "The Rust Programming Language"). Ri-esporta tutti i tipi, i trait e le funzioni di cui avrai bisogno, principalmente dalle crate [`futures`][futures-crate]<!-- ignore --> e [`tokio`][tokio]<!-- ignore -->. La crate `futures` è una sede ufficiale per la sperimentazione di Rust per il codice asincrono, ed è effettivamente dove il trait `Future` è stato originariamente progettato. Tokio è il runtime asincrono più utilizzato in Rust oggi, specialmente per le applicazioni web. Ci sono altri ottimi runtime là fuori, e potrebbero essere più adatti ai tuoi scopi. Usiamo la crate `tokio` sotto il cofano per `trpl` perché è ben testata e ampiamente utilizzata.

In alcuni casi, `trpl` rinomina o incapsula le API originali per mantenerti concentrato sui dettagli rilevanti per questo capitolo. Se vuoi capire cosa fa la crate, ti incoraggiamo a controllare [il suo codice sorgente][crate-source]. Potrai vedere da quale crate proviene ogni ri-esportazione, e abbiamo lasciato commenti estesi che spiegano cosa fa la crate.

Crea un nuovo progetto binario chiamato `hello-async` e aggiungi la crate `trpl` come dipendenza:

```console
$ cargo new hello-async
$ cd hello-async
$ cargo add trpl
```

Ora possiamo usare i vari pezzi forniti da `trpl` per scrivere il nostro primo programma asincrono. Costruiremo un piccolo strumento da riga di comando che recupera due pagine web, estrae l'elemento `<title>` da ciascuna e stampa il titolo della pagina che completa l'intero processo per prima.

### Definire la funzione page_title {#defining-the-page_title-function}

Iniziamo scrivendo una funzione che prende un URL di pagina come parametro, fa una richiesta ad esso e restituisce il testo dell'elemento `<title>` (vedi Listing 17-1).

<Listing number="17-1" file-name="src/main.rs" caption="Definire una funzione async per ottenere l'elemento title da una pagina HTML">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-01/src/main.rs:all}}
```

</Listing>

Prima di tutto, definiamo una funzione chiamata `page_title` e la contrassegniamo con la parola chiave `async`. Poi usiamo la funzione `trpl::get` per recuperare l'URL passato e aggiungiamo la parola chiave `await` per attendere la risposta. Per ottenere il testo della `response`, chiamiamo il suo metodo `text` e lo attendiamo di nuovo con la parola chiave `await`. Entrambi questi passaggi sono asincroni. Per la funzione `get`, dobbiamo aspettare che il server invii la prima parte della sua risposta, che includerà header HTTP, cookie e così via, e che può essere consegnata separatamente dal corpo della risposta. Specialmente se il corpo è molto grande, può volerci del tempo perché arrivi tutto. Poiché dobbiamo aspettare l'_intera_ risposta affinché arrivi, anche il metodo `text` è asincrono.

Dobbiamo attendere esplicitamente entrambi questi futures, perché i futures in Rust sono _pigri_ (lazy): non fanno nulla finché non glielo chiedi con la parola chiave `await`. (In effetti, Rust mostrerà un avvertimento del compilatore se non usi un future.) Questo potrebbe ricordarti la discussione sugli iteratori nella sezione ["Elaborare una serie di elementi con gli iteratori"][iterators-lazy]<!-- ignore --> del Capitolo 13. Gli iteratori non fanno nulla a meno che tu non chiami il loro metodo `next`—direttamente o usando cicli `for` o metodi come `map` che usano `next` sotto il cofano. Allo stesso modo, i futures non fanno nulla a meno che tu non glielo chieda esplicitamente. Questa pigrizia permette a Rust di evitare di eseguire codice asincrono finché non è effettivamente necessario.

> Nota: Questo è diverso dal comportamento che abbiamo visto quando usavamo `thread::spawn` nella sezione ["Creare un nuovo thread con spawn"][thread-spawn]<!-- ignore --> del Capitolo 16, dove la closure che abbiamo passato a un altro thread ha iniziato a essere eseguita immediatamente. È anche diverso da come molti altri linguaggi affrontano l'asincrono. Ma è importante che Rust sia in grado di fornire le sue garanzie di prestazioni, proprio come accade con gli iteratori.

Una volta che abbiamo `response_text`, possiamo analizzarlo in un'istanza del tipo `Html` usando `Html::parse`. Invece di una stringa grezza, ora abbiamo un tipo di dati che possiamo usare per lavorare con l'HTML come una struttura dati più ricca. In particolare, possiamo usare il metodo `select_first` per trovare la prima istanza di un dato selettore CSS. Passando la stringa `"title"`, otterremo il primo elemento `<title>` nel documento, se ce n'è uno. Poiché potrebbe non esserci alcun elemento corrispondente, `select_first` restituisce un `Option<ElementRef>`. Infine, usiamo il metodo `Option::map`, che ci permette di lavorare con l'elemento nell'`Option` se è presente, e non fare nulla se non lo è. (Potremmo anche usare un'espressione `match` qui, ma `map` è più idiomatico.) Nel corpo della funzione che forniamo a `map`, chiamiamo `inner_html` sul `title` per ottenere il suo contenuto, che è una `String`. Quando tutto è detto e fatto, abbiamo un `Option<String>`.

Nota che la parola chiave `await` di Rust va _dopo_ l'espressione che stai attendendo, non prima. Cioè, è una parola chiave _postfissa_. Questo potrebbe differire da ciò a cui sei abituato se hai usato `async` in altri linguaggi, ma in Rust rende le catene di metodi molto più piacevoli con cui lavorare. Di conseguenza, potremmo cambiare il corpo di `page_title` per concatenare le chiamate alle funzioni `trpl::get` e `text` con `await` tra loro, come mostrato nel Listing 17-2.

<Listing number="17-2" file-name="src/main.rs" caption="Concatenare con la parola chiave `await`">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-02/src/main.rs:chaining}}
```

</Listing>

Con ciò, abbiamo scritto con successo la nostra prima funzione asincrona! Prima di aggiungere del codice in `main` per chiamarla, parliamo un po' di più di cosa abbiamo scritto e cosa significa.

Quando Rust vede un _blocco_ contrassegnato con la parola chiave `async`, lo compila in un tipo di dati unico e anonimo che implementa il trait `Future`. Quando Rust vede una _funzione_ contrassegnata con `async`, la compila in una funzione non-async il cui corpo è un blocco async. Il tipo di ritorno di una funzione async è il tipo del tipo di dati anonimo che il compilatore crea per quel blocco async.

Quindi, scrivere `async fn` è equivalente a scrivere una funzione che restituisce un _future_ del tipo di ritorno. Per il compilatore, una definizione di funzione come la `async fn page_title` nel Listing 17-1 è approssimativamente equivalente a una funzione non-async definita così:

```rust
# extern crate trpl; // required for mdbook test
use std::future::Future;
use trpl::Html;

fn page_title(url: &str) -> impl Future<Output = Option<String>> {
    async move {
        let text = trpl::get(url).await.text().await;
        Html::parse(&text)
            .select_first("title")
            .map(|title| title.inner_html())
    }
}
```

Analizziamo ogni parte della versione trasformata:

- Usa la sintassi `impl Trait` che abbiamo discusso nel Capitolo 10 nella sezione ["I trait come parametri"][impl-trait]<!-- ignore -->.
- Il valore restituito implementa il trait `Future` con un tipo associato `Output`. Nota che il tipo `Output` è `Option<String>`, che è lo stesso del tipo di ritorno originale della versione `async fn` di `page_title`.
- Tutto il codice chiamato nel corpo della funzione originale è racchiuso in un blocco `async move`. Ricorda che i blocchi sono espressioni. Questo intero blocco è l'espressione restituita dalla funzione.
- Questo blocco async produce un valore con il tipo `Option<String>`, come appena descritto. Quel valore corrisponde al tipo `Output` nel tipo di ritorno. È proprio come gli altri blocchi che hai visto.
- Il nuovo corpo della funzione è un blocco `async move` a causa di come usa il parametro `url`. (Parleremo molto di più di `async` versus `async move` più avanti nel capitolo.)

Ora possiamo chiamare `page_title` in `main`.

<!-- Old headings. Do not remove or links may break. -->

<a id ="determining-a-single-pages-title"></a>

### Eseguire una funzione asincrona con un runtime {#executing-an-async-function-with-a-runtime}

Per iniziare, otterremo il titolo per una singola pagina, mostrato nel Listing 17-3. Sfortunatamente, questo codice non compila ancora.

<Listing number="17-3" file-name="src/main.rs" caption="Chiamare la funzione `page_title` da `main` con un argomento fornito dall'utente">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch17-async-await/listing-17-03/src/main.rs:main}}
```

</Listing>

Seguiamo lo stesso schema che abbiamo usato per ottenere gli argomenti da riga di comando nella sezione ["Accettare argomenti da riga di comando"][cli-args]<!-- ignore --> del Capitolo 12. Poi passiamo l'argomento URL a `page_title` e attendiamo il risultato. Poiché il valore prodotto dal future è un `Option<String>`, usiamo un'espressione `match` per stampare messaggi diversi per tenere conto del fatto che la pagina avesse o meno un `<title>`.

L'unico posto in cui possiamo usare la parola chiave `await` è nelle funzioni o nei blocchi async, e Rust non ci permette di contrassegnare la funzione speciale `main` come `async`.

<!-- manual-regeneration
cd listings/ch17-async-await/listing-17-03
cargo build
copy just the compiler error
-->

```text
error[E0752]: `main` function is not allowed to be `async`
 --> src/main.rs:6:1
  |
6 | async fn main() {
  | ^^^^^^^^^^^^^^^ `main` function is not allowed to be `async`
```

La ragione per cui `main` non può essere contrassegnata come `async` è che il codice asincrono ha bisogno di un _runtime_: una crate Rust che gestisce i dettagli dell'esecuzione del codice asincrono. La funzione `main` di un programma può _inizializzare_ un runtime, ma non è un runtime _essa stessa_. (Vedremo di più sul perché questo è il caso tra poco.) Ogni programma Rust che esegue codice asincrono ha almeno un posto in cui imposta un runtime che esegue i futures.

La maggior parte dei linguaggi che supportano l'asincrono includono un runtime, ma Rust no. Invece, ci sono molti diversi runtime asincroni disponibili, ognuno dei quali fa diversi compromessi adatti al caso d'uso che mira. Ad esempio, un server web ad alta produttività con molti core CPU e una grande quantità di RAM ha esigenze molto diverse rispetto a un microcontrollore con un singolo core, una piccola quantità di RAM e nessuna capacità di allocazione heap. Le crate che forniscono quei runtime spesso forniscono anche versioni asincrone di funzionalità comuni come l'I/O di file o di rete.

Qui, e per il resto di questo capitolo, useremo la funzione `block_on` della crate `trpl`, che prende un future come argomento e blocca il thread corrente fino a quando questo future non viene eseguito fino al completamento. Sotto il cofano, chiamare `block_on` imposta un runtime usando la crate `tokio` che viene usata per eseguire il future passato (il comportamento di `block_on` della crate `trpl` è simile alle funzioni `block_on` di altre crate di runtime). Una volta che il future è completo, `block_on` restituisce qualsiasi valore prodotto dal future.

Potremmo passare il future restituito da `page_title` direttamente a `block_on` e, una volta completato, potremmo fare un match sul resulting `Option<String>` come abbiamo provato a fare nel Listing 17-3. Tuttavia, per la maggior parte degli esempi nel capitolo (e per la maggior parte del codice asincrono nel mondo reale), faremo più di una sola chiamata a una funzione asincrona, quindi invece passeremo un blocco `async` e attenderemo esplicitamente il risultato della chiamata a `page_title`, come nel Listing 17-4.

<Listing number="17-4" caption="Attendere un blocco async con `trpl::block_on`" file-name="src/main.rs">

<!-- should_panic,noplayground because mdbook test does not pass args -->

```rust,should_panic,noplayground
{{#rustdoc_include ../listings/ch17-async-await/listing-17-04/src/main.rs:run}}
```

</Listing>

Quando eseguiamo questo codice, otteniamo il comportamento che ci aspettavamo inizialmente:

<!-- manual-regeneration
cd listings/ch17-async-await/listing-17-04
cargo build # skip all the build noise
cargo run -- "https://www.rust-lang.org"
# copy the output here
-->

```console
$ cargo run -- "https://www.rust-lang.org"
    Finished `dev` profile [unoptimized + debuginfo] target(s) in 0.05s
     Running `target/debug/async_await 'https://www.rust-lang.org'`
The title for https://www.rust-lang.org was
            Rust Programming Language
```

Uff—we finalmente abbiamo del codice asincrono funzionante! Ma prima di aggiungere il codice per far competere due siti l'uno contro l'altro, rivolgiamo brevemente la nostra attenzione di nuovo a come funzionano i futures.

Ogni _punto di attesa_—cioè, ogni posto in cui il codice usa la parola chiave `await`—rappresenta un posto in cui il controllo viene restituito al runtime. Per far funzionare questo, Rust deve tenere traccia dello stato coinvolto nel blocco async in modo che il runtime possa avviare qualche altro lavoro e poi tornare quando è pronto a provare ad avanzare di nuovo il primo. Questa è una macchina a stati invisibile, come se avessi scritto un enum come questo per salvare lo stato corrente a ogni punto di attesa:

```rust
{{#rustdoc_include ../listings/ch17-async-await/no-listing-state-machine/src/lib.rs:enum}}
```

Scrivere il codice per transitare tra ogni stato a mano sarebbe noioso e soggetto a errori, tuttavia, specialmente quando devi aggiungere più funzionalità e più stati al codice in seguito. Fortunatamente, il compilatore Rust crea e gestisce automaticamente le strutture dati della macchina a stati per il codice asincrono. Le normali regole di prestito (borrowing) e ownership attorno alle strutture dati si applicano ancora, e felicemente, il compilatore gestisce anche il controllo di queste per noi e fornisce messaggi di errore utili. Lavoreremo attraverso alcuni di quelli più avanti nel capitolo.

In definitiva, qualcosa deve eseguire questa macchina a stati, e quel qualcosa è un runtime. (Questo è il motivo per cui potresti imbatterti in menzioni di _executor_ quando cerchi informazioni sui runtime: un executor è la parte di un runtime responsabile dell'esecuzione del codice asincrono.)

Ora puoi vedere perché il compilatore ci ha impedito di rendere `main` stessa una funzione asincrona nel Listing 17-3. Se `main` fosse una funzione asincrona, qualcos'altro dovrebbe gestire la macchina a stati per qualsiasi future restituito da `main`, ma `main` è il punto di partenza del programma! Invece, abbiamo chiamato la funzione `trpl::block_on` in `main` per impostare un runtime ed eseguire il future restituito dal blocco `async` fino a quando non è fatto.

> Nota: Alcuni runtime forniscono macro in modo che tu _possa_ scrivere una funzione `main` asincrona. Quelle macro riscrivono `async fn main() { ... }` in una normale `fn main`, che fa la stessa cosa che abbiamo fatto a mano nel Listing 17-4: chiamare una funzione che esegue un future fino al completamento nel modo in cui fa `trpl::block_on`.

Ora mettiamo insieme questi pezzi e vediamo come possiamo scrivere codice concorrente.

<!-- Old headings. Do not remove or links may break. -->

<a id="racing-our-two-urls-against-each-other"></a>

### Far competere due URL l'uno contro l'altro contemporaneamente {#racing-two-urls-against-each-other-concurrently}

Nel Listing 17-5, chiamiamo `page_title` con due diversi URL passati dalla riga di comando e li facciamo competere selezionando whichever future finisce per primo.

<Listing number="17-5" caption="Chiamare `page_title` per due URL per vedere quale restituisce per primo" file-name="src/main.rs">

<!-- should_panic,noplayground because mdbook does not pass args -->

```rust,should_panic,noplayground
{{#rustdoc_include ../listings/ch17-async-await/listing-17-05/src/main.rs:all}}
```

</Listing>

Iniziamo chiamando `page_title` per ciascuno degli URL forniti dall'utente. Salviamo i futures risultanti come `title_fut_1` e `title_fut_2`. Ricorda, questi non fanno ancora nulla, perché i futures sono pigri e non li abbiamo ancora attesi. Poi passiamo i futures a `trpl::select`, che restituisce un valore per indicare quale dei futures passati ad esso finisce per primo.

> Nota: Sotto il cofano, `trpl::select` è costruito su una funzione `select` più generale definita nella crate `futures`. La funzione `select` della crate `futures` può fare molte cose che la funzione `trpl::select` non può, ma ha anche una complessità aggiuntiva che possiamo saltare per ora.

Entrambi i futures possono legittimamente "vincere", quindi non ha senso restituire un `Result`. Invece, `trpl::select` restituisce un tipo che non abbiamo mai visto prima, `trpl::Either`. Il tipo `Either` è in qualche modo simile a un `Result` in quanto ha due casi. A differenza di `Result`, tuttavia, non c'è nozione di successo o fallimento incorporata in `Either`. Invece, usa `Left` e `Right` per indicare "uno o l'altro":

```rust
enum Either<A, B> {
    Left(A),
    Right(B),
}
```

La funzione `select` restituisce `Left` con l'output di quel future se il primo argomento vince, e `Right` con l'output del secondo future argomento se _quello_ vince. Questo corrisponde all'ordine in cui gli argomenti appaiono quando si chiama la funzione: il primo argomento è a sinistra del secondo argomento.

Aggiorniamo anche `page_title` per restituire lo stesso URL passato. In questo modo, se la pagina che restituisce per prima non ha un `<title>` che possiamo risolvere, possiamo comunque stampare un messaggio significativo. Con quella informazione disponibile, concludiamo aggiornando la nostra uscita `println!` per indicare sia quale URL ha finito per primo sia quale, se presente, è il `<title>` per la pagina web a quell'URL.

Hai costruito un piccolo web scraper funzionante! Scegli un paio di URL ed esegui lo strumento da riga di comando. Potresti scoprire che alcuni siti sono costantemente più veloci di altri, mentre in altri casi il sito più veloce varia da esecuzione a esecuzione. Più importante, hai imparato le basi del lavoro con i futures, quindi ora possiamo approfondire cosa possiamo fare con l'asincrono.

{{#quiz ../quizzes/async-01-futures-and-syntax.toml}}

[impl-trait]: ch10-02-traits.html#traits-as-parameters
[iterators-lazy]: ch13-02-iterators.html
[thread-spawn]: ch16-01-threads.html#creating-a-new-thread-with-spawn
[cli-args]: ch12-01-accepting-command-line-arguments.html

<!-- TODO: map source link version to version of Rust? -->

[crate-source]: https://github.com/rust-lang/book/tree/main/packages/trpl
[futures-crate]: https://crates.io/crates/futures
[tokio]: https://tokio.rs
