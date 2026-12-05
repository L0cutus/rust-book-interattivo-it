## Appendice B: Operatori e simboli {#appendix-b-operators-and-symbols}

Questo appendice contiene un glossario della sintassi di Rust, inclusi gli operatori e gli altri simboli che appaiono da soli o nel contesto di percorsi, generici, vincoli di trait, macro, attributi, commenti, tuple e parentesi.

### Operatori {#operators}

La Tabella B-1 contiene gli operatori di Rust, un esempio di come l'operatore apparirebbe in un contesto, una breve spiegazione e se quell'operatore è sovraccaricabile. Se un operatore è sovraccaricabile, viene elencato il trait rilevante da usare per sovraccaricare quell'operatore.

<span class="caption">Tabella B-1: Operatori</span>

| Operatore                 | Esempio                                                 | Spiegazione                                                           | Sovraccaricabile? |
| ------------------------- | ------------------------------------------------------- | --------------------------------------------------------------------- | -------------- |
| `!`                       | `ident!(...)`, `ident!{...}`, `ident![...]`             | Espansione di macro                                                   |                |
| `!`                       | `!expr`                                                 | Complemento bit a bit o logico                                        | `Not`          |
| `!=`                      | `expr != expr`                                          | Confronto di disuguaglianza                                           | `PartialEq`    |
| `%`                       | `expr % expr`                                           | Resto aritmetico                                                      | `Rem`          |
| `%=`                      | `var %= expr`                                           | Resto aritmetico e assegnazione                                       | `RemAssign`    |
| `&`                       | `&expr`, `&mut expr`                                    | Prestito (borrowing)                                                  |                |
| `&`                       | `&type`, `&mut type`, `&'a type`, `&'a mut type`        | Tipo di puntatore preso in prestito                                   |                |
| `&`                       | `expr & expr`                                           | AND bit a bit                                                         | `BitAnd`       |
| `&=`                      | `var &= expr`                                           | AND bit a bit e assegnazione                                          | `BitAndAssign` |
| `&&`                      | `expr && expr`                                          | AND logico con valutazione a corto circuito                           |                |
| `*`                       | `expr * expr`                                           | Moltiplicazione aritmetica                                            | `Mul`          |
| `*=`                      | `var *= expr`                                           | Moltiplicazione aritmetica e assegnazione                             | `MulAssign`    |
| `*`                       | `*expr`                                                 | Dereferenziazione                                                     | `Deref`        |
| `*`                       | `*const type`, `*mut type`                              | Puntatore raw                                                         |                |
| `+`                       | `trait + trait`, `'a + trait`                           | Vincolo di tipo composto                                              |                |
| `+`                       | `expr + expr`                                           | Addizione aritmetica                                                  | `Add`          |
| `+=`                      | `var += expr`                                           | Addizione aritmetica e assegnazione                                   | `AddAssign`    |
| `,`                       | `expr, expr`                                            | Separatore di argomenti ed elementi                                   |                |
| `-`                       | `- expr`                                                | Negazione aritmetica                                                  | `Neg`          |
| `-`                       | `expr - expr`                                           | Sottrazione aritmetica                                                | `Sub`          |
| `-=`                      | `var -= expr`                                           | Sottrazione aritmetica e assegnazione                                 | `SubAssign`    |
| `->`                      | `fn(...) -> type`, <code>&vert;...&vert; -> type</code> | Tipo di ritorno di funzione e closure                                 |                |
| `.`                       | `expr.ident`                                            | Accesso al campo                                                      |                |
| `.`                       | `expr.ident(expr, ...)`                                 | Chiamata di metodo                                                    |                |
| `.`                       | `expr.0`, `expr.1`, e così via                          | Indicizzazione di tuple                                               |                |
| `..`                      | `..`, `expr..`, `..expr`, `expr..expr`                  | Letterale di intervallo esclusivo a destra                            | `PartialOrd`   |
| `..=`                     | `..=expr`, `expr..=expr`                                | Letterale di intervallo inclusivo a destra                            | `PartialOrd`   |
| `..`                      | `..expr`                                                | Sintassi di aggiornamento del letterale struct                        |                |
| `..`                      | `variant(x, ..)`, `struct_type { x, .. }`               | Vincolo di pattern "e il resto"                                       |                |
| `...`                     | `expr...expr`                                           | (Deprecato, usa `..=` invece) In un pattern: pattern di intervallo inclusivo |                |
| `/`                       | `expr / expr`                                           | Divisione aritmetica                                                  | `Div`          |
| `/=`                      | `var /= expr`                                           | Divisione aritmetica e assegnazione                                   | `DivAssign`    |
| `:`                       | `pat: type`, `ident: type`                              | Vincoli                                                               |                |
| `:`                       | `ident: expr`                                           | Inizializzatore di campo struct                                       |                |
| `:`                       | `'a: loop {...}`                                        | Etichetta di ciclo                                                    |                |
| `;`                       | `expr;`                                                 | Terminatore di istruzione e item                                      |                |
| `;`                       | `[...; len]`                                            | Parte della sintassi di array a dimensione fissa                      |                |
| `<<`                      | `expr << expr`                                          | Spostamento a sinistra                                                | `Shl`          |
| `<<=`                     | `var <<= expr`                                          | Spostamento a sinistra e assegnazione                                 | `ShlAssign`    |
| `<`                       | `expr < expr`                                           | Confronto minore di                                                   | `PartialOrd`   |
| `<=`                      | `expr <= expr`                                          | Confronto minore o uguale a                                           | `PartialOrd`   |
| `=`                       | `var = expr`, `ident = type`                            | Assegnazione/equivalenza                                              |                |
| `==`                      | `expr == expr`                                          | Confronto di uguaglianza                                              | `PartialEq`    |
| `=>`                      | `pat => expr`                                           | Parte della sintassi del ramo match                                   |                |
| `>`                       | `expr > expr`                                           | Confronto maggiore di                                                 | `PartialOrd`   |
| `>=`                      | `expr >= expr`                                          | Confronto maggiore o uguale a                                         | `PartialOrd`   |
| `>>`                      | `expr >> expr`                                          | Spostamento a destra                                                  | `Shr`          |
| `>>=`                     | `var >>= expr`                                          | Spostamento a destra e assegnazione                                   | `ShrAssign`    |
| `@`                       | `ident @ pat`                                           | Vincolo di pattern                                                    |                |
| `^`                       | `expr ^ expr`                                           | OR esclusivo bit a bit                                                | `BitXor`       |
| `^=`                      | `var ^= expr`                                           | OR esclusivo bit a bit e assegnazione                                 | `BitXorAssign` |
| <code>&vert;</code>       | <code>pat &vert; pat</code>                             | Alternative di pattern                                                |                |
| <code>&vert;</code>       | <code>expr &vert; expr</code>                           | OR bit a bit                                                          | `BitOr`        |
| <code>&vert;=</code>      | <code>var &vert;= expr</code>                           | OR bit a bit e assegnazione                                           | `BitOrAssign`  |
| <code>&vert;&vert;</code> | <code>expr &vert;&vert; expr</code>                     | OR logico con valutazione a corto circuito                            |                |
| `?`                       | `expr?`                                                 | Propagazione dell'errore                                              |                |

