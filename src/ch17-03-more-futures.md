<!-- Old headings. Do not remove or links may break. -->

<a id="yielding"></a>

### Cedere il controllo al runtime {#yielding-control-to-the-runtime}

Ricorda dalla sezione [“Il nostro primo programma async”][async-program]<!-- ignore --> che a ogni punto di await, Rust dà al runtime la possibilità di mettere in pausa il task e passare a un altro se il future atteso non è pronto. Il contrario è anche vero: Rust mette in pausa i blocchi async e restituisce il controllo al runtime _solo_ in corrispondenza di un punto di await. Tutto ciò che si trova tra i punti di await è sincrono.

Ciò significa che se esegui una grande quantità di lavoro in un blocco async senza un punto di await, quel future bloccherà qualsiasi altro future dal fare progressi. A volte sentirai riferirti a questo fenomeno come un future che _affama_ gli altri future. In alcuni casi, potrebbe non essere un grosso problema. Tuttavia, se stai eseguendo un'operazione di configurazione costosa o un lavoro di lunga durata, o se hai un future che continuerà a svolgere un'attività specifica indefinitamente, dovrai pensare a quando e dove restituire il controllo al runtime.

Simuliamo un'operazione di lunga durata per illustrare il problema dell'affamamento, quindi esploriamo come risolverlo. La Listing 17-14 introduce una funzione `slow`.

<Listing number="17-14" caption="Usare `thread::sleep` per simulare operazioni lente" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-14/src/main.rs:slow}}
```

</Listing>

Questo codice usa `std::thread::sleep` invece di `trpl::sleep` in modo che chiamare `slow` blocchi il thread corrente per un certo numero di millisecondi. Possiamo usare `slow` per rappresentare operazioni del mondo reale che sono sia di lunga durata che bloccanti.

Nella Listing 17-15, usiamo `slow` per emulare questo tipo di lavoro legato alla CPU in una coppia di future.

<Listing number="17-15" caption="Chiamare la funzione `slow` per simulare operazioni lente" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-15/src/main.rs:slow-futures}}
```

</Listing>

Ogni future restituisce il controllo al runtime solo _dopo_ aver eseguito una serie di operazioni lente. Se esegui questo codice, vedrai questo output:

<!-- manual-regeneration
cd listings/ch17-async-await/listing-17-15/
cargo run
copy just the output
-->

```text
'a' started.
'a' ran for 30ms
'a' ran for 10ms
'a' ran for 20ms
'b' started.
'b' ran for 75ms
'b' ran for 10ms
'b' ran for 15ms
'b' ran for 350ms
'a' finished.
```

Come nella Listing 17-5 dove abbiamo usato `trpl::select` per far gareggiare due future che recuperavano due URL, `select` termina comunque non appena `a` è completato. Tuttavia, non c'è interlacciamento tra le chiamate a `slow` nei due future. Il future `a` esegue tutto il suo lavoro fino a quando non viene atteso la chiamata `trpl::sleep`, poi il future `b` esegue tutto il suo lavoro fino a quando non viene attesa la sua chiamata `trpl::sleep`, e infine il future `a` si completa. Per consentire a entrambi i future di fare progressi tra i loro compiti lenti, abbiamo bisogno di punti di await in modo da poter restituire il controllo al runtime. Ciò significa che abbiamo bisogno di qualcosa che possiamo attendere!

Possiamo già vedere questo tipo di passaggio di controllo nella Listing 17-15: se rimuovessimo la `trpl::sleep` alla fine del future `a`, si completerebbe senza che il future `b` venga eseguito _affatto_. Proviamo a usare la funzione `trpl::sleep` come punto di partenza per consentire alle operazioni di alternarsi nel fare progressi, come mostrato nella Listing 17-16.

<Listing number="17-16" caption="Usare `trpl::sleep` per consentire alle operazioni di alternarsi nel fare progressi" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-16/src/main.rs:here}}
```

</Listing>

Abbiamo aggiunto chiamate `trpl::sleep` con punti di await tra ogni chiamata a `slow`. Ora il lavoro dei due future è interlacciato:

<!-- manual-regeneration
cd listings/ch17-async-await/listing-17-16
cargo run
copy just the output
-->

```text
'a' started.
'a' ran for 30ms
'b' started.
'b' ran for 75ms
'a' ran for 10ms
'b' ran for 10ms
'a' ran for 20ms
'b' ran for 15ms
'a' finished.
```

Il future `a` continua comunque a eseguire per un po' prima di cedere il controllo a `b`, perché chiama `slow` prima di chiamare mai `trpl::sleep`, ma dopo di che i future si scambiano avanti e indietro ogni volta che uno di essi raggiunge un punto di await. In questo caso, lo abbiamo fatto dopo ogni chiamata a `slow`, ma potremmo suddividere il lavoro nel modo che ha più senso per noi.

Tuttavia, non vogliamo davvero _dormire_ qui: vogliamo fare progressi il più velocemente possibile. Dobbiamo solo restituire il controllo al runtime. Possiamo farlo direttamente, usando la funzione `trpl::yield_now`. Nella Listing 17-17, sostituiamo tutte quelle chiamate `trpl::sleep` con `trpl::yield_now`.

<Listing number="17-17" caption="Usare `yield_now` per consentire alle operazioni di alternarsi nel fare progressi" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-17/src/main.rs:yields}}
```

</Listing>

Questo codice è più chiaro riguardo all'intento effettivo e può essere significativamente più veloce dell'uso di `sleep`, perché i timer come quello usato da `sleep` spesso hanno limiti su quanto possono essere granulari. La versione di `sleep` che stiamo usando, ad esempio, dormirà sempre per almeno un millisecondo, anche se le passiamo un `Duration` di un nanosecondo. Ancora una volta, i computer moderni sono _veloci_: possono fare molto in un millisecondo!

