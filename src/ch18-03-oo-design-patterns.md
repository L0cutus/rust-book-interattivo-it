## Implementare un pattern di progettazione orientato agli oggetti {#implementing-an-object-oriented-design-pattern}

Il _pattern state_ è un pattern di progettazione orientato agli oggetti. Il fulcro del pattern consiste nel definire un insieme di stati che un valore può avere internamente. Gli stati sono rappresentati da un insieme di _oggetti stato_, e il comportamento del valore cambia in base al suo stato. Lavoreremo su un esempio di una struct `blog post` che ha un campo per contenere il suo stato, che sarà un oggetto stato dall'insieme "draft", "review" o "published".

Gli oggetti stato condividono funzionalità: in Rust, ovviamente, usiamo struct e trait invece di oggetti ed ereditarietà. Ogni oggetto stato è responsabile del proprio comportamento e di determinare quando dovrebbe cambiare in un altro stato. Il valore che contiene un oggetto stato non sa nulla dei diversi comportamenti degli stati o di quando effettuare la transizione tra gli stati.

Il vantaggio dell'utilizzo del pattern state è che, quando i requisiti aziendali del programma cambiano, non dovremo modificare il codice del valore che contiene lo stato né il codice che utilizza il valore. Dovremo solo aggiornare il codice all'interno di uno degli oggetti stato per cambiarne le regole o forse aggiungere più oggetti stato.

Prima, implementeremo il pattern state in un modo più tradizionale orientato agli oggetti. Poi, useremo un approccio un po' più naturale in Rust. Addentriamoci nell'implementazione incrementale di un flusso di lavoro per i post del blog usando il pattern state.

La funzionalità finale avrà questo aspetto:

1. Un post del blog inizia come una bozza vuota.
1. Quando la bozza è pronta, viene richiesta una revisione del post.
1. Quando il post viene approvato, viene pubblicato.
1. Solo i post del blog pubblicati restituiscono contenuti da stampare, in modo che i post non approvati non possano essere pubblicati accidentalmente.

Qualsiasi altra modifica tentata su un post non dovrebbe avere alcun effetto. Ad esempio, se proviamo ad approvare un post del blog in bozza prima di aver richiesto una revisione, il post dovrebbe rimanere una bozza non pubblicata.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="a-traditional-object-oriented-attempt"></a>

### Tentativo in stile orientato agli oggetti tradizionale {#attempting-traditional-object-oriented-style}

Ci sono infiniti modi per strutturare il codice per risolvere lo stesso problema, ognuno con diversi compromessi. L'implementazione di questa sezione è più in stile orientato agli oggetti tradizionale, che è possibile scrivere in Rust, ma non sfrutta alcuni dei punti di forza di Rust. Più tardi, dimostreremo una soluzione diversa che utilizza ancora il pattern di progettazione orientato agli oggetti ma è strutturata in un modo che potrebbe sembrare meno familiare ai programmatori con esperienza orientata agli oggetti. Confronteremo le due soluzioni per sperimentare i compromessi nel progettare codice Rust diversamente dal codice in altri linguaggi.

La Listing 18-11 mostra questo flusso di lavoro in forma di codice: questo è un esempio di utilizzo dell'API che implementeremo in una crate di libreria chiamata `blog`. Questo non compilerà ancora perché non abbiamo implementato la crate `blog`.