### Simboli non operatori {#non-operator-symbols}

Le seguenti tabelle contengono tutti i simboli che non funzionano come operatori; cioè, non si comportano come una chiamata di funzione o metodo.

La Tabella B-2 mostra i simboli che appaiono da soli e sono validi in una varietà di posizioni.

<span class="caption">Tabella B-2: Sintassi autonoma</span>

| Simbolo                                                                  | Spiegazione                                                            |
| ---------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| `'ident`                                                               | Lifetime o etichetta di ciclo nominata                                 |
| Cifre seguite immediatamente da `u8`, `i32`, `f64`, `usize`, e così via | Letterale numerico di tipo specifico                                   |
| `"..."`                                                                | Letterale di stringa                                                   |
| `r"..."`, `r#"..."#`, `r##"..."##`, e così via                          | Letterale di stringa raw; i caratteri di escape non vengono elaborati  |
| `b"..."`                                                               | Letterale di stringa di byte; costruisce un array di byte invece di una stringa |
| `br"..."`, `br#"..."#`, `br##"..."##`, e così via                       | Letterale di stringa di byte raw; combinazione di stringa raw e di byte |
| `'...'`                                                                | Letterale di carattere                                                 |
| `b'...'`                                                               | Letterale di byte ASCII                                                |
| <code>&vert;...&vert; expr</code>                                      | Closure                                                                |
| `!`                                                                    | Tipo bottom sempre vuoto per funzioni divergenti                       |
| `_`                                                                    | Vincolo di pattern "ignorato"; usato anche per rendere leggibili i letterali interi |

