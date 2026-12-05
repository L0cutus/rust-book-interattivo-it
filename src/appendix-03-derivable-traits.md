## Appendice C: Trait derivabili {#appendix-c-derivable-traits}

In vari punti del libro, abbiamo discusso dell'attributo `derive`, che puoi applicare alla definizione di una struct o di un enum. L'attributo `derive` genera codice che implementa un trait con la sua implementazione predefinita sul tipo che hai annotato con la sintassi `derive`.

In questo appendice, forniamo un riferimento di tutti i trait della libreria standard che puoi usare con `derive`. Ogni sezione copre:

- Quali operatori e metodi abilita la derivazione di questo trait
- Cosa fa l'implementazione del trait fornita da `derive`
- Cosa significa implementare il trait per il tipo
- Le condizioni in cui ti è consentito o non consentito implementare il trait
- Esempi di operazioni che richiedono il trait

Se desideri un comportamento diverso da quello fornito dall'attributo `derive`, consulta la [documentazione della libreria standard](../std/index.html)<!-- ignore --> per ogni trait per i dettagli su come implementarli manualmente.

I trait elencati qui sono gli unici definiti dalla libreria standard che possono essere implementati sui tuoi tipi usando `derive`. Altri trait definiti nella libreria standard non hanno un comportamento predefinito sensato, quindi sta a te implementarli nel modo che ha senso per ciò che stai cercando di realizzare.

Un esempio di un trait che non può essere derivato è `Display`, che gestisce la formattazione per gli utenti finali. Dovresti sempre considerare il modo appropriato per visualizzare un tipo a un utente finale. Quali parti del tipo dovrebbe essere consentito all'utente finale di vedere? Quali parti troverebbe rilevanti? Quale formato dei dati sarebbe più rilevante per loro? Il compilatore Rust non ha questa intuizione, quindi non può fornirti un comportamento predefinito appropriato.

L'elenco dei trait derivabili fornito in questo appendice non è esaustivo: le librerie possono implementare `derive` per i propri trait, rendendo l'elenco dei trait con cui puoi usare `derive` davvero aperto. L'implementazione di `derive` comporta l'uso di una macro procedurale, che è trattata nella sezione ["Macro `derive` personalizzate"][custom-derive-macros]<!-- ignore --> nel Capitolo 20.

### `Debug` per l'output del programmatore {#debug-for-programmer-output}

Il trait `Debug` abilita la formattazione di debug nelle stringhe di formattazione, che indichi aggiungendo `:?` all'interno dei segnaposto `{}`.

Il trait `Debug` ti consente di stampare istanze di un tipo a scopo di debug, così tu e altri programmatori che utilizzano il tuo tipo potete ispezionare un'istanza in un particolare punto dell'esecuzione di un programma.

Il trait `Debug` è richiesto, ad esempio, nell'uso della macro `assert_eq!`. Questa macro stampa i valori delle istanze fornite come argomenti se l'asserzione di uguaglianza fallisce, in modo che i programmatori possano vedere perché le due istanze non erano uguali.

### `PartialEq` ed `Eq` per i confronti di uguaglianza {#partialeq-and-eq-for-equality-comparisons}

Il trait `PartialEq` ti consente di confrontare istanze di un tipo per verificare l'uguaglianza e abilita l'uso degli operatori `==` e `!=`.

Derivare `PartialEq` implementa il metodo `eq`. Quando `PartialEq` è derivato sulle struct, due istanze sono uguali solo se _tutti_ i campi sono uguali, e le istanze non sono uguali se _qualsiasi_ campo non è uguale. Quando derivato sugli enum, ogni variante è uguale a se stessa e non uguale alle altre varianti.

Il trait `PartialEq` è richiesto, ad esempio, nell'uso della macro `assert_eq!`, che deve essere in grado di confrontare due istanze di un tipo per l'uguaglianza.

Il trait `Eq` non ha metodi. Il suo scopo è segnalare che per ogni valore del tipo annotato, il valore è uguale a se stesso. Il trait `Eq` può essere applicato solo ai tipi che implementano anche `PartialEq`, sebbene non tutti i tipi che implementano `PartialEq` possano implementare `Eq`. Un esempio di ciò sono i tipi di numeri in virgola mobile: l'implementazione dei numeri in virgola mobile stabilisce che due istanze del valore non-a-number (`NaN`) non sono uguali tra loro.

Un esempio di quando `Eq` è richiesto è per le chiavi in una `HashMap<K, V>`, affinché la `HashMap<K, V>` possa determinare se due chiavi sono le stesse.

### `PartialOrd` e `Ord` per i confronti di ordinamento {#partialord-and-ord-for-ordering-comparisons}

Il trait `PartialOrd` ti consente di confrontare istanze di un tipo a scopo di ordinamento. Un tipo che implementa `PartialOrd` può essere utilizzato con gli operatori `<`, `>`, `<=` e `>=`. Puoi applicare il trait `PartialOrd` solo ai tipi che implementano anche `PartialEq`.

Derivare `PartialOrd` implementa il metodo `partial_cmp`, che restituisce un `Option<Ordering>` che sarà `None` quando i valori forniti non producono un ordinamento. Un esempio di un valore che non produce un ordinamento, anche se la maggior parte dei valori di quel tipo può essere confrontata, è il valore in virgola mobile `NaN`. Chiamare `partial_cmp` con qualsiasi numero in virgola mobile e il valore in virgola mobile `NaN` restituirà `None`.