<Listing number="18-11" file-name="src/main.rs" caption="Codice che dimostra il comportamento desiderato che vogliamo che la nostra crate `blog` abbia">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch18-oop/listing-18-11/src/main.rs:all}}
```

</Listing>

Vogliamo permettere all'utente di creare un nuovo post del blog in bozza con `Post::new`. Vogliamo permettere di aggiungere testo al post del blog. Se proviamo a ottenere il contenuto del post immediatamente, prima dell'approvazione, non dovremmo ottenere alcun testo perché il post è ancora una bozza. Abbiamo aggiunto `assert_eq!` nel codice a scopo dimostrativo. Un eccellente test unitario per questo sarebbe asserire che un post del blog in bozza restituisce una stringa vuota dal metodo `content`, ma non scriveremo test per questo esempio.

Successivamente, vogliamo abilitare una richiesta di revisione del post, e vogliamo che `content` restituisca una stringa vuota mentre si attende la revisione. Quando il post riceve l'approvazione, dovrebbe essere pubblicato, il che significa che il testo del post verrà restituito quando `content` viene chiamato.

Nota che l'unico tipo con cui interagiamo dalla crate è il tipo `Post`. Questo tipo utilizzerà il pattern state e conterrà un valore che sarà uno di tre oggetti stato che rappresentano i vari stati in cui un post può trovarsi: bozza, revisione o pubblicato. Il passaggio da uno stato all'altro sarà gestito internamente all'interno del tipo `Post`. Gli stati cambiano in risposta ai metodi chiamati dagli utenti della nostra libreria sull'istanza di `Post`, ma non devono gestire direttamente i cambi di stato. Inoltre, gli utenti non possono commettere errori con gli stati, come pubblicare un post prima che sia stato revisionato.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="defining-post-and-creating-a-new-instance-in-the-draft-state"></a>

#### Definire `Post` e creare una nuova istanza {#defining-post-and-creating-a-new-instance}

Iniziamo l'implementazione della libreria! Sappiamo di aver bisogno di una struct pubblica `Post` che contenga del contenuto, quindi inizieremo con la definizione della struct e una funzione pubblica associata `new` per creare un'istanza di `Post`, come mostrato nella Listing 18-12. Creeremo anche un trait privato `State` che definirà il comportamento che tutti gli oggetti stato per un `Post` devono avere.

Poi, `Post` conterrà un trait object di `Box<dyn State>` dentro un `Option<T>` in un campo privato chiamato `state` per contenere l'oggetto stato. Vedrai perché l'`Option<T>` è necessario tra poco.

<Listing number="18-12" file-name="src/lib.rs" caption="Definizione di una struct `Post` e di una funzione `new` che crea una nuova istanza di `Post`, un trait `State` e una struct `Draft`">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-12/src/lib.rs}}
```

</Listing>

Il trait `State` definisce il comportamento condiviso da diversi stati del post. Gli oggetti stato sono `Draft`, `PendingReview` e `Published`, e tutti implementeranno il trait `State`. Per ora, il trait non ha metodi, e inizieremo definendo solo lo stato `Draft` perché è lo stato in cui vogliamo che un post inizi.

Quando creiamo un nuovo `Post`, impostiamo il suo campo `state` su un valore `Some` che contiene un `Box`. Questo `Box` punta a una nuova istanza della struct `Draft`. Questo assicura che ogni volta che creiamo una nuova istanza di `Post`, inizierà come una bozza. Poiché il campo `state` di `Post` è privato, non c'è modo di creare un `Post` in qualsiasi altro stato! Nella funzione `Post::new`, impostiamo il campo `content` su un nuovo `String` vuoto.

#### Memorizzare il testo del contenuto del post {#storing-the-text-of-the-post-content}

Abbiamo visto nella Listing 18-11 che vogliamo poter chiamare un metodo chiamato `add_text` e passargli un `&str` che viene poi aggiunto come contenuto testuale del post del blog. Implementiamo questo come un metodo, piuttosto che esporre il campo `content` come `pub`, così che più tardi possiamo implementare un metodo che controllerà come i dati del campo `content` vengono letti. Il metodo `add_text` è piuttosto semplice, quindi aggiungiamo l'implementazione nella Listing 18-13 al blocco `impl Post`.

<Listing number="18-13" file-name="src/lib.rs" caption="Implementazione del metodo `add_text` per aggiungere testo al `content` di un post">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-13/src/lib.rs:here}}
```

</Listing>

Il metodo `add_text` prende un riferimento mutabile a `self` perché stiamo modificando l'istanza di `Post` su cui stiamo chiamando `add_text`. Poi chiamiamo `push_str` sullo `String` in `content` e passiamo l'argomento `text` da aggiungere al `content` salvato. Questo comportamento non dipende dallo stato in cui si trova il post, quindi non fa parte del pattern state. Il metodo `add_text` non interagisce affatto con il campo `state`, ma fa parte del comportamento che vogliamo supportare.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="ensuring-the-content-of-a-draft-post-is-empty"></a>

#### Assicurarsi che il contenuto di un post in bozza sia vuoto {#ensuring-that-the-content-of-a-draft-post-is-empty}

Anche dopo aver chiamato `add_text` e aggiunto del contenuto al nostro post, vogliamo ancora che il metodo `content` restituisca una slice di stringa vuota perché il post è ancora nello stato di bozza, come mostrato dal primo `assert_eq!` nella Listing 18-11. Per ora, implementiamo il metodo `content` con la cosa più semplice che soddisferà questo requisito: restituire sempre una slice di stringa vuota. Cambieremo questo più tardi quando implementeremo la capacità di cambiare lo stato di un post in modo che possa essere pubblicato. Finora, i post possono essere solo nello stato di bozza, quindi il contenuto del post dovrebbe sempre essere vuoto. La Listing 18-14 mostra questa implementazione segnaposto.

<Listing number="18-14" file-name="src/lib.rs" caption="Aggiunta di un'implementazione segnaposto per il metodo `content` su `Post` che restituisce sempre una slice di stringa vuota">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-14/src/lib.rs:here}}
```

