<!-- Old headings. Do not remove or links may break. -->
<a id="developing-the-librarys-functionality-with-test-driven-development"></a>

## Aggiungere funzionalità con lo sviluppo guidato dai test {#adding-functionality-with-test-driven-development}

Ora che abbiamo la logica di ricerca in _src/lib.rs_ separata dalla funzione
`main`, è molto più facile scrivere test per la funzionalità principale del
nostro codice. Possiamo chiamare le funzioni direttamente con vari argomenti e
controllare i valori restituiti senza dover chiamare il nostro binario dalla
riga di comando.

In questa sezione, aggiungeremo la logica di ricerca al programma `minigrep`
utilizzando il processo di sviluppo guidato dai test (TDD) con i seguenti
passaggi:

1. Scrivi un test che fallisce ed eseguilo per assicurarti che fallisca per la
   ragione che ti aspetti.
2. Scrivi o modifica solo il codice necessario per far passare il nuovo test.
3. Ristruttura il codice appena aggiunto o modificato e assicurati che i test
   continuino a passare.
4. Ripeti dal passaggio 1!

Sebbene sia solo uno dei molti modi per scrivere software, il TDD può aiutare a
guidare il design del codice. Scrivere il test prima di scrivere il codice che
lo fa passare aiuta a mantenere un'elevata copertura dei test durante tutto il
processo.

Svilupperemo l'implementazione della funzionalità che effettuerà effettivamente
la ricerca della stringa di query nel contenuto del file e produrrà un elenco
di righe che corrispondono alla query. Aggiungeremo questa funzionalità in una
funzione chiamata `search`.

### Scrivere un test che fallisce {#writing-a-failing-test}

In _src/lib.rs_, aggiungeremo un modulo `tests` con una funzione di test, come
abbiamo fatto nel [Capitolo 11][ch11-anatomy]<!-- ignore -->. La funzione di
test specifica il comportamento che vogliamo che la funzione `search` abbia:
prenderà una query e il testo da cercare, e restituirà solo le righe del testo
che contengono la query. La Lista 12-15 mostra questo test.

<Listing number="12-15" file-name="src/lib.rs" caption="Creare un test fallito per la funzione `search` per la funzionalità che vorremmo avere">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-15/src/lib.rs:here}}
```

</Listing>

Questo test cerca la stringa `"duct"`. Il testo che stiamo cercando è composto
da tre righe, solo una delle quali contiene `"duct"` (nota che la barra
rovescia dopo la doppia virgoletta iniziale dice a Rust di non inserire un
carattere di nuova riga all'inizio del contenuto di questa stringa letterale).
Affermiamo che il valore restituito dalla funzione `search` contiene solo la
riga che ci aspettiamo.

Se eseguiamo questo test, attualmente fallirà perché la macro `unimplemented!`
va in panico con il messaggio "not implemented". In conformità con i principi
del TDD, faremo un piccolo passo aggiungendo solo il codice necessario per far
sì che il test non vada in panico quando chiama la funzione, definendo la
funzione `search` in modo che restituisca sempre un vettore vuoto, come
mostrato nella Lista 12-16. Quindi, il test dovrebbe compilarsi e fallire
perché un vettore vuoto non corrisponde a un vettore contenente la riga `"safe,
fast, productive."`.

<Listing number="12-16" file-name="src/lib.rs" caption="Definire solo il necessario della funzione `search` in modo che chiamarla non vada in panico">

```rust,noplayground
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-16/src/lib.rs:here}}
```

</Listing>

Ora discutiamo perché dobbiamo definire un lifetime esplicito `'a` nella firma
di `search` e usare quel lifetime con l'argomento `contents` e il valore
restituito. Ricorda nel [Capitolo 10][ch10-lifetimes]<!-- ignore --> che i
parametri di lifetime specificano quale lifetime dell'argomento è collegato al
lifetime del valore restituito. In questo caso, indichiamo che il vettore
restituito dovrebbe contenere slice di stringhe che fanno riferimento a slice
dell'argomento `contents` (anziché dell'argomento `query`).

In altre parole, diciamo a Rust che i dati restituiti dalla funzione `search`
vivranno finché vivono i dati passati alla funzione `search` nell'argomento
`contents`. Questo è importante! I dati referenziati _da_ una slice devono
essere validi affinché il riferimento sia valido; se il compilatore assume che
stiamo creando slice di stringhe di `query` anziché di `contents`, farà i suoi
controlli di sicurezza in modo errato.

Se dimentichiamo le annotazioni di lifetime e proviamo a compilare questa
funzione, otterremo questo errore:

```console
{{#include ../listings/ch12-an-io-project/output-only-02-missing-lifetimes/output.txt}}
```

Rust non può sapere quale dei due parametri ci serve per l'output, quindi
dobbiamo dirglielo esplicitamente. Nota che il testo di aiuto suggerisce di
specificare lo stesso parametro di lifetime per tutti i parametri e il tipo di
output, il che è errato! Poiché `contents` è il parametro che contiene tutto il
nostro testo e vogliamo restituire le parti di quel testo che corrispondono,
sappiamo che `contents` è l'unico parametro che dovrebbe essere collegato al
valore restituito usando la sintassi dei lifetime.

Altri linguaggi di programmazione non richiedono di collegare gli argomenti ai
valori restituiti nella firma, ma questa pratica diventerà più facile col tempo.
Potresti voler confrontare questo esempio con gli esempi nella sezione
["Validare i riferimenti con i lifetime"][validating-references-with-lifetimes]<!-- ignore -->
nel Capitolo 10.

