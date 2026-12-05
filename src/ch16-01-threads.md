## Eseguire codice simultaneamente con i thread {#using-threads-to-run-code-simultaneously}

Nella maggior parte dei sistemi operativi attuali, il codice di un programma eseguito viene eseguito in un _processo_, e il sistema operativo gestisce più processi contemporaneamente. All'interno di un programma, puoi anche avere parti indipendenti che vengono eseguite simultaneamente. Le funzionalità che eseguono queste parti indipendenti sono chiamate _thread_. Ad esempio, un server web potrebbe avere più thread in modo da poter rispondere a più di una richiesta contemporaneamente.

Dividere il calcolo del tuo programma in più thread per eseguire più attività contemporaneamente può migliorare le prestazioni, ma aggiunge anche complessità. Poiché i thread possono essere eseguiti simultaneamente, non c'è alcuna garanzia intrinseca sull'ordine in cui le parti del tuo codice su thread diversi verranno eseguite. Questo può portare a problemi, come:

- Condizioni di gara (race conditions), in cui i thread accedono a dati o risorse in un ordine incoerente
- Deadlock, in cui due thread sono in attesa l'uno dell'altro, impedendo a entrambi i thread di continuare
- Bug che si verificano solo in determinate situazioni e sono difficili da riprodurre e correggere in modo affidabile

Rust cerca di mitigare gli effetti negativi dell'uso dei thread, ma la programmazione in un contesto multithread richiede comunque un'attenta riflessione e richiede una struttura del codice diversa da quella dei programmi che vengono eseguiti in un singolo thread.

I linguaggi di programmazione implementano i thread in diversi modi e molti sistemi operativi forniscono un'API che il linguaggio di programmazione può chiamare per creare nuovi thread. La libreria standard di Rust utilizza un modello di implementazione dei thread _1:1_, in cui un programma utilizza un thread del sistema operativo per ogni thread del linguaggio. Esistono crate che implementano altri modelli di threading che fanno diverse scelte di compromesso rispetto al modello 1:1. (Il sistema async di Rust, che vedremo nel prossimo capitolo, fornisce un altro approccio alla concorrenza.)

### Creare un nuovo thread con `spawn` {#creating-a-new-thread-with-spawn}

Per creare un nuovo thread, chiamiamo la funzione `thread::spawn` e le passiamo una closure (abbiamo parlato delle closure nel Capitolo 13) contenente il codice che vogliamo eseguire nel nuovo thread. L'esempio nella Lista 16-1 stampa del testo dal thread principale e altro testo da un nuovo thread.

<Listing number="16-1" file-name="src/main.rs" caption="Creare un nuovo thread per stampare una cosa mentre il thread principale stampa qualcos'altro">

```rust
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-01/src/main.rs}}
```

</Listing>

Nota che quando il thread principale di un programma Rust termina, tutti i thread generati vengono chiusi, indipendentemente dal fatto che abbiano finito di essere eseguiti. L'output di questo programma potrebbe essere leggermente diverso ogni volta, ma assomiglierà al seguente:

<!-- Not extracting output because changes to this output aren't significant;
the changes are likely to be due to the threads running differently rather than
changes in the compiler -->

```text
hi number 1 from the main thread!
hi number 1 from the spawned thread!
hi number 2 from the main thread!
hi number 2 from the spawned thread!
hi number 3 from the main thread!
hi number 3 from the spawned thread!
hi number 4 from the main thread!
hi number 4 from the spawned thread!
hi number 5 from the spawned thread!
```

Le chiamate a `thread::sleep` forzano un thread a fermare la sua esecuzione per una breve durata, consentendo a un thread diverso di essere eseguito. I thread probabilmente si alterneranno, ma non è garantito: dipende da come il tuo sistema operativo pianifica i thread. In questa esecuzione, il thread principale ha stampato per primo, anche se l'istruzione di stampa del thread generato appare per prima nel codice. E anche se abbiamo detto al thread generato di stampare fino a quando `i` è `9`, è arrivato solo a `5` prima che il thread principale si chiudesse.

Se esegui questo codice e vedi solo l'output dal thread principale, o non vedi alcuna sovrapposizione, prova ad aumentare i numeri negli intervalli per creare più opportunità per il sistema operativo di passare da un thread all'altro.

<!-- Old headings. Do not remove or links may break. -->

<a id="waiting-for-all-threads-to-finish-using-join-handles"></a>

### Aspettare che tutti i thread finiscano {#waiting-for-all-threads-to-finish}