</Listing>

Con questo metodo `content` aggiunto, tutto nella Listing 18-11 fino al primo `assert_eq!` funziona come previsto.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="requesting-a-review-of-the-post-changes-its-state"></a>
<a id="requesting-a-review-changes-the-posts-state"></a>

#### Richiedere una revisione, che cambia lo stato del post {#requesting-a-review-which-changes-the-posts-state}

Successivamente, dobbiamo aggiungere funzionalità per richiedere una revisione di un post, che dovrebbe cambiare il suo stato da `Draft` a `PendingReview`. La Listing 18-15 mostra questo codice.

<Listing number="18-15" file-name="src/lib.rs" caption="Implementazione dei metodi `request_review` su `Post` e sul trait `State`">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-15/src/lib.rs:here}}
```

</Listing>

Diamo a `Post` un metodo pubblico chiamato `request_review` che prenderà un riferimento mutabile a `self`. Poi, chiamiamo un metodo interno `request_review` sullo stato corrente di `Post`, e questo secondo metodo `request_review` consuma lo stato corrente e restituisce un nuovo stato.

Aggiungiamo il metodo `request_review` al trait `State`; tutti i tipi che implementano il trait dovranno ora implementare il metodo `request_review`. Nota che invece di avere `self`, `&self` o `&mut self` come primo parametro del metodo, abbiamo `self: Box<Self>`. Questa sintassi significa che il metodo è valido solo quando chiamato su un `Box` che contiene il tipo. Questa sintassi prende l'ownership di `Box<Self>`, invalidando il vecchio stato in modo che il valore dello stato di `Post` possa trasformarsi in un nuovo stato.

Per consumare il vecchio stato, il metodo `request_review` deve prendere l'ownership del valore dello stato. È qui che entra in gioco l'`Option` nel campo `state` di `Post`: chiamiamo il metodo `take` per estrarre il valore `Some` dal campo `state` e lasciare un `None` al suo posto perché Rust non ci permette di avere campi non popolati nelle struct. Questo ci permette di spostare il valore `state` fuori da `Post` piuttosto che prenderlo in prestito. Poi, imposteremo il valore `state` del post al risultato di questa operazione.

Dobbiamo impostare `state` su `None` temporaneamente piuttosto che impostarlo direttamente con codice come `self.state = self.state.request_review();` per ottenere l'ownership del valore `state`. Questo assicura che `Post` non possa usare il vecchio valore `state` dopo che l'abbiamo trasformato in un nuovo stato.

Il metodo `request_review` su `Draft` restituisce una nuova istanza boxed di una nuova struct `PendingReview`, che rappresenta lo stato quando un post è in attesa di revisione. La struct `PendingReview` implementa anche il metodo `request_review` ma non fa alcuna trasformazione. Piuttosto, restituisce se stessa perché quando richiediamo una revisione su un post già nello stato `PendingReview`, dovrebbe rimanere nello stato `PendingReview`.

Ora possiamo iniziare a vedere i vantaggi del pattern state: il metodo `request_review` su `Post` è lo stesso indipendentemente dal suo valore `state`. Ogni stato è responsabile delle proprie regole.

Lasciamo il metodo `content` su `Post` così com'è, restituendo una slice di stringa vuota. Ora possiamo avere un `Post` nello stato `PendingReview` così come nello stato `Draft`, ma vogliamo lo stesso comportamento nello stato `PendingReview`. La Listing 18-11 ora funziona fino alla seconda chiamata `assert_eq!`!

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="adding-the-approve-method-that-changes-the-behavior-of-content"></a>
<a id="adding-approve-to-change-the-behavior-of-content"></a>

#### Aggiungere `approve` per cambiare il comportamento di `content` {#adding-approve-to-change-contents-behavior}

Il metodo `approve` sarà simile al metodo `request_review`: imposterà `state` al valore che lo stato attuale dice che dovrebbe avere quando quello stato è approvato, come mostrato nella Listing 18-16.

<Listing number="18-16" file-name="src/lib.rs" caption="Implementazione del metodo `approve` su `Post` e sul trait `State`">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-16/src/lib.rs:here}}
```