La Tabella B-3 mostra i simboli che appaiono nel contesto di un percorso attraverso la gerarchia dei moduli verso un item.

<span class="caption">Tabella B-3: Sintassi relativa ai percorsi</span>

| Simbolo                                 | Spiegazione                                                                                                  |
| --------------------------------------- | -------------------------------------------------------------------------------------------------------------|
| `ident::ident`                          | Percorso dello spazio dei nomi                                                                                 |
| `::path`                                | Percorso relativo alla radice della crate (cioè, un percorso esplicitamente assoluto)                        |
| `self::path`                            | Percorso relativo al modulo corrente (cioè, un percorso esplicitamente relativo)                             |
| `super::path`                           | Percorso relativo al genitore del modulo corrente                                                            |
| `type::ident`, `<type as trait>::ident` | Costanti, funzioni e tipi associati                                                                            |
| `<type>::...`                           | Item associato a un tipo che non può essere nominato direttamente (ad esempio, `<&T>::...`, `<[T]>::...`, e così via) |
| `trait::method(...)`                    | Disambiguazione di una chiamata di metodo nominando il trait che la definisce                                 |
| `type::method(...)`                     | Disambiguazione di una chiamata di metodo nominando il tipo per cui è definita                               |
| `<type as trait>::method(...)`          | Disambiguazione di una chiamata di metodo nominando il trait e il tipo                                        |

La Tabella B-4 mostra i simboli che appaiono nel contesto dell'uso di parametri di tipo generico.

<span class="caption">Tabella B-4: Generici</span>

| Simbolo                          | Spiegazione                                                                                                                                         |
| ------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| `path<...>`                    | Specifica i parametri di un tipo generico in un tipo (ad esempio, `Vec<u8>`)                                                                        |
| `path::<...>`, `method::<...>` | Specifica i parametri di un tipo generico, funzione o metodo in un'espressione; spesso chiamato _turbofish_ (ad esempio, `"42".parse::<i32>()`)     |
| `fn ident<...> ...`            | Definire una funzione generica                                                                                                                      |
| `struct ident<...> ...`        | Definire una struct generica                                                                                                                        |
| `enum ident<...> ...`          | Definire un enum generico                                                                                                                           |
| `impl<...> ...`                | Definire un'implementazione generica                                                                                                                |
| `for<...> type`                | Vincoli di lifetime di ordine superiore                                                                                                             |
| `type<ident=type>`             | Un tipo generico in cui uno o più tipi associati hanno assegnazioni specifiche (ad esempio, `Iterator<Item=T>`)                                     |

La Tabella B-5 mostra i simboli che appaiono nel contesto del vincolo dei parametri di tipo generico con vincoli di trait.

<span class="caption">Tabella B-5: Vincoli di trait</span>

