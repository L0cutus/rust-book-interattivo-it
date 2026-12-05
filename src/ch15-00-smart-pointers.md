# Smart pointer {#smart-pointers}

Un puntatore è un concetto generale per una variabile che contiene un indirizzo in memoria. Questo indirizzo fa riferimento, o "punta a", ad altri dati. Il tipo di puntatore più comune in Rust è il riferimento, di cui hai letto nel Capitolo 4. I riferimenti sono indicati dal simbolo `&` e prendono in prestito il valore a cui puntano. Non hanno capacità speciali oltre al fatto di riferire i dati e non hanno alcun sovraccarico.

Gli _smart pointer_, invece, sono strutture dati che si comportano come un puntatore ma hanno anche metadati e capacità aggiuntive. Il concetto di smart pointer non è esclusivo di Rust: gli smart pointer hanno avuto origine in C++ ed esistono anche in altri linguaggi. Rust ha una varietà di smart pointer definiti nella libreria standard che forniscono funzionalità oltre a quelle fornite dai riferimenti. Per esplorare il concetto generale, esamineremo alcuni diversi esempi di smart pointer, incluso un tipo di smart pointer a _conteggio dei riferimenti_. Questo puntatore ti consente di consentire ai dati di avere più proprietari tenendo traccia del numero di proprietari e, quando non rimangono più proprietari, pulendo i dati.

In Rust, con il suo concetto di ownership e prestito (borrowing), c'è una differenza aggiuntiva tra riferimenti e smart pointer: mentre i riferimenti prendono solo in prestito i dati, in molti casi gli smart pointer _possiedono_ i dati a cui puntano.

Gli smart pointer sono solitamente implementati utilizzando struct. A differenza di una struct ordinaria, gli smart pointer implementano i trait `Deref` e `Drop`. Il trait `Deref` consente a un'istanza della struct smart pointer di comportarsi come un riferimento in modo da poter scrivere il tuo codice per funzionare sia con i riferimenti che con gli smart pointer. Il trait `Drop` ti consente di personalizzare il codice eseguito quando un'istanza dello smart pointer esce dall'ambito (scope). In questo capitolo, discuteremo entrambi questi trait e dimostreremo perché sono importanti per gli smart pointer.

Dato che il pattern smart pointer è un pattern di progettazione generale usato frequentemente in Rust, questo capitolo non tratterà ogni smart pointer esistente. Molte librerie hanno i propri smart pointer e puoi persino scriverne di tuoi. Tratteremo gli smart pointer più comuni nella libreria standard:

- `Box<T>`, per allocare valori sull'heap
- `Rc<T>`, un tipo a conteggio dei riferimenti che abilita la proprietà multipla
- `Ref<T>` e `RefMut<T>`, accessibili tramite `RefCell<T>`, un tipo che impone le regole del prestito a runtime invece che a tempo di compilazione

Inoltre, tratteremo il pattern di _mutabilità interna_ in cui un tipo immutabile espone un'API per mutare un valore interno. Discuteremo anche i cicli di riferimento: come possono causare perdite di memoria e come prevenirli.

Iniziamo!