Il codice nella Lista 16-1 non solo ferma prematuramente il thread generato la maggior parte delle volte a causa della fine del thread principale, ma poiché non c'è garanzia sull'ordine in cui i thread vengono eseguiti, non possiamo nemmeno garantire che il thread generato venga eseguito affatto!

Possiamo risolvere il problema del thread generato che non viene eseguito o che termina prematuramente salvando il valore restituito di `thread::spawn` in una variabile. Il tipo restituito di `thread::spawn` è `JoinHandle<T>`. Un `JoinHandle<T>` è un valore posseduto che, quando chiamiamo il metodo `join` su di esso, attenderà che il suo thread finisca. La Lista 16-2 mostra come usare il `JoinHandle<T>` del thread che abbiamo creato nella Lista 16-1 e come chiamare `join` per assicurarci che il thread generato finisca prima che `main` esca.

<Listing number="16-2" file-name="src/main.rs" caption="Saving a `JoinHandle<T>` da `thread::spawn` per garantire che il thread venga eseguito fino al completamento">

```rust
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-02/src/main.rs}}
```

</Listing>

Chiamare `join` sull'handle blocca il thread attualmente in esecuzione fino a quando il thread rappresentato dall'handle termina. _Bloccare_ un thread significa che a quel thread viene impedito di eseguire lavoro o di uscire. Poiché abbiamo messo la chiamata a `join` dopo il ciclo `for` del thread principale, eseguire la Lista 16-2 dovrebbe produrre un output simile a questo:

<!-- Not extracting output because changes to this output aren't significant;
the changes are likely to be due to the threads running differently rather than
changes in the compiler -->

```text
hi number 1 from the main thread!
hi number 2 from the main thread!
hi number 1 from the spawned thread!
hi number 3 from the main thread!
hi number 2 from the spawned thread!
hi number 4 from the main thread!
hi number 3 from the spawned thread!
hi number 4 from the spawned thread!
hi number 5 from the spawned thread!
hi number 6 from the spawned thread!
hi number 7 from the spawned thread!
hi number 8 from the spawned thread!
hi number 9 from the spawned thread!
```

I due thread continuano ad alternarsi, ma il thread principale aspetta a causa della chiamata a `handle.join()` e non termina finché il thread generato non è finito.

Ma vediamo cosa succede quando invece spostiamo `handle.join()` prima del ciclo `for` in `main`, come questo:

<Listing file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch16-fearless-concurrency/no-listing-01-join-too-early/src/main.rs}}
```

</Listing>

Il thread principale aspetterà che il thread generato finisca e poi eseguirà il suo ciclo `for`, quindi l'output non sarà più interlacciato, come mostrato qui:

<!-- Not extracting output because changes to this output aren't significant;
the changes are likely to be due to the threads running differently rather than
changes in the compiler -->

```text
hi number 1 from the spawned thread!
hi number 2 from the spawned thread!
hi number 3 from the spawned thread!
hi number 4 from the spawned thread!
hi number 5 from the spawned thread!
hi number 6 from the spawned thread!
hi number 7 from the spawned thread!
hi number 8 from the spawned thread!
hi number 9 from the spawned thread!
hi number 1 from the main thread!
hi number 2 from the main thread!
hi number 3 from the main thread!
hi number 4 from the main thread!
```

Piccoli dettagli, come dove viene chiamato `join`, possono influenzare se i tuoi thread vengono eseguiti o meno contemporaneamente.

### Usare closure `move` con i thread {#using-move-closures-with-threads}

Useremo spesso la parola chiave `move` con le closure passate a `thread::spawn` perché la closure assumerà quindi l'ownership dei valori che usa dall'ambiente, trasferendo così l'ownership di quei valori da un thread a un altro. In ["Catturare riferimenti o spostare l'ownership"][capture]<!-- ignore --> nel Capitolo 13, abbiamo discusso `move` nel contesto delle closure. Ora ci concentreremo di più sull'interazione tra `move` e `thread::spawn`.

Nota nella Lista 16-1 che la closure che passiamo a `thread::spawn` non accetta argomenti: non stiamo usando alcun dato dal thread principale nel codice del thread generato. Per usare i dati del thread principale nel thread generato, la closure del thread generato deve catturare i valori di cui ha bisogno. La Lista 16-3 mostra un tentativo di creare un vettore nel thread principale e usarlo nel thread generato. Tuttavia, questo non funzionerà ancora, come vedrai tra un momento.

<Listing number="16-3" file-name="src/main.rs" caption="Tentativo di usare un vettore creato dal thread principale in un altro thread">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-03/src/main.rs}}
```

