<!-- Old headings. Do not remove or links may break. -->

<a id="extensible-concurrency-with-the-sync-and-send-traits"></a>
<a id="extensible-concurrency-with-the-send-and-sync-traits"></a>

## Concorrenza estendibile con `Send` e `Sync` {#extensible-concurrency-with-send-and-sync}

È interessante notare che quasi tutte le funzionalità di concorrenza di cui abbiamo parlato finora in questo capitolo fanno parte della libreria standard, non del linguaggio. Le tue opzioni per gestire la concorrenza non sono limitate al linguaggio o alla libreria standard; puoi scrivere le tue funzionalità di concorrenza o usare quelle scritte da altri.

Tuttavia, tra i concetti chiave di concorrenza incorporati nel linguaggio piuttosto che nella libreria standard ci sono i trait `std::marker` `Send` e `Sync`.

<!-- Old headings. Do not remove or links may break. -->

<a id="allowing-transference-of-ownership-between-threads-with-send"></a>

### Trasferire l'ownership tra thread {#transferring-ownership-between-threads}

Il trait marker `Send` indica che l'ownership dei valori del tipo che implementa `Send` può essere trasferita tra thread. Quasi tutti i tipi Rust implementano `Send`, ma ci sono alcune eccezioni, tra cui `Rc<T>`: questo non può implementare `Send` perché se clonassi un valore `Rc<T>` e tentassi di trasferire l'ownership del clone a un altro thread, entrambi i thread potrebbero aggiornare il conteggio dei riferimenti contemporaneamente. Per questo motivo, `Rc<T>` è implementato per essere utilizzato in situazioni single-threaded dove non si vuole pagare la penalità di prestazioni per la sicurezza dei thread.

Pertanto, il sistema di tipi di Rust e i vincoli dei trait (trait bounds) assicurano che non potrai mai inviare accidentalmente un valore `Rc<T>` tra thread in modo non sicuro. Quando abbiamo provato a farlo nella Lista 16-14, abbiamo ricevuto l'errore `` the trait `Send` is not implemented for `Rc<Mutex<i32>>` ``. Quando siamo passati a `Arc<T>`, che implementa `Send`, il codice è stato compilato.

Qualsiasi tipo composto interamente da tipi `Send` viene automaticamente contrassegnato come `Send`. Quasi tutti i tipi primitivi sono `Send`, ad eccezione dei puntatori raw, di cui parleremo nel Capitolo 20.

<!-- Old headings. Do not remove or links may break. -->

<a id="allowing-access-from-multiple-threads-with-sync"></a>

### Accesso da più thread {#accessing-from-multiple-threads}

Il trait marker `Sync` indica che è sicuro che il tipo che implementa `Sync` venga referenziato da più thread. In altre parole, qualsiasi tipo `T` implementa `Sync` se `&T` (un riferimento immutabile a `T`) implementa `Send`, il che significa che il riferimento può essere inviato in modo sicuro a un altro thread. Similmente a `Send`, tutti i tipi primitivi implementano `Sync`, e i tipi composti interamente da tipi che implementano `Sync` implementano anch'essi `Sync`.

<!-- BEGIN INTERVENTION: 43081862-aac8-4e18-9c55-1107ea4c7cc1 -->

`Sync` è il concetto in Rust più simile al significato colloquiale dell'espressione "thread-safe", ovvero che un particolare dato può essere utilizzato in modo sicuro da più thread concorrenti. La ragione per avere trait `Send` e `Sync` separati è che un tipo può talvolta essere uno, entrambi o nessuno dei due. Ad esempio:
*  Il puntatore smart `Rc<T>` non è né `Send` né `Sync`, per le ragioni descritte sopra.
* Il tipo `RefCell<T>` (di cui abbiamo parlato nel Capitolo 15) e la famiglia di tipi correlati `Cell<T>` sono `Send` (se `T: Send`), ma non sono `Sync`. Un `RefCell` può essere inviato oltre il confine di un thread, ma non può essere accessibile in modo concorrente perché l'implementazione del controllo dei prestiti (borrow checking) che `RefCell<T>` effettua a runtime non è thread-safe. 
* Il puntatore smart `Mutex<T>` è `Send` e `Sync`, e può essere usato per condividere l'accesso con più thread come hai visto nella sezione [“Condividere un `Mutex<T>` tra più thread”][sharing-a-mutext-between-multiple-threads]<!-- ignore -->.
* Il tipo `MutexGuard<'a, T>` restituito da `Mutex::lock` è `Sync` (se `T: Sync`) ma non `Send`. Non è specificamente `Send` perché [alcune piattaforme impongono che i mutex siano sbloccati dallo stesso thread che li ha bloccati][mutex-guards-are-not-send].

<!-- END INTERVENTION: 43081862-aac8-4e18-9c55-1107ea4c7cc1 -->



### Implementare manualmente `Send` e `Sync` è non sicuro {#implementing-send-and-sync-manually-is-unsafe}

Poiché i tipi composti interamente da altri tipi che implementano i trait `Send` e `Sync` implementano automaticamente anche `Send` e `Sync`, non dobbiamo implementare manualmente questi trait. Essendo trait marker, non hanno nemmeno metodi da implementare. Sono semplicemente utili per imporre invarianti relativi alla concorrenza.

L'implementazione manuale di questi trait implica l'uso di codice Rust non sicuro (unsafe). Parleremo dell'uso del codice Rust non sicuro nel Capitolo 20; per ora, l'informazione importante è che la costruzione di nuovi tipi concorrenti non composti da parti `Send` e `Sync` richiede un'attenta riflessione per mantenere le garanzie di sicurezza. [“The Rustonomicon”][nomicon] ha maggiori informazioni su queste garanzie e su come mantenerle.

## Riepilogo {#summary}

Non è l'ultima volta che vedrai la concorrenza in questo libro: il prossimo capitolo si concentra sulla programmazione asincrona, e il progetto nel Capitolo 21 utilizzerà i concetti di questo capitolo in una situazione più realistica rispetto ai piccoli esempi discussi qui.

Come menzionato in precedenza, poiché molto poco di come Rust gestisce la concorrenza fa parte del linguaggio, molte soluzioni di concorrenza sono implementate come crate. Queste evolvono più velocemente della libreria standard, quindi assicurati di cercare online le crate attuali e all'avanguardia da usare in situazioni multithreaded.

La libreria standard di Rust fornisce canali per il passaggio di messaggi e tipi di puntatori smart, come `Mutex<T>` e `Arc<T>`, che sono sicuri da usare in contesti concorrenti. Il sistema di tipi e il borrow checker assicurano che il codice che usa queste soluzioni non finisca con data race o riferimenti non validi. Una volta che il tuo codice compila, puoi essere certo che funzionerà felicemente su più thread senza i tipi di bug difficili da rintracciare comuni in altri linguaggi. La programmazione concorrente non è più un concetto di cui avere paura: vai avanti e rendi i tuoi programmi concorrenti, senza paura!

{{#quiz ../quizzes/ch16-04-extensible-concurrency-send-and-sync.toml}}

[sharing-a-mutext-between-multiple-threads]: ch16-03-shared-state.html#sharing-a-mutext-between-multiple-threads
[nomicon]: https://doc.rust-lang.org/nomicon/index.html
[mutex-guards-are-not-send]: https://github.com/rust-lang/rust/issues/23465#issuecomment-82730326
