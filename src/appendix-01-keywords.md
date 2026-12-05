## Appendice A: Parole chiave {#appendix-a-keywords}

I seguenti elenchi contengono parole chiave riservate per l'uso attuale o futuro da parte del linguaggio Rust. Di conseguenza, non possono essere utilizzate come identificatori (tranne che come identificatori raw, come discusso nella sezione [“Identificatori Raw”][raw-identifiers]<!-- ignore -->). Gli _identificatori_ sono i nomi di funzioni, variabili, parametri, campi di struct, moduli, crate, costanti, macro, valori statici, attributi, tipi, trait o lifetime.

[raw-identifiers]: #raw-identifiers

### Parole chiave attualmente in uso {#keywords-currently-in-use}

Di seguito è riportato un elenco delle parole chiave attualmente in uso, con la descrizione della loro funzionalità.

- **`as`**: Esegue un cast primitivo, disambigua il trait specifico che contiene un elemento o rinomina gli elementi nelle istruzioni `use`.
- **`async`**: Restituisce un `Future` invece di bloccare il thread corrente.
- **`await`**: Sospende l'esecuzione finché il risultato di un `Future` non è pronto.
- **`break`**: Esce immediatamente da un ciclo.
- **`const`**: Definisce elementi costanti o puntatori raw costanti.
- **`continue`**: Passa all'iterazione successiva del ciclo.
- **`crate`**: In un percorso di modulo, si riferisce alla radice della crate.
- **`dyn`**: Dispatch dinamico verso un trait object.
- **`else`**: Fallback per le costrutti di controllo del flusso `if` e `if let`.
- **`enum`**: Definisce un'enumerazione.
- **`extern`**: Collega una funzione o una variabile esterna.
- **`false`**: Letterale booleano falso.
- **`fn`**: Definisce una funzione o il tipo di puntatore a funzione.
- **`for`**: Itera sugli elementi di un iteratore, implementa un trait o specifica un lifetime di ordine superiore.
- **`if`**: Esegue un branch in base al risultato di un'espressione condizionale.
- **`impl`**: Implementa funzionalità intrinseche o di trait.
- **`in`**: Parte della sintassi del ciclo `for`.
- **`let`**: Associa una variabile.
- **`loop`**: Esegue un ciclo incondizionato.
- **`match`**: Confronta un valore con dei pattern.
- **`mod`**: Definisce un modulo.
- **`move`**: Fa sì che una closure acquisisca l'ownership di tutte le sue catture.
- **`mut`**: Indica la mutabilità nei riferimenti, nei puntatori raw o nelle associazioni di pattern.
- **`pub`**: Indica la visibilità pubblica nei campi di struct, nei blocchi `impl` o nei moduli.
- **`ref`**: Associa per riferimento.
- **`return`**: Ritorna da una funzione.
- **`Self`**: Un alias di tipo per il tipo che stiamo definendo o implementando.
- **`self`**: Soggetto del metodo o modulo corrente.
- **`static`**: Variabile globale o lifetime che dura per l'intera esecuzione del programma.
- **`struct`**: Definisce una struttura.
- **`super`**: Modulo genitore del modulo corrente.
- **`trait`**: Definisce un trait.
- **`true`**: Letterale booleano vero.
- **`type`**: Definisce un alias di tipo o un tipo associato.
- **`union`**: Definisce una [union][union]<!-- ignore -->; è una parola chiave solo quando usata in una dichiarazione di union.
- **`unsafe`**: Indica codice, funzioni, trait o implementazioni non sicuri.
- **`use`**: Porta i simboli nell'ambito (scope).
- **`where`**: Indica clausole che vincolano un tipo.
- **`while`**: Esegue un ciclo condizionato in base al risultato di un'espressione.

[union]: https://doc.rust-lang.org/reference/items/unions.html

### Parole chiave riservate per uso futuro {#keywords-reserved-for-future-use}

Le seguenti parole chiave non hanno ancora alcuna funzionalità ma sono riservate da Rust per un potenziale uso futuro:

- `abstract`
- `become`
- `box`
- `do`
- `final`
- `gen`
- `macro`
- `override`
- `priv`
- `try`
- `typeof`
- `unsized`
- `virtual`
- `yield`

### Identificatori Raw {#raw-identifiers}

Gli _identificatori raw_ sono la sintassi che ti consente di usare le parole chiave dove normalmente non sarebbero ammesse. Si usa un identificatore raw anteponendo `r#` a una parola chiave.

Ad esempio, `match` è una parola chiave. Se provi a compilare la seguente funzione che usa `match` come nome:

<span class="filename">Filename: src/main.rs</span>

```rust,ignore,does_not_compile
fn match(needle: &str, haystack: &str) -> bool {
    haystack.contains(needle)
}
```

otterrai questo errore:

```text
error: expected identifier, found keyword `match`
 --> src/main.rs:4:4
  |
4 | fn match(needle: &str, haystack: &str) -> bool {
  |    ^^^^^ expected identifier, found keyword
```

L'errore mostra che non puoi usare la parola chiave `match` come identificatore di funzione. Per usare `match` come nome di funzione, devi usare la sintassi degli identificatori raw, in questo modo:

<span class="filename">Filename: src/main.rs</span>

```rust
fn r#match(needle: &str, haystack: &str) -> bool {
    haystack.contains(needle)
}

fn main() {
    assert!(r#match("foo", "foobar"));
}
```

Questo codice verrà compilato senza errori. Nota il prefisso `r#` nel nome della funzione nella sua definizione, così come nel punto in cui la funzione viene chiamata in `main`.

Gli identificatori raw ti permettono di usare qualsiasi parola tu scelga come identificatore, anche se quella parola è una parola chiave riservata. Questo ci dà più libertà nella scelta dei nomi degli identificatori, oltre a permetterci di integrarci con programmi scritti in un linguaggio in cui queste parole non sono parole chiave. Inoltre, gli identificatori raw ti permettono di usare librerie scritte in un'edizione Rust diversa da quella usata dalla tua crate. Ad esempio, `try` non è una parola chiave nell'edizione 2015, ma lo è nelle edizioni 2018, 2021 e 2024. Se dipendi da una libreria scritta usando l'edizione 2015 che ha una funzione `try`, dovrai usare la sintassi degli identificatori raw, `r#try` in questo caso, per chiamare quella funzione dal tuo codice nelle edizioni successive. Vedi [Appendice E][appendix-e]<!-- ignore --> per maggiori informazioni sulle edizioni.

[appendix-e]: appendix-05-editions.html