</Listing>

La closure usa `v`, quindi catturerà `v` e lo renderà parte dell'ambiente della closure. Poiché `thread::spawn` esegue questa closure in un nuovo thread, dovremmo essere in grado di accedere a `v` all'interno di quel nuovo thread. Ma quando compiliamo questo esempio, otteniamo il seguente errore:

```console
{{#include ../listings/ch16-fearless-concurrency/listing-16-03/output.txt}}
```

Rust _deduce_ come catturare `v`, e poiché `println!` ha bisogno solo di un riferimento a `v`, la closure cerca di prendere in prestito `v`. Tuttavia, c'è un problema: Rust non può dire quanto a lungo il thread generato verrà eseguito, quindi non sa se il riferimento a `v` sarà sempre valido.

La Lista 16-4 fornisce uno scenario in cui è più probabile che ci sia un riferimento a `v` che non sarà valido.

<Listing number="16-4" file-name="src/main.rs" caption="Un thread con una closure che tenta di catturare un riferimento a `v` da un thread principale che scarta `v`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-04/src/main.rs}}
```

</Listing>

Se Rust ci permettesse di eseguire questo codice, c'è la possibilità che il thread generato venga immediatamente messo in background senza essere eseguito affatto. Il thread generato ha un riferimento a `v` al suo interno, ma il thread principale scarta immediatamente `v`, usando la funzione `drop` di cui abbiamo parlato nel Capitolo 15. Quindi, quando il thread generato inizia a essere eseguito, `v` non è più valido, quindi anche un riferimento ad esso non è valido. Oh no!

Per correggere l'errore del compilatore nella Lista 16-3, possiamo usare il consiglio del messaggio di errore:

<!-- manual-regeneration
after automatic regeneration, look at listings/ch16-fearless-concurrency/listing-16-03/output.txt and copy the relevant part
-->

```text
help: to force the closure to take ownership of `v` (and any other referenced variables), use the `move` keyword
  |
6 |     let handle = thread::spawn(move || {
  |                                ++++
```

Aggiungendo la parola chiave `move` prima della closure, forziamo la closure ad assumere l'ownership dei valori che sta usando piuttosto che permettere a Rust di dedurre che dovrebbe prendere in prestito i valori. La modifica alla Lista 16-3 mostrata nella Lista 16-5 verrà compilata ed eseguita come intendiamo.

<Listing number="16-5" file-name="src/main.rs" caption="Usare la parola chiave `move` per forzare una closure ad assumere l'ownership dei valori che usa">

```rust
{{#rustdoc_include ../listings/ch16-fearless-concurrency/listing-16-05/src/main.rs}}
```

</Listing>

Potremmo essere tentati di provare la stessa cosa per correggere il codice nella Lista 16-4 dove il thread principale ha chiamato `drop` usando una closure `move`. Tuttavia, questa correzione non funzionerà perché ciò che la Lista 16-4 sta cercando di fare non è consentito per un motivo diverso. Se aggiungessimo `move` alla closure, sposteremmo `v` nell'ambiente della closure e non potremmo più chiamare `drop` su di esso nel thread principale. Otterremmo invece questo errore del compilatore:

```console
{{#include ../listings/ch16-fearless-concurrency/output-only-01-move-drop/output.txt}}
```

Le regole di ownership di Rust ci hanno salvato di nuovo! Abbiamo ottenuto un errore dal codice nella Lista 16-3 perché Rust era conservativo e prendeva in prestito solo `v` per il thread, il che significava che il thread principale poteva teoricamente invalidare il riferimento del thread generato. Dicendo a Rust di spostare l'ownership di `v` nel thread generato, garantiamo a Rust che il thread principale non userà più `v`. Se modifichiamo la Lista 16-4 nello stesso modo, stiamo violando le regole di ownership quando proviamo a usare `v` nel thread principale. La parola chiave `move` sovrascrive il default conservativo di Rust di prendere in prestito; non ci permette di violare le regole di ownership.

Ora che abbiamo trattato cosa sono i thread e i metodi forniti dall'API dei thread, diamo un'occhiata ad alcune situazioni in cui possiamo usare i thread.

{{#quiz ../quizzes/ch16-01-threads.toml}}

[capture]: ch13-01-closures.html#capturing-references-or-moving-ownership