</Listing>

Aggiungiamo il metodo `approve` al trait `State` e aggiungiamo una nuova struct che implementa `State`, lo stato `Published`.

Simile al modo in cui `request_review` su `PendingReview` funziona, se chiamiamo il metodo `approve` su un `Draft`, non avrà alcun effetto perché `approve` restituirà `self`. Quando chiamiamo `approve` su `PendingReview`, restituisce una nuova istanza boxed della struct `Published`. La struct `Published` implementa il trait `State`, e per entrambi i metodi `request_review` e `approve`, restituisce se stessa perché il post dovrebbe rimanere nello stato `Published` in quei casi.

Ora dobbiamo aggiornare il metodo `content` su `Post`. Vogliamo che il valore restituito da `content` dipenda dallo stato attuale di `Post`, quindi faremo delegare a `Post` un metodo `content` definito sul suo `state`, come mostrato nella Listing 18-17.

<Listing number="18-17" file-name="src/lib.rs" caption="Aggiornamento del metodo `content` su `Post` per delegare a un metodo `content` su `State`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch18-oop/listing-18-17/src/lib.rs:here}}
```

</Listing>

Poiché l'obiettivo è mantenere tutte queste regole all'interno delle struct che implementano `State`, chiamiamo un metodo `content` sul valore in `state` e passiamo l'istanza del post (cioè `self`) come argomento. Poi, restituiamo il valore restituito dall'uso del metodo `content` sul valore `state`.

Chiamiamo il metodo `as_ref` sull'`Option` perché vogliamo un riferimento al valore dentro l'`Option` piuttosto che l'ownership del valore. Poiché `state` è un `Option<Box<dyn State>>`, quando chiamiamo `as_ref`, viene restituito un `Option<&Box<dyn
State>>`. Se non chiamassimo `as_ref`, otterremmo un errore perché non possiamo spostare `state` fuori dal `&self` preso in prestito del parametro della funzione.

Poi chiamiamo il metodo `unwrap`, che sappiamo non andrà mai in panic perché sappiamo che i metodi su `Post` assicurano che `state` conterrà sempre un valore `Some` quando quei metodi sono completati. Questo è uno dei casi di cui abbiamo parlato nella sezione ["Quando hai più informazioni del compilatore"][more-info-than-rustc]<!-- ignore --> del Capitolo 9, quando sappiamo che un valore `None` non è mai possibile, anche se il compilatore non è in grado di capirlo.

A questo punto, quando chiamiamo `content` sul `&Box<dyn State>`, la coercizione di dereferenziamento avrà effetto sul `&` e sul `Box` in modo che il metodo `content` sarà infine chiamato sul tipo che implementa il trait `State`. Questo significa che dobbiamo aggiungere `content` alla definizione del trait `State`, ed è lì che metteremo la logica per quale contenuto restituire a seconda di quale stato abbiamo, come mostrato nella Listing 18-18.

<Listing number="18-18" file-name="src/lib.rs" caption="Aggiunta del metodo `content` al trait `State`">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-18/src/lib.rs:here}}
```

</Listing>

Aggiungiamo un'implementazione predefinita per il metodo `content` che restituisce una slice di stringa vuota. Questo significa che non dobbiamo implementare `content` sulle struct `Draft` e `PendingReview`. La struct `Published` sovrascriverà il metodo `content` e restituirà il valore in `post.content`. Sebbene conveniente, avere il metodo `content` su `State` che determina il contenuto di `Post` confonde i confini tra la responsabilità di `State` e la responsabilità di `Post`.

Nota che abbiamo bisogno di annotazioni di lifetime su questo metodo, come discusso nel Capitolo 10. Stiamo prendendo un riferimento a un `post` come argomento e restituendo un riferimento a una parte di quel `post`, quindi la lifetime del riferimento restituito è correlata alla lifetime dell'argomento `post`.