Ciò significa che l'async può essere utile anche per i task legati al calcolo, a seconda di cosa altro sta facendo il tuo programma, perché fornisce un utile strumento per strutturare le relazioni tra le diverse parti del programma (ma a costo dell'overhead della macchina a stati async). Questa è una forma di _multitasking cooperativo_, in cui ogni future ha il potere di determinare quando cede il controllo tramite i punti di await. Ogni future ha quindi anche la responsabilità di evitare di bloccarsi per troppo tempo. In alcuni sistemi operativi embedded basati su Rust, questo è l'_unico_ tipo di multitasking!

Nel codice del mondo reale, ovviamente, non alternerai solitamente chiamate a funzioni con punti di await su ogni singola riga. Sebbene cedere il controllo in questo modo sia relativamente economico, non è gratuito. In molti casi, cercare di suddividere un task legato al calcolo potrebbe renderlo significativamente più lento, quindi a volte è meglio per le prestazioni _globali_ lasciare che un'operazione si blocchi brevemente. Misura sempre per vedere quali sono gli effettivi colli di bottiglia delle prestazioni del tuo codice. Tuttavia, è importante tenere a mente la dinamica sottostante, se _stai_ vedendo molto lavoro che avviene in serie quando ti aspettavi che avvenisse in parallelo!

### Costruire le nostre astrazioni async {#building-our-own-async-abstractions}

Possiamo anche comporre future insieme per creare nuovi pattern. Ad esempio, possiamo costruire una funzione `timeout` con blocchi da costruzione async che abbiamo già. Una volta terminato, il risultato sarà un altro blocco da costruzione che potremmo usare per creare ancora più astrazioni async.

La Listing 17-18 mostra come ci aspetteremmo che questo `timeout` funzioni con un future lento.

<Listing number="17-18" caption="Usare il nostro `timeout` immaginato per eseguire un'operazione lenta con un limite di tempo" file-name="src/main.rs">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch17-async-await/listing-17-18/src/main.rs:here}}
```

</Listing>

Implementiamolo! Per iniziare, pensiamo all'API di `timeout`:

- Deve essere essa stessa una funzione async in modo da poterla attendere.
- Il suo primo parametro dovrebbe essere un future da eseguire. Possiamo renderlo generico per consentirle di funzionare con qualsiasi future.
- Il suo secondo parametro sarà il tempo massimo di attesa. Se usiamo un `Duration`, sarà facile passarlo a `trpl::sleep`.
- Dovrebbe restituire un `Result`. Se il future si completa con successo, il `Result` sarà `Ok` con il valore prodotto dal future. Se il timeout scade per primo, il `Result` sarà `Err` con la durata che il timeout ha atteso.

La Listing 17-19 mostra questa dichiarazione.

<!-- This is not tested because it intentionally does not compile. -->

<Listing number="17-19" caption="Definire la firma di `timeout`" file-name="src/main.rs">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch17-async-await/listing-17-19/src/main.rs:declaration}}
```

</Listing>

Questo soddisfa i nostri obiettivi per i tipi. Ora pensiamo al _comportamento_ di cui abbiamo bisogno: vogliamo far gareggiare il future passato contro la durata. Possiamo usare `trpl::sleep` per creare un future timer dalla durata, e usare `trpl::select` per eseguire quel timer con il future che il chiamante passa.

Nella Listing 17-20, implementiamo `timeout` facendo match sul risultato dell'attesa di `trpl::select`.

<Listing number="17-20" caption="Definire `timeout` con `select` e `sleep`" file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch17-async-await/listing-17-20/src/main.rs:implementation}}
```

</Listing>

L'implementazione di `trpl::select` non è equa: interroga sempre gli argomenti nell'ordine in cui vengono passati (altre implementazioni di `select` sceglieranno casualmente quale argomento interrogare per primo). Quindi, passiamo `future_to_try` a `select` per primo in modo che abbia la possibilità di completarsi anche se `max_time` è una durata molto breve. Se `future_to_try` finisce per primo, `select` restituirà `Left` con l'output di `future_to_try`. Se `timer` finisce per primo, `select` restituirà `Right` con l'output del timer, che è `()`.

Se `future_to_try` ha successo e otteniamo un `Left(output)`, restituiamo `Ok(output)`. Se il timer di sleep scade invece e otteniamo un `Right(())`, ignoriamo il `()` con `_` e restituiamo `Err(max_time)`.

Con ciò, abbiamo un `timeout` funzionante costruito da due altri helper async. Se eseguiamo il nostro codice, stamperà la modalità di fallimento dopo il timeout:

```text
Failed after 2 seconds
```

Poiché i future si compongono con altri future, puoi costruire strumenti davvero potenti usando blocchi da costruzione async più piccoli. Ad esempio, puoi usare questo stesso approccio per combinare timeout con tentativi ripetuti, e a loro volta usarli con operazioni come le chiamate di rete (come quelle nella Listing 17-5).

In pratica, lavorerai solitamente direttamente con `async` e `await`, e in secondo luogo con funzioni come `select` e macro come la macro `join!` per controllare come vengono eseguiti i future più esterni.

Abbiamo ora visto diversi modi per lavorare con più future contemporaneamente. Successivamente, esamineremo come possiamo lavorare con più future in una sequenza nel tempo con gli _stream_.

{{#quiz ../quizzes/async-03-more-futures.toml}}

[async-program]: ch17-01-futures-and-syntax.html#our-first-async-program