| Simbolo                         | Spiegazione                                                                                                                                |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| `T: U`                        | Parametro di tipo generico `T` vincolato ai tipi che implementano `U`                                                                      |
| `T: 'a`                       | Il tipo generico `T` deve sopravvivere al lifetime `'a` (il che significa che il tipo non può contenere transitivamente riferimenti con lifetime più brevi di `'a`) |
| `T: 'static`                  | Il tipo generico `T` non contiene riferimenti presi in prestito diversi da quelli `'static`                                                |
| `'b: 'a`                      | Il lifetime generico `'b` deve sopravvivere al lifetime `'a`                                                                               |
| `T: ?Sized`                   | Permette al parametro di tipo generico di essere un tipo a dimensione dinamica                                                             |
| `'a + trait`, `trait + trait` | Vincolo di tipo composto                                                                                                                   |

La Tabella B-6 mostra i simboli che appaiono nel contesto della chiamata o definizione di macro e della specifica di attributi su un item.

<span class="caption">Tabella B-6: Macro e attributi</span>

| Simbolo                                       | Spiegazione        |
| ------------------------------------------- | ------------------ |
| `#[meta]`                                   | Attributo esterno    |
| `#![meta]`                                  | Attributo interno    |
| `$ident`                                    | Sostituzione di macro |
| `$ident:kind`                               | Metavariable di macro |
| `$(...)...`                                 | Ripetizione di macro   |
| `ident!(...)`, `ident!{...}`, `ident![...]` | Invocazione di macro   |

La Tabella B-7 mostra i simboli che creano commenti.

<span class="caption">Tabella B-7: Commenti</span>

| Simbolo    | Spiegazione             |
| ---------- | ----------------------- |
| `//`       | Commento a linea        |
| `//!`      | Commento di documentazione a linea interno |
| `///`      | Commento di documentazione a linea esterno |
| `/*...*/`  | Commento a blocco       |
| `/*!...*/` | Commento di documentazione a blocco interno |
| `/**...*/` | Commento di documentazione a blocco esterno |

La Tabella B-8 mostra i contesti in cui vengono usate le parentesi tonde.

<span class="caption">Tabella B-8: Parentesi tonde</span>

| Simbolo                    | Spiegazione                                                                                 |
| ------------------------ | ------------------------------------------------------------------------------------------- |
| `()`                     | Tuple vuoto (detto anche unit), sia letterale che tipo                                      |
| `(expr)`                 | Espressione tra parentesi                                                                   |
| `(expr,)`                | Espressione di tuple con un singolo elemento                                                |
| `(type,)`                | Tipo di tuple con un singolo elemento                                                       |
| `(expr, ...)`            | Espressione di tuple                                                                        |
| `(type, ...)`            | Tipo di tuple                                                                               |
| `expr(expr, ...)`        | Espressione di chiamata di funzione; usato anche per inizializzare `struct` di tuple e varianti `enum` di tuple |

La Tabella B-9 mostra i contesti in cui vengono usate le parentesi graffe.

<span class="caption">Tabella B-9: Parentesi graffe</span>

| Contesto     | Spiegazione      |
| ------------ | ---------------- |
| `{...}`      | Espressione a blocco |
| `Type {...}` | Letterale struct   |

La Tabella B-10 mostra i contesti in cui vengono usate le parentesi quadre.

<span class="caption">Tabella B-10: Parentesi quadre</span>

| Contesto                                             | Spiegazione                                                                                                                   |
| -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `[...]`                                            | Letterale di array                                                                                                            |
| `[expr; len]`                                      | Letterale di array contenente `len` copie di `expr`                                                                           |
| `[type; len]`                                      | Tipo di array contenente `len` istanze di `type`                                                                              |
| `expr[expr]`                                       | Indicizzazione di una collezione; sovraccaricabile (`Index`, `IndexMut`)                                                      |
| `expr[..]`, `expr[a..]`, `expr[..b]`, `expr[a..b]` | Indicizzazione di una collezione che simula il slicing della collezione, usando `Range`, `RangeFrom`, `RangeTo` o `RangeFull` come "indice" |