E abbiamo finito—tutta la Listing 18-11 ora funziona! Abbiamo implementato il pattern state con le regole del flusso di lavoro del post del blog. La logica relativa alle regole risiede negli oggetti stato piuttosto che essere sparsa in tutto `Post`.

> ### Perché non un Enum? {#why-not-an-enum}
>
> Potresti esserti chiesto perché non abbiamo usato un enum con i diversi possibili stati del post come varianti. Questa è certamente una soluzione possibile; provaci e confronta i risultati finali per vedere quale preferisci! Uno svantaggio dell'uso di un enum è che ogni posto che controlla il valore dell'enum avrà bisogno di un'espressione `match` o simile per gestire ogni possibile variante. Questo potrebbe diventare più ripetitivo di questa soluzione con trait object.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="trade-offs-of-the-state-pattern"></a>

#### Valutare il pattern state {#evaluating-the-state-pattern}

Abbiamo mostrato che Rust è in grado di implementare il pattern state orientato agli oggetti per incapsulare i diversi tipi di comportamento che un post dovrebbe avere in ogni stato. I metodi su `Post` non sanno nulla dei vari comportamenti. A causa del modo in cui abbiamo organizzato il codice, dobbiamo guardare in un solo posto per conoscere i diversi modi in cui un post pubblicato può comportarsi: l'implementazione del trait `State` sulla struct `Published`.

Se dovessimo creare un'implementazione alternativa che non usa il pattern state, potremmo invece usare espressioni `match` nei metodi su `Post` o anche nel codice `main` che controllano lo stato del post e cambiano comportamento in quei posti. Questo significherebbe che dovremmo guardare in diversi posti per capire tutte le implicazioni di un post nello stato pubblicato.

Con il pattern state, i metodi `Post` e i posti in cui usiamo `Post` non hanno bisogno di espressioni `match`, e per aggiungere un nuovo stato, dovremmo solo aggiungere una nuova struct e implementare i metodi del trait su quella singola struct in un'unica posizione.

L'implementazione che usa il pattern state è facile da estendere per aggiungere più funzionalità. Per vedere la semplicità nel mantenere il codice che usa il pattern state, prova alcuni di questi suggerimenti:

- Aggiungi un metodo `reject` che cambia lo stato del post da `PendingReview` di nuovo a `Draft`.
- Richiedi due chiamate a `approve` prima che lo stato possa essere cambiato in `Published`.
- Permetti agli utenti di aggiungere contenuto testuale solo quando un post è nello stato `Draft`. Suggerimento: rendi l'oggetto stato responsabile di ciò che potrebbe cambiare nel contenuto ma non responsabile della modifica di `Post`.

Uno svantaggio del pattern state è che, poiché gli stati implementano le transizioni tra gli stati, alcuni degli stati sono accoppiati tra loro. Se aggiungiamo un altro stato tra `PendingReview` e `Published`, come `Scheduled`, dovremmo cambiare il codice in `PendingReview` per transitare a `Scheduled` invece. Sarebbe meno lavoro se `PendingReview` non dovesse cambiare con l'aggiunta di un nuovo stato, ma questo significherebbe passare a un altro pattern di progettazione.

Un altro svantaggio è che abbiamo duplicato un po' di logica. Per eliminare parte della duplicazione, potremmo provare a creare implementazioni predefinite per i metodi `request_review` e `approve` sul trait `State` che restituiscono `self`. Tuttavia, questo non funzionerebbe: quando si usa `State` come trait object, il trait non sa cosa sarà esattamente il `self` concreto, quindi il tipo di ritorno non è noto in fase di compilazione. (Questo è una delle regole di compatibilità dyn menzionate in precedenza.)

Altra duplicazione include le implementazioni simili dei metodi `request_review` e `approve` su `Post`. Entrambi i metodi usano `Option::take` con il campo `state` di `Post`, e se `state` è `Some`, delegano all'implementazione dello stesso valore wrapped e impostano il nuovo valore del campo `state` al risultato. Se avessimo molti metodi su `Post` che seguono questo pattern, potremmo considerare la definizione di una macro per eliminare la ripetizione (vedi la sezione ["Macros"][macros]<!-- ignore --> nel Capitolo 20).