### Scrivere codice per far passare il test {#writing-code-to-pass-the-test}

Attualmente, il nostro test fallisce perché restituiamo sempre un vettore vuoto.
Per correggere questo e implementare `search`, il nostro programma deve seguire
questi passaggi:

1. Iterare attraverso ogni riga del contenuto.
2. Controllare se la riga contiene la nostra stringa di query.
3. Se sì, aggiungerla all'elenco dei valori che stiamo restituendo.
4. Se no, non fare nulla.
5. Restituire l'elenco dei risultati che corrispondono.

Affrontiamo ogni passaggio, iniziando con l'iterazione attraverso le righe.

#### Iterare attraverso le righe con il metodo `lines` {#iterating-through-lines-with-the-lines-method}

Rust ha un metodo utile per gestire l'iterazione riga per riga delle stringhe,
chiamato convenientemente `lines`, che funziona come mostrato nella Lista 12-17.
Nota che questo non compilerà ancora.

<Listing number="12-17" file-name="src/lib.rs" caption="Iterare attraverso ogni riga in `contents`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-17/src/lib.rs:here}}
```

</Listing>

Il metodo `lines` restituisce un iteratore. Parleremo degli iteratori in
dettaglio nel [Capitolo 13][ch13-iterators]<!-- ignore -->. Ma ricorda che hai
visto questo modo di usare un iteratore nella [Lista 3-5][ch3-iter]<!-- ignore -->,
dove abbiamo usato un ciclo `for` con un iteratore per eseguire del codice su
ogni elemento in una collezione.

#### Cercare la query in ogni riga {#searching-each-line-for-the-query}

Successivamente, controlleremo se la riga corrente contiene la nostra stringa
di query. Fortunatamente, le stringhe hanno un metodo utile chiamato `contains`
che fa questo per noi! Aggiungi una chiamata al metodo `contains` nella
funzione `search`, come mostrato nella Lista 12-18. Nota che questo ancora non
compilerà.

<Listing number="12-18" file-name="src/lib.rs" caption="Aggiungere funzionalità per vedere se la riga contiene la stringa in `query`">

```rust,ignore,does_not_compile
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-18/src/lib.rs:here}}
```

</Listing>

Al momento, stiamo costruendo la funzionalità. Per far compilare il codice,
dobbiamo restituire un valore dal corpo come abbiamo indicato nella firma della
funzione.

#### Memorizzare le righe corrispondenti {#storing-matching-lines}

Per finire questa funzione, abbiamo bisogno di un modo per memorizzare le righe
corrispondenti che vogliamo restituire. Per questo, possiamo creare un vettore
mutabile prima del ciclo `for` e chiamare il metodo `push` per memorizzare una
`line` nel vettore. Dopo il ciclo `for`, restituiamo il vettore, come mostrato
nella Lista 12-19.

<Listing number="12-19" file-name="src/lib.rs" caption="Memorizzare le righe che corrispondono in modo da poterle restituire">

```rust,ignore
{{#rustdoc_include ../listings/ch12-an-io-project/listing-12-19/src/lib.rs:here}}
```

</Listing>

Ora la funzione `search` dovrebbe restituire solo le righe che contengono
`query`, e il nostro test dovrebbe passare. Eseguiamo il test:

```console
{{#include ../listings/ch12-an-io-project/listing-12-19/output.txt}}
```

Il nostro test è passato, quindi sappiamo che funziona!

A questo punto, potremmo considerare opportunità per ristrutturare
l'implementazione della funzione di ricerca mantenendo i test in modo che
passino per mantenere la stessa funzionalità. Il codice nella funzione di
ricerca non è troppo male, ma non sfrutta alcune utili funzionalità degli
iteratori. Torneremo a questo esempio nel [Capitolo 13][ch13-iterators]<!-- ignore -->,
dove esploreremo gli iteratori in dettaglio e vedremo come migliorarlo.

Ora l'intero programma dovrebbe funzionare! Proviamolo, prima con una parola
che dovrebbe restituire esattamente una riga dalla poesia di Emily Dickinson:
_frog_.

```console
{{#include ../listings/ch12-an-io-project/no-listing-02-using-search-in-run/output.txt}}
```

Fantastico! Ora proviamo una parola che corrisponderà a più righe, come _body_:

```console
{{#include ../listings/ch12-an-io-project/output-only-03-multiple-matches/output.txt}}
```

E infine, assicuriamoci di non ottenere alcuna riga quando cerchiamo una parola
che non è presente nella poesia, come _monomorphization_:

```console
{{#include ../listings/ch12-an-io-project/output-only-04-no-matches/output.txt}}
```

Eccellente! Abbiamo costruito la nostra versione mini di un classico strumento
e abbiamo imparato molto su come strutturare le applicazioni. Abbiamo anche
imparato qualcosa sull'input e output dei file, sui lifetime, sui test e
sull'analisi della riga di comando.

Per completare questo progetto, dimostreremo brevemente come lavorare con le
variabili d'ambiente e come stampare sull'errore standard, entrambi utili
quando si scrivono programmi da riga di comando.

[validating-references-with-lifetimes]: ch10-03-lifetime-syntax.html#validating-references-with-lifetimes
[ch11-anatomy]: ch11-01-writing-tests.html#the-anatomy-of-a-test-function
[ch10-lifetimes]: ch10-03-lifetime-syntax.html
[ch3-iter]: ch03-05-control-flow.html#looping-through-a-collection-with-for
[ch13-iterators]: ch13-02-iterators.html