Quando derivato sulle struct, `PartialOrd` confronta due istanze confrontando il valore in ogni campo nell'ordine in cui i campi appaiono nella definizione della struct. Quando derivato sugli enum, le varianti dell'enum dichiarate prima nella definizione dell'enum sono considerate minori delle varianti elencate dopo.

Il trait `PartialOrd` è richiesto, ad esempio, per il metodo `gen_range` della crate `rand` che genera un valore casuale nell'intervallo specificato da un'espressione di intervallo.

Il trait `Ord` ti consente di sapere che per qualsiasi due valori del tipo annotato, esisterà un ordinamento valido. Il trait `Ord` implementa il metodo `cmp`, che restituisce un `Ordering` piuttosto che un `Option<Ordering>` perché un ordinamento valido sarà sempre possibile. Puoi applicare il trait `Ord` solo ai tipi che implementano anche `PartialOrd` e `Eq` (e `Eq` richiede `PartialEq`). Quando derivato su struct ed enum, `cmp` si comporta allo stesso modo dell'implementazione derivata per `partial_cmp` con `PartialOrd`.

Un esempio di quando `Ord` è richiesto è quando si memorizzano valori in un `BTreeSet<T>`, una struttura dati che memorizza i dati in base all'ordine di ordinamento dei valori.

### `Clone` e `Copy` per duplicare i valori {#clone-and-copy-for-duplicating-values}

Il trait `Clone` ti consente di creare esplicitamente una copia profonda di un valore, e il processo di duplicazione potrebbe coinvolgere l'esecuzione di codice arbitrario e la copia di dati sull'heap.

Derivare `Clone` implementa il metodo `clone`, che quando implementato per l'intero tipo, chiama `clone` su ciascuna delle parti del tipo. Ciò significa che tutti i campi o i valori nel tipo devono anche implementare `Clone` per derivare `Clone`.

Un esempio di quando `Clone` è richiesto è quando si chiama il metodo `to_vec` su uno slice. Lo slice non possiede le istanze dei tipi che contiene, ma il vettore restituito da `to_vec` dovrà possedere le sue istanze, quindi `to_vec` chiama `clone` su ogni elemento. Pertanto, il tipo memorizzato nello slice deve implementare `Clone`.

Il trait `Copy` ti consente di duplicare un valore copiando solo i bit memorizzati sullo stack; non è necessario alcun codice arbitrario.

Il trait `Copy` non definisce alcun metodo per impedire ai programmatori di sovraccaricare quei metodi e violare l'assunzione che non venga eseguito alcun codice arbitrario. In questo modo, tutti i programmatori possono assumere che copiare un valore sarà molto veloce.

Puoi derivare `Copy` su qualsiasi tipo le cui parti implementano tutte `Copy`. Un tipo che implementa `Copy` deve anche implementare `Clone` perché un tipo che implementa `Copy` ha un'implementazione banale di `Clone` che esegue la stessa attività di `Copy`.

Il trait `Copy` è raramente richiesto; i tipi che implementano `Copy` hanno ottimizzazioni disponibili, il che significa che non devi chiamare `clone`, rendendo il codice più conciso.

Tutto ciò che è possibile con `Copy` puoi anche realizzarlo con `Clone`, ma il codice potrebbe essere più lento o dover usare `clone` in alcuni punti.

### `Hash` per mappare un valore a un valore di dimensione fissa {#hash-for-mapping-a-value-to-a-value-of-fixed-size}

Il trait `Hash` ti consente di prendere un'istanza di un tipo di dimensione arbitraria e mappare quell'istanza a un valore di dimensione fissa usando una funzione hash. Derivare `Hash` implementa il metodo `hash`. L'implementazione derivata del metodo `hash` combina il risultato della chiamata a `hash` su ciascuna delle parti del tipo, il che significa che tutti i campi o i valori devono anche implementare `Hash` per derivare `Hash`.

Un esempio di quando `Hash` è richiesto è nella memorizzazione delle chiavi in una `HashMap<K, V>` per memorizzare i dati in modo efficiente.

### `Default` per i valori predefiniti {#default-for-default-values}

Il trait `Default` ti consente di creare un valore predefinito per un tipo. Derivare `Default` implementa la funzione `default`. L'implementazione derivata della funzione `default` chiama la funzione `default` su ogni parte del tipo, il che significa che tutti i campi o i valori nel tipo devono anche implementare `Default` per derivare `Default`.

La funzione `Default::default` è comunemente usata in combinazione con la sintassi di aggiornamento della struct discussa nella sezione ["Creare istanze da altre istanze con la sintassi di aggiornamento della struct"][creating-instances-from-other-instances-with-struct-update-syntax]<!-- ignore --> nel Capitolo 5. Puoi personalizzare alcuni campi di una struct e poi impostare e usare un valore predefinito per il resto dei campi usando `..Default::default()`.

Il trait `Default` è richiesto quando usi il metodo `unwrap_or_default` su istanze di `Option<T>`, ad esempio. Se l'`Option<T>` è `None`, il metodo `unwrap_or_default` restituirà il risultato di `Default::default` per il tipo `T` memorizzato nell'`Option<T>`.

[creating-instances-from-other-instances-with-struct-update-syntax]: ch05-01-defining-structs.html#creating-instances-from-other-instances-with-struct-update-syntax
[stack-only-data-copy]: ch04-01-what-is-ownership.html#stack-only-data-copy
[variables-and-data-interacting-with-clone]: ch04-01-what-is-ownership.html#variables-and-data-interacting-with-clone
[custom-derive-macros]: ch20-05-macros.html#custom-derive-macros