Implementando il pattern state esattamente come è definito per i linguaggi orientati agli oggetti, non sfruttiamo appieno i punti di forza di Rust come potremmo. Diamo un'occhiata ad alcuni cambiamenti che possiamo apportare alla crate `blog` che possono rendere gli stati e le transizioni non validi errori in fase di compilazione.

### Codificare stati e comportamento come tipi {#encoding-states-and-behavior-as-types}

Ti mostreremo come ripensare il pattern state per ottenere un diverso insieme di compromessi. Piuttosto che incapsulare completamente gli stati e le transizioni in modo che il codice esterno non ne abbia conoscenza, codificheremo gli stati in tipi diversi. Di conseguenza, il sistema di controllo dei tipi di Rust impedirà i tentativi di usare post in bozza dove sono consentiti solo post pubblicati emettendo un errore del compilatore.

Consideriamo la prima parte di `main` nella Listing 18-11:

<Listing file-name="src/main.rs">

```rust,ignore
{{#rustdoc_include ../listings/ch18-oop/listing-18-11/src/main.rs:here}}
```

</Listing>

Abilitiamo ancora la creazione di nuovi post nello stato di bozza usando `Post::new` e la capacità di aggiungere testo al contenuto del post. Ma invece di avere un metodo `content` su un post in bozza che restituisce una stringa vuota, faremo in modo che i post in bozza non abbiano affatto il metodo `content`. In questo modo, se proviamo a ottenere il contenuto di un post in bozza, otterremo un errore del compilatore che ci dice che il metodo non esiste. Di conseguenza, sarà impossibile per noi visualizzare accidentalmente il contenuto di un post in bozza in produzione perché quel codice non compilerà nemmeno. La Listing 18-19 mostra la definizione di una struct `Post` e di una struct `DraftPost`, così come i metodi su ciascuna.

