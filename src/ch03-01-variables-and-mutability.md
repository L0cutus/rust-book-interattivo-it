## Variabili e mutabilità {#variables-and-mutability}

Come menzionato nella sezione [“Memorizzare valori con le variabili”][storing-values-with-variables]<!-- ignore -->, per impostazione predefinita le variabili sono immutabili. Questo è uno dei tanti segnali che Rust ti dà per scrivere il tuo codice in modo da sfruttare la sicurezza e la facile concorrenza offerte da Rust. Tuttavia, hai comunque la possibilità di rendere le tue variabili mutabili. Esploriamo come e perché Rust ti incoraggia a preferire l'immutabilità e perché a volte potresti voler optare per il contrario.

Quando una variabile è immutabile, una volta che un valore è associato a un nome, non puoi cambiare quel valore. Per illustrare questo, genera un nuovo progetto chiamato _variables_ nella tua directory _projects_ usando `cargo new variables`.

Poi, nella tua nuova directory _variables_, apri _src/main.rs_ e sostituisci il suo codice con il seguente codice, che per ora non compilerà:

<span class="filename">Nome file: src/main.rs</span>

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-01-variables-are-immutable/src/main.rs}}
```

Salva ed esegui il programma usando `cargo run`. Dovresti ricevere un messaggio di errore relativo a un errore di immutabilità, come mostrato in questo output:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-01-variables-are-immutable/output.txt}}
```

Questo esempio mostra come il compilatore ti aiuta a trovare errori nei tuoi programmi. Gli errori del compilatore possono essere frustranti, ma in realtà significano solo che il tuo programma non sta ancora facendo in modo sicuro ciò che vuoi che faccia; _non_ significano che non sei un buon programmatore! Anche i Rustacean esperti ricevono errori del compilatore.

Hai ricevuto il messaggio di errore `` cannot assign twice to immutable variable `x` `` perché hai provato ad assegnare un secondo valore alla variabile immutabile `x`.

È importante ricevere errori in fase di compilazione quando tentiamo di cambiare un valore designato come immutabile, perché proprio questa situazione può portare a bug. Se una parte del nostro codice opera assumendo che un valore non cambierà mai e un'altra parte del nostro codice cambia quel valore, è possibile che la prima parte del codice non faccia ciò per cui è stata progettata. La causa di questo tipo di bug può essere difficile da rintracciare a posteriori, soprattutto quando la seconda parte del codice cambia il valore solo _a volte_. Il compilatore Rust garantisce che quando affermi che un valore non cambierà, non cambierà davvero, quindi non devi tenerne traccia tu stesso. Il tuo codice è quindi più facile da ragionare.

Ma la mutabilità può essere molto utile e può rendere il codice più comodo da scrivere. Sebbene le variabili siano immutabili per impostazione predefinita, puoi renderle mutabili aggiungendo `mut` davanti al nome della variabile, come hai fatto nel [Capitolo 2][storing-values-with-variables]<!-- ignore -->. Aggiungere `mut` comunica anche l'intenzione ai futuri lettori del codice, indicando che altre parti del codice cambieranno il valore di questa variabile.

Ad esempio, modifichiamo _src/main.rs_ nel seguente modo:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-02-adding-mut/src/main.rs}}
```

Quando eseguiamo il programma ora, otteniamo questo:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-02-adding-mut/output.txt}}
```

Ci è permesso cambiare il valore associato a `x` da `5` a `6` quando viene usato `mut`. In definitiva, decidere se usare la mutabilità o meno dipende da te e da ciò che ritieni più chiaro in quella particolare situazione.