<Listing number="18-19" file-name="src/lib.rs" caption="Una `Post` con un metodo `content` e una `DraftPost` senza un metodo `content`">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-19/src/lib.rs}}
```

</Listing>

Entrambe le struct `Post` e `DraftPost` hanno un campo privato `content` che memorizza il testo del post del blog. Le struct non hanno più il campo `state` perché stiamo spostando la codifica dello stato nei tipi delle struct. La struct `Post` rappresenterà un post pubblicato, e ha un metodo `content` che restituisce il `content`.

Abbiamo ancora una funzione `Post::new`, ma invece di restituire un'istanza di `Post`, restituisce un'istanza di `DraftPost`. Poiché `content` è privato e non ci sono funzioni che restituiscono `Post`, non è possibile creare un'istanza di `Post` in questo momento.

La struct `DraftPost` ha un metodo `add_text`, quindi possiamo aggiungere testo a `content` come prima, ma nota che `DraftPost` non ha un metodo `content` definito! Quindi ora il programma assicura che tutti i post inizino come post in bozza, e i post in bozza non hanno il loro contenuto disponibile per la visualizzazione. Qualsiasi tentativo di aggirare questi vincoli risulterà in un errore del compilatore.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="implementing-transitions-as-transformations-into-different-types"></a>

Quindi, come otteniamo un post pubblicato? Vogliamo imporre la regola che un post in bozza deve essere revisionato e approvato prima di poter essere pubblicato. Un post nello stato di revisione in sospeso non dovrebbe ancora mostrare alcun contenuto. Implementiamo questi vincoli aggiungendo un'altra struct, `PendingReviewPost`, definendo il metodo `request_review` su `DraftPost` per restituire un `PendingReviewPost` e definendo un metodo `approve` su `PendingReviewPost` per restituire un `Post`, come mostrato nella Listing 18-20.

<Listing number="18-20" file-name="src/lib.rs" caption="Una `PendingReviewPost` che viene creata chiamando `request_review` su `DraftPost` e un metodo `approve` che trasforma una `PendingReviewPost` in un `Post` pubblicato">

```rust,noplayground
{{#rustdoc_include ../listings/ch18-oop/listing-18-20/src/lib.rs:here}}
```

</Listing>

I metodi `request_review` e `approve` prendono l'ownership di `self`, consumando così le istanze di `DraftPost` e `PendingReviewPost` e trasformandole in un `PendingReviewPost` e un `Post` pubblicato, rispettivamente. In questo modo, non avremo alcuna istanza residua di `DraftPost` dopo aver chiamato `request_review` su di esse, e così via. La struct `PendingReviewPost` non ha un metodo `content` definito su di essa, quindi tentare di leggere il suo contenuto risulta in un errore del compilatore, come con `DraftPost`. Poiché l'unico modo per ottenere un'istanza di `Post` pubblicata che ha un metodo `content` definito è chiamare il metodo `approve` su un `PendingReviewPost`, e l'unico modo per ottenere un `PendingReviewPost` è chiamare il metodo `request_review` su un `DraftPost`, abbiamo ora codificato il flusso di lavoro del post del blog nel sistema dei tipi.

Ma dobbiamo anche fare alcuni piccoli cambiamenti a `main`. I metodi `request_review` e `approve` restituiscono nuove istanze piuttosto che modificare la struct su cui sono chiamati, quindi dobbiamo aggiungere più assegnazioni di shadowing `let post =` per salvare le istanze restituite. Non possiamo nemmeno avere le asserzioni sui contenuti dei post in bozza e in revisione in sospeso come stringhe vuote, né ne abbiamo bisogno: non possiamo più compilare codice che cerca di usare il contenuto dei post in quegli stati. Il codice aggiornato in `main` è mostrato nella Listing 18-21.

<Listing number="18-21" file-name="src/main.rs" caption="Modifiche a `main` per usare la nuova implementazione del flusso di lavoro del post del blog">

```rust,ignore
{{#rustdoc_include ../listings/ch18-oop/listing-18-21/src/main.rs}}
```

</Listing>

I cambiamenti che abbiamo dovuto apportare a `main` per riassegnare `post` significano che questa implementazione non segue più esattamente il pattern state orientato agli oggetti: le trasformazioni tra gli stati non sono più incapsulate completamente all'interno dell'implementazione di `Post`. Tuttavia, il nostro guadagno è che gli stati non validi sono ora impossibili a causa del sistema dei tipi e del controllo dei tipi che avviene in fase di compilazione! Questo assicura che certi bug, come la visualizzazione del contenuto di un post non pubblicato, saranno scoperti prima che raggiungano la produzione.

Prova i compiti suggeriti all'inizio di questa sezione sulla crate `blog` così com'è dopo la Listing 18-21 per vedere cosa ne pensi del design di questa versione del codice. Nota che alcuni dei compiti potrebbero essere già completati in questo design.

Abbiamo visto che anche se Rust è in grado di implementare pattern di progettazione orientati agli oggetti, altri pattern, come codificare lo stato nel sistema dei tipi, sono anche disponibili in Rust. Questi pattern hanno diversi compromessi. Anche se potresti essere molto familiare con i pattern orientati agli oggetti, ripensare il problema per sfruttare le caratteristiche di Rust può fornire benefici, come prevenire alcuni bug in fase di compilazione. I pattern orientati agli oggetti non saranno sempre la migliore soluzione in Rust a causa di certe caratteristiche, come l'ownership, che i linguaggi orientati agli oggetti non hanno.

## Riepilogo {#summary}

Indipendentemente dal fatto che tu pensi che Rust sia un linguaggio orientato agli oggetti dopo aver letto questo capitolo, ora sai che puoi usare i trait object per ottenere alcune caratteristiche orientate agli oggetti in Rust. Il dispatch dinamico può dare al tuo codice una certa flessibilità in cambio di un po' di prestazioni runtime. Puoi usare questa flessibilità per implementare pattern orientati agli oggetti che possono aiutare la manutenibilità del tuo codice. Rust ha anche altre caratteristiche, come l'ownership, che i linguaggi orientati agli oggetti non hanno. Un pattern orientato agli oggetti non sarà sempre il modo migliore per sfruttare i punti di forza di Rust, ma è un'opzione disponibile.

Successivamente, esamineremo i pattern, che sono un'altra delle caratteristiche di Rust che abilitano molta flessibilità. Li abbiamo visti brevemente in tutto il libro ma non ne abbiamo ancora visto la piena capacità. Andiamo!

{{#quiz ../quizzes/ch17-03-oo-design-patterns.toml}}

[more-info-than-rustc]: ch09-03-to-panic-or-not-to-panic.html#cases-in-which-you-have-more-information-than-the-compiler
[macros]: ch20-05-macros.html#macros