{{#quiz ../quizzes/ch03-01-variables-and-mutability-sec1-variables.toml}}

<!-- Vecchie intestazioni. Non rimuovere o i link potrebbero rompersi. -->
<a id="constants"></a>

### Dichiarare costanti {#declaring-constants}

Come le variabili immutabili, le _costanti_ sono valori associati a un nome a cui non è permesso cambiare, ma ci sono alcune differenze tra costanti e variabili.

Innanzitutto, non ti è permesso usare `mut` con le costanti. Le costanti non sono solo immutabili per impostazione predefinita: sono sempre immutabili. Dichiarare le costanti usando la parola chiave `const` invece della parola chiave `let`, e il tipo del valore _deve_ essere annotato. Tratteremo i tipi e le annotazioni di tipo nella prossima sezione, [“Tipi di dati”][data-types]<!-- ignore -->, quindi non preoccuparti dei dettagli per ora. Sappi solo che devi sempre annotare il tipo.

Le costanti possono essere dichiarate in qualsiasi ambito (scope), incluso l'ambito globale, il che le rende utili per valori che molte parti del codice devono conoscere.

L'ultima differenza è che le costanti possono essere impostate solo su un'espressione costante, non sul risultato di un valore che potrebbe essere calcolato solo a runtime.

Ecco un esempio di dichiarazione di una costante:

```rust
const THREE_HOURS_IN_SECONDS: u32 = 60 * 60 * 3;
```

Il nome della costante è `THREE_HOURS_IN_SECONDS` e il suo valore è impostato sul risultato della moltiplicazione di 60 (il numero di secondi in un minuto) per 60 (il numero di minuti in un'ora) per 3 (il numero di ore che vogliamo contare in questo programma). La convenzione di denominazione di Rust per le costanti è usare tutte le lettere maiuscole con underscore tra le parole. Il compilatore è in grado di valutare un insieme limitato di operazioni in fase di compilazione, il che ci permette di scegliere di scrivere questo valore in un modo più facile da capire e verificare, piuttosto che impostare questa costante sul valore 10.800. Vedi la [sezione della Rust Reference sulla valutazione delle costanti][const-eval] per maggiori informazioni su quali operazioni possono essere usate quando si dichiarano costanti.

Le costanti sono valide per l'intera durata di esecuzione di un programma, all'interno dell'ambito in cui sono state dichiarate. Questa proprietà rende le costanti utili per valori nel dominio della tua applicazione di cui più parti del programma potrebbero dover essere a conoscenza, come il numero massimo di punti che un giocatore di un gioco può guadagnare, o la velocità della luce.

Dare nomi alle valori hardcoded usati in tutto il tuo programma come costanti è utile per trasmettere il significato di quel valore ai futuri manutentori del codice. Aiuta anche ad avere un solo posto nel tuo codice che dovresti cambiare se il valore hardcoded dovesse essere aggiornato in futuro.

{{#quiz ../quizzes/ch03-01-variables-and-mutability-sec2-constants.toml}}

### Shadowing {#shadowing}

Come hai visto nel tutorial del gioco per indovinare il numero nel [Capitolo 2][comparing-the-guess-to-the-secret-number]<!-- ignore -->, puoi dichiarare una nuova variabile con lo stesso nome di una variabile precedente. I Rustacean dicono che la prima variabile è _oscurata_ (shadowed) dalla seconda, il che significa che la seconda variabile è quella che il compilatore vedrà quando usi il nome della variabile. In effetti, la seconda variabile oscura la prima, prendendo a sé qualsiasi uso del nome della variabile finché non viene essa stessa oscurata o l'ambito non termina. Possiamo oscurare una variabile usando lo stesso nome della variabile e ripetendo l'uso della parola chiave `let` come segue:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-03-shadowing/src/main.rs}}
```

Questo programma associa prima `x` a un valore di `5`. Poi, crea una nuova variabile `x` ripetendo `let x =`, prendendo il valore originale e aggiungendo `1` in modo che il valore di `x` sia `6`. Poi, all'interno di un ambito interno creato con le parentesi graffe, la terza istruzione `let` oscura anche `x` e crea una nuova variabile, moltiplicando il valore precedente per `2` per dare a `x` un valore di `12`. Quando quell'ambito termina, l'oscuramento interno finisce e `x` torna a essere `6`. Quando eseguiamo questo programma, produrrà il seguente output:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-03-shadowing/output.txt}}
```

Lo shadowing è diverso dal marcare una variabile come `mut` perché otterremo un errore in fase di compilazione se proviamo accidentalmente a riassegnare a questa variabile senza usare la parola chiave `let`. Usando `let`, possiamo eseguire alcune trasformazioni su un valore ma avere la variabile immutabile dopo che quelle trasformazioni sono state completate.

L'altra differenza tra `mut` e shadowing è che, poiché stiamo effettivamente creando una nuova variabile quando usiamo di nuovo la parola chiave `let`, possiamo cambiare il tipo del valore ma riutilizzare lo stesso nome. Ad esempio, supponiamo che il nostro programma chieda a un utente di mostrare quanti spazi vuole tra un certo testo inserendo caratteri di spazio, e poi vogliamo memorizzare quell'input come un numero:

```rust
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-04-shadowing-can-change-types/src/main.rs:here}}
```

La prima variabile `spaces` è di tipo stringa, e la seconda variabile `spaces` è di tipo numerico. Lo shadowing ci risparmia quindi dall'inventare nomi diversi, come `spaces_str` e `spaces_num`; invece, possiamo riutilizzare il nome più semplice `spaces`. Tuttavia, se proviamo a usare `mut` per questo, come mostrato qui, otterremo un errore in fase di compilazione:

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch03-common-programming-concepts/no-listing-05-mut-cant-change-types/src/main.rs:here}}
```

L'errore dice che non ci è permesso mutare il tipo di una variabile:

```console
{{#include ../listings/ch03-common-programming-concepts/no-listing-05-mut-cant-change-types/output.txt}}
```

Ora che abbiamo esplorato come funzionano le variabili, diamo un'occhiata ad altri tipi di dati che possono avere.

{{#quiz ../quizzes/ch03-01-variables-and-mutability-sec3-shadowing.toml}}

[comparing-the-guess-to-the-secret-number]: ch02-00-guessing-game-tutorial.html#comparing-the-guess-to-the-secret-number
[data-types]: ch03-02-data-types.html#data-types
[storing-values-with-variables]: ch02-00-guessing-game-tutorial.html#storing-values-with-variables
[const-eval]: https://doc.rust-lang.org/reference/const_eval.html
