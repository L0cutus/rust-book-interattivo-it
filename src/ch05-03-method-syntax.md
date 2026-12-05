## Metodi {#methods}

I metodi sono simili alle funzioni: li dichiariamo con la parola chiave `fn` e un nome, possono avere parametri e un valore di ritorno, e contengono del codice che viene eseguito quando il metodo viene chiamato da un altro punto del programma. A differenza delle funzioni, i metodi sono definiti nel contesto di una struct (o di un enum o di un trait object, che tratteremo rispettivamente nel [Capitolo 6][enums]<!-- ignore --> e nel [Capitolo 18][trait-objects]<!-- ignore -->), e il loro primo parametro è sempre `self`, che rappresenta l'istanza della struct su cui il metodo viene chiamato.

<!-- Vecchi titoli. Non rimuovere o i link potrebbero rompersi. -->

<a id="defining-methods"></a>

### Sintassi dei Metodi {#method-syntax}

Modifichiamo la funzione `area` che ha un'istanza di `Rectangle` come parametro e invece creiamo un metodo `area` definito sulla struct `Rectangle`, come mostrato nella Lista 5-13.

<Listing number="5-13" file-name="src/main.rs" caption="Definire un metodo `area` sulla struct `Rectangle`">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-13/src/main.rs}}
```

</Listing>

Per definire la funzione nel contesto di `Rectangle`, iniziamo un blocco `impl` (implementazione) per `Rectangle`. Tutto ciò che si trova all'interno di questo blocco `impl` sarà associato al tipo `Rectangle`. Poi, spostiamo la funzione `area` all'interno delle parentesi graffe di `impl` e cambiamo il primo (e in questo caso, unico) parametro in `self` nella firma e ovunque nel corpo. In `main`, dove chiamavamo la funzione `area` e passavamo `rect1` come argomento, possiamo invece usare la _sintassi dei metodi_ per chiamare il metodo `area` sulla nostra istanza di `Rectangle`. La sintassi dei metodi va dopo un'istanza: aggiungiamo un punto seguito dal nome del metodo, dalle parentesi e da eventuali argomenti.

Nella firma di `area`, usiamo `&self` invece di `rectangle: &Rectangle`. Il `&self` è in realtà un'abbreviazione per `self: &Self`. All'interno di un blocco `impl`, il tipo `Self` è un alias per il tipo per cui è presente il blocco `impl`. I metodi devono avere un parametro chiamato `self` di tipo `Self` come primo parametro, quindi Rust ti permette di abbreviare questo con solo il nome `self` nella posizione del primo parametro. Nota che dobbiamo comunque usare il `&` davanti all'abbreviazione `self` per indicare che questo metodo prende in prestito l'istanza di `Self`, proprio come facevamo con `rectangle: &Rectangle`. I metodi possono prendere l'ownership di `self`, prendere in prestito `self` in modo immutabile, come abbiamo fatto qui, o prendere in prestito `self` in modo mutabile, proprio come possono fare con qualsiasi altro parametro.

Abbiamo scelto `&self` qui per la stessa ragione per cui abbiamo usato `&Rectangle` nella versione della funzione: non vogliamo prendere l'ownership, e vogliamo solo leggere i dati nella struct, non scriverci. Se volessimo modificare l'istanza su cui abbiamo chiamato il metodo come parte di ciò che il metodo fa, useremmo `&mut self` come primo parametro. Avere un metodo che prende l'ownership dell'istanza usando solo `self` come primo parametro è raro; questa tecnica è solitamente usata quando il metodo trasforma `self` in qualcos'altro e vuoi impedire al chiamante di usare l'istanza originale dopo la trasformazione.

La ragione principale per usare i metodi invece delle funzioni, oltre a fornire la sintassi dei metodi e a non dover ripetere il tipo di `self` nella firma di ogni metodo, è l'organizzazione. Abbiamo messo tutte le cose che possiamo fare con un'istanza di un tipo in un unico blocco `impl` piuttosto che far cercare agli utenti futuri del nostro codice le capacità di `Rectangle` in vari punti della libreria che forniamo.

Nota che possiamo scegliere di dare a un metodo lo stesso nome di uno dei campi della struct. Per esempio, possiamo definire un metodo su `Rectangle` che si chiama anch'esso `width`:

<Listing file-name="src/main.rs">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/no-listing-06-method-field-interaction/src/main.rs:here}}
```

</Listing>

Qui, scegliamo di far restituire al metodo `width` `true` se il valore nel campo `width` dell'istanza è maggiore di `0` e `false` se il valore è `0`: possiamo usare un campo all'interno di un metodo con lo stesso nome per qualsiasi scopo. In `main`, quando seguiamo `rect1.width` con le parentesi, Rust sa che intendiamo il metodo `width`. Quando non usiamo le parentesi, Rust sa che intendiamo il campo `width`.

Spesso, ma non sempre, quando diamo a un metodo lo stesso nome di un campo, vogliamo che restituisca solo il valore nel campo e non faccia nient'altro. Metodi come questi sono chiamati _getter_, e Rust non li implementa automaticamente per i campi delle struct come fanno alcuni altri linguaggi. I getter sono utili perché puoi rendere il campo privato ma il metodo pubblico e così abilitare l'accesso in sola lettura a quel campo come parte dell'API pubblica del tipo. Discuteremo cosa sono pubblico e privato e come designare un campo o un metodo come pubblico o privato nel [Capitolo 7][public]<!-- ignore -->.

### Metodi con Più Parametri {#methods-with-more-parameters}

Facciamo pratica con i metodi implementando un secondo metodo sulla struct `Rectangle`. Questa volta vogliamo che un'istanza di `Rectangle` prenda un'altra istanza di `Rectangle` e restituisca `true` se la seconda `Rectangle` può stare completamente dentro `self` (la prima `Rectangle`); altrimenti, dovrebbe restituire `false`. Cioè, una volta definito il metodo `can_hold`, vogliamo poter scrivere il programma mostrato nella Lista 5-14.

<Listing number="5-14" file-name="src/main.rs" caption="Usare il metodo `can_hold` non ancora scritto">

```rust,ignore
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-14/src/main.rs}}
```

</Listing>

L'output previsto sarebbe simile al seguente perché entrambe le dimensioni di `rect2` sono più piccole delle dimensioni di `rect1`, ma `rect3` è più larga di `rect1`:

```text
Can rect1 hold rect2? true
Can rect1 hold rect3? false
```

Sappiamo di voler definire un metodo, quindi sarà all'interno del blocco `impl Rectangle`. Il nome del metodo sarà `can_hold`, e prenderà un prestito immutabile di un'altra `Rectangle` come parametro. Possiamo capire quale sarà il tipo del parametro guardando il codice che chiama il metodo: `rect1.can_hold(&rect2)` passa `&rect2`, che è un prestito immutabile di `rect2`, un'istanza di `Rectangle`. Questo ha senso perché abbiamo solo bisogno di leggere `rect2` (piuttosto che scrivere, il che significherebbe che avremmo bisogno di un prestito mutabile), e vogliamo che `main` mantenga l'ownership di `rect2` così che possiamo usarlo di nuovo dopo aver chiamato il metodo `can_hold`. Il valore di ritorno di `can_hold` sarà un booleano, e l'implementazione verificherà se la larghezza e l'altezza di `self` sono maggiori della larghezza e dell'altezza dell'altra `Rectangle`, rispettivamente. Aggiungiamo il nuovo metodo `can_hold` al blocco `impl` dalla Lista 5-13, mostrato nella Lista 5-15.

<Listing number="5-15" file-name="src/main.rs" caption="Implementare il metodo `can_hold` su `Rectangle` che prende un'altra istanza di `Rectangle` come parametro">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-15/src/main.rs:here}}
```

</Listing>

Quando eseguiamo questo codice con la funzione `main` nella Lista 5-14, otterremo l'output desiderato. I metodi possono prendere più parametri che aggiungiamo alla firma dopo il parametro `self`, e quei parametri funzionano proprio come i parametri nelle funzioni.


### Funzioni Associate {#associated-functions}

Tutte le funzioni definite all'interno di un blocco `impl` sono chiamate _funzioni associate_ perché sono associate al tipo nominato dopo l'`impl`. Possiamo definire funzioni associate come funzioni che non hanno `self` come loro primo parametro (e quindi non sono metodi) perché non hanno bisogno di un'istanza del tipo con cui lavorare. Abbiamo già usato una funzione come questa: la funzione `String::from` che è definita sul tipo `String`.

Le funzioni associate che non sono metodi sono spesso usate per costruttori che restituiranno una nuova istanza della struct. Questi sono spesso chiamati `new`, ma `new` non è un nome speciale e non è integrato nel linguaggio. Per esempio, potremmo scegliere di fornire una funzione associata chiamata `square` che avrebbe un parametro di dimensione e lo userebbe sia come larghezza che come altezza, rendendo così più facile creare un `Rectangle` quadrato piuttosto che dover specificare lo stesso valore due volte:

<span class="filename">Nome file: src/main.rs</span>

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/no-listing-03-associated-functions/src/main.rs:here}}
```

Le parole chiave `Self` nel tipo di ritorno e nel corpo della funzione sono alias per il tipo che appare dopo la parola chiave `impl`, che in questo caso è `Rectangle`.

Per chiamare questa funzione associata, usiamo la sintassi `::` con il nome della struct; `let sq = Rectangle::square(3);` è un esempio. Questa funzione è nello spazio dei nomi della struct: la sintassi `::` è usata sia per le funzioni associate che per gli spazi dei nomi creati dai moduli. Discuteremo i moduli nel [Capitolo 7][modules]<!-- ignore -->.

### Blocchi `impl` Multipli {#multiple-impl-blocks}

Ogni struct è autorizzata ad avere più blocchi `impl`. Per esempio, la Lista 5-15 è equivalente al codice mostrato nella Lista 5-16, che ha ogni metodo nel proprio blocco `impl`.

<Listing number="5-16" caption="Riscrivere la Lista 5-15 usando più blocchi `impl`">

```rust
{{#rustdoc_include ../listings/ch05-using-structs-to-structure-related-data/listing-05-16/src/main.rs:here}}
```

</Listing>

Non c'è motivo di separare questi metodi in più blocchi `impl` qui, ma questa è una sintassi valida. Vedremo un caso in cui più blocchi `impl` sono utili nel Capitolo 10, dove discutiamo di tipi generici e trait.

### Le Chiamate ai Metodi sono Zucchero Sintattico per le Chiamate alle Funzioni {#method-calls-are-syntactic-sugar-for-function-calls}

Usando i concetti che abbiamo discusso finora, possiamo ora vedere come le chiamate ai metodi siano zucchero sintattico per le chiamate alle funzioni. Per esempio, supponiamo di avere una struct rectangle con un metodo `area` e un metodo `set_width`:

```rust,ignore
# struct Rectangle {
#     width: u32,
#     height: u32,
# }
# 
impl Rectangle {
    fn area(&self) -> u32 {
        self.width * self.height
    }

    fn set_width(&mut self, width: u32) {
        self.width = width;
    }
}
```

E supponiamo di avere un rectangle `r`. Allora le chiamate ai metodi `r.area()` e `r.set_width(2)` sono equivalenti a questo:

```rust
# struct Rectangle {
#     width: u32,
#     height: u32,
# }
# 
# impl Rectangle {
#     fn area(&self) -> u32 {
#        self.width * self.height
#      }
# 
#     fn set_width(&mut self, width: u32) {
#         self.width = width;
#     }
# }
# 
# fn main() {
let mut r = Rectangle { 
    width: 1,
    height: 2
};
let area1 = r.area();
let area2 = Rectangle::area(&r);
assert_eq!(area1, area2);

r.set_width(2);
Rectangle::set_width(&mut r, 2);
# }
```

La chiamata al metodo `r.area()` diventa `Rectangle::area(&r)`. Il nome della funzione è la funzione associata `Rectangle::area`. L'argomento della funzione è il parametro `&self`. Rust inserisce automaticamente l'operatore di prestito `&`.

> *Nota:* se hai familiarità con C o C++, sei abituato a due diverse sintassi per le chiamate ai metodi: `r.area()` e `r->area()`. Rust non ha un equivalente dell'operatore freccia `->`. Rust referenzia e dereferenzia automaticamente il ricevitore del metodo quando usi l'operatore punto.

La chiamata al metodo `r.set_width(2)` diventa similmente `Rectangle::set_width(&mut r, 2)`. Questo metodo si aspetta `&mut self`, quindi il primo argomento è un prestito mutabile `&mut r`. Il secondo argomento è esattamente lo stesso, il numero 2.

Come descritto nel Capitolo 4.2 ["Dereferenziare un Puntatore Accede ai Suoi Dati"](ch04-02-references-and-borrowing.html#dereferencing-a-pointer-accesses-its-data), Rust inserirà tante referenze e dereferenze quante necessarie per far coincidere i tipi per il parametro `self`. Per esempio, ecco due chiamate equivalenti a `area` per un riferimento mutabile a un rectangle inscatolato (boxed):

```rust
# struct Rectangle {
#     width: u32,
#     height: u32,
# }
# 
# impl Rectangle {
#     fn area(&self) -> u32 {
#        self.width * self.height
#      }
# 
#     fn set_width(&mut self, width: u32) {
#         self.width = width;
#     }
# }
# fn main() {
let r = &mut Box::new(Rectangle { 
    width: 1,
    height: 2
});
let area1 = r.area();
let area2 = Rectangle::area(&**r);
assert_eq!(area1, area2);
# }
```

Rust aggiungerà due dereferenze (una per il riferimento mutabile, una per il box) e poi un prestito immutabile perché `area` si aspetta `&Rectangle`. Nota che questa è anche una situazione in cui un riferimento mutabile viene "declassato" in un riferimento condiviso, come discusso nel [Capitolo 4.2](ch04-02-references-and-borrowing.html#mutable-references-provide-unique-and-non-owning-access-to-data). Al contrario, non ti sarebbe permesso chiamare `set_width` su un valore di tipo `&Rectangle` o `&Box<Rectangle>`.

{{#quiz ../quizzes/ch05-03-method-syntax-sec1.toml}}


### Metodi e Ownership {#methods-and-ownership}

Come discusso nel Capitolo 4.2 ["Referenze e Prestiti (Borrowing)"](ch04-02-references-and-borrowing.html), i metodi devono essere chiamati su struct che hanno le permessi necessari. Come esempio ricorrente, useremo questi tre metodi che prendono `&self`, `&mut self`, e `self`, rispettivamente.

```rust,ignore
impl Rectangle {    
    fn area(&self) -> u32 {
        self.width * self.height
    }

    fn set_width(&mut self, width: u32) {
        self.width = width;
    }

    fn max(self, other: Rectangle) -> Rectangle {
        Rectangle { 
            width: self.width.max(other.width),
            height: self.height.max(other.height),
        }
    }
}
```

#### Letture e Scritture con `&self` e `&mut self` {#reads-and-writes-with-self-and-mut-self}

Se creiamo un rectangle posseduto con `let rect = Rectangle { ... }`, allora `rect` ha permessi di @Perm{read} e @Perm{own}. Con quei permessi, è lecito chiamare i metodi `area` e `max`:

```aquascope,permissions,boundaries,stepper
#struct Rectangle {
#    width: u32,
#    height: u32,
#}
#impl Rectangle {    
#  fn area(&self) -> u32 {
#    self.width * self.height
#  }
#
#  fn set_width(&mut self, width: u32) {
#    self.width = width;
#  }
#
#  fn max(self, other: Self) -> Self {
#    let w = self.width.max(other.width);
#    let h = self.height.max(other.height);
#    Rectangle { 
#      width: w,
#      height: h
#    }
#  }
#}
#fn main() {
let rect = Rectangle {
    width: 0,
    height: 0
};`(focus,rxpaths:^rect$)`
println!("{}", rect.area());`{}`

let other_rect = Rectangle { width: 1, height: 1 };
let max_rect = rect.max(other_rect);`{}`
#}
```

Tuttavia, se proviamo a chiamare `set_width`, ci manca il permesso di @Perm{write}:

```aquascope,permissions,boundaries,shouldFail
#struct Rectangle {
#    width: u32,
#    height: u32,
#}
#impl Rectangle {    
#  fn area(&self) -> u32 {
#    self.width * self.height
#  }
#
#  fn set_width(&mut self, width: u32) {
#    self.width = width;
#  }
#
#  fn max(self, other: Self) -> Self {
#    let w = self.width.max(other.width);
#    let h = self.height.max(other.height);
#    Rectangle { 
#      width: w,
#      height: h
#    }
#  }
#}
#fn main() {
let rect = Rectangle {
    width: 0,
    height: 0
};
rect.set_width(0);`{}`
#}
```

Rust rifiuterà questo programma con l'errore corrispondente:

```text
error[E0596]: cannot borrow `rect` as mutable, as it is not declared as mutable
  --> test.rs:28:1
   |
24 | let rect = Rectangle {
   |     ---- help: consider changing this to be mutable: `mut rect`
...
28 | rect.set_width(0);
   | ^^^^^^^^^^^^^^^^^ cannot borrow as mutable
```

Otterremo un errore simile se proviamo a chiamare `set_width` su un riferimento immutabile a un `Rectangle`, anche se il rectangle sottostante è mutabile:

```aquascope,permissions,boundaries,stepper,shouldFail
#struct Rectangle {
#    width: u32,
#    height: u32,
#}
#impl Rectangle {    
#  fn area(&self) -> u32 {
#    self.width * self.height
#  }
#
#  fn set_width(&mut self, width: u32) {
#    self.width = width;
#  }
#
#  fn max(self, other: Self) -> Self {
#    let w = self.width.max(other.width);
#    let h = self.height.max(other.height);
#    Rectangle { 
#      width: w,
#      height: h
#    }
#  }
#}
#fn main() {
// Added the mut keyword to the let-binding
let mut rect = Rectangle {
    width: 0,
    height: 0
};`(focus,rxpaths:^rect$)`
rect.set_width(1);`{}`     // this is now ok

let rect_ref = &rect;`(focus,rxpaths:^\*rect_ref$)`
rect_ref.set_width(2);`{}` // but this is still not ok
#}
```

#### Spostamenti (Moves) con `self` {#moves-with-self}

Chiamare un metodo che si aspetta `self` sposterà la struct di input (a meno che la struct non implementi `Copy`). Per esempio, non possiamo usare un `Rectangle` dopo averlo passato a `max`:

```aquascope,permissions,boundaries,stepper,shouldFail
#struct Rectangle {
#    width: u32,
#    height: u32,
#}
#impl Rectangle {    
#  fn area(&self) -> u32 {
#    self.width * self.height
#  }
#
#  fn set_width(&mut self, width: u32) {
#    self.width = width;
#  }
#
#  fn max(self, other: Self) -> Self {
#    let w = self.width.max(other.width);
#    let h = self.height.max(other.height);
#    Rectangle { 
#      width: w,
#      height: h
#    }
#  }
#}
#fn main() {
let rect = Rectangle {
    width: 0,
    height: 0
};`(focus,rxpaths:^rect$)`
let other_rect = Rectangle { 
    width: 1, 
    height: 1 
};
let max_rect = rect.max(other_rect);`(focus,rxpaths:^rect$)`
println!("{}", rect.area());`{}`
#}
```

Una volta chiamato `rect.max(..)`, spostiamo `rect` e quindi perdiamo tutti i permessi su di esso. Tentare di compilare questo programma ci darebbe il seguente errore:

```text
error[E0382]: borrow of moved value: `rect`
  --> test.rs:33:16
   |
24 | let rect = Rectangle {
   |     ---- move occurs because `rect` has type `Rectangle`, which does not implement the `Copy` trait
...
32 | let max_rect = rect.max(other_rect);
   |                     --------------- `rect` moved due to this method call
33 | println!("{}", rect.area());
   |                ^^^^^^^^^^^ value borrowed here after move
```

Una situazione simile sorge se proviamo a chiamare un metodo `self` su un riferimento. Per esempio, supponiamo di provare a creare un metodo `set_to_max` che assegna `self` all'output di `self.max(..)`:

```aquascope,permissions,boundaries,stepper,shouldFail
#struct Rectangle {
#    width: u32,
#    height: u32,
#}
impl Rectangle {    
#  fn area(&self) -> u32 {
#    self.width * self.height
#  }
#
#  fn set_width(&mut self, width: u32) {
#    self.width = width;
#  }
#
#  fn max(self, other: Self) -> Self {
#    let w = self.width.max(other.width);
#    let h = self.height.max(other.height);
#    Rectangle { 
#      width: w,
#      height: h
#    }
#  }
    fn set_to_max(&mut self, other: Rectangle) {`(focus,rxpaths:^\*self$)`
        *self = self.max(other);`{}`
    }
}
```

Possiamo quindi vedere che a `self` mancano i permessi di @Perm{own} nell'operazione `self.max(..)`. Rust quindi rifiuta questo programma con il seguente errore:

```text
error[E0507]: cannot move out of `*self` which is behind a mutable reference
  --> test.rs:23:17
   |
23 |         *self = self.max(other);
   |                 ^^^^^----------
   |                 |    |
   |                 |    `*self` moved due to this method call
   |                 move occurs because `*self` has type `Rectangle`, which does not implement the `Copy` trait
   |
```

Questo è lo stesso tipo di errore che abbiamo discusso nel Capitolo 4.3 ["Copiare vs. Spostare Fuori da una Collezione"](ch04-03-fixing-ownership-errors.html#fixing-an-unsafe-program-copying-vs-moving-out-of-a-collection).

#### Spostamenti Buoni e Cattivi {#good-moves-and-bad-moves}

Potresti chiederti: perché importa se spostiamo fuori da `*self`? In effetti, per il caso di `Rectangle`, è effettivamente sicuro spostare fuori da `*self`, anche se Rust non te lo permette. Per esempio, se simuliamo un programma che chiama il rifiutato `set_to_max`, puoi vedere come non accada nulla di non sicuro:

```aquascope,interpreter,shouldFail,horizontal
#struct Rectangle {
#    width: u32,
#    height: u32,
#}
impl Rectangle {    
#  fn max(self, other: Self) -> Self {
#    let w = self.width.max(other.width);
#    let h = self.height.max(other.height);
#    Rectangle { 
#      width: w,
#      height: h
#    }
#  }
    fn set_to_max(&mut self, other: Rectangle) {
        let max = self.max(other);`[]`
        *self = max;
    }
}

fn main() {
    let mut rect = Rectangle { width: 0, height: 1 };
    let other_rect = Rectangle { width: 1, height: 0 };`[]`
    rect.set_to_max(other_rect);`[]`
}
```

La ragione per cui è sicuro spostare fuori da `*self` è perché `Rectangle` non possiede alcun dato sull'heap.
In effetti, possiamo effettivamente far compilare a Rust `set_to_max` semplicemente aggiungendo `#[derive(Copy, Clone)]` alla definizione di `Rectangle`:

```aquascope,permissions,boundaries,stepper
\#[derive(Copy, Clone)]
struct Rectangle {
    width: u32,
    height: u32,
}

impl Rectangle {    
#  fn max(self, other: Self) -> Self {
#    let w = self.width.max(other.width);
#    let h = self.height.max(other.height);
#    Rectangle { 
#      width: w,
#      height: h
#    }
#  }
    fn set_to_max(&mut self, other: Rectangle) {`(focus,rxpaths:^\*self$)`
        *self = self.max(other);`{}`
    }
}
```

Nota che a differenza di prima, `self.max(other)` non richiede più il permesso di @Perm{own} su `*self` o `other`. Ricorda che `self.max(other)` viene desuggerato in `Rectangle::max(*self, other)`. La dereferenza `*self` non richiede l'ownership su `*self` se `Rectangle` è copiabile.

Potresti chiederti: perché Rust non deriva automaticamente `Copy` per `Rectangle`? Rust non deriva automaticamente `Copy` per la stabilità attraverso i cambiamenti dell'API. Immagina che l'autore del tipo `Rectangle` decida di aggiungere un campo `name: String`. Allora tutto il codice client che dipende dal fatto che `Rectangle` sia `Copy` verrebbe improvvisamente rifiutato dal compilatore. Per evitare quel problema, gli autori dell'API devono aggiungere esplicitamente `#[derive(Copy)]` per indicare che si aspettano che la loro struct sia sempre `Copy`.

Per capire meglio il problema, facciamo una simulazione. Supponiamo di aver aggiunto `name: String` a `Rectangle`. Cosa succederebbe se Rust permettesse a `set_to_max` di compilare?

```aquascope,interpreter,shouldFail,horizontal
struct Rectangle {
    width: u32,
    height: u32,
    name: String,
}

impl Rectangle {    
#  fn max(self, other: Self) -> Self {
#    let w = self.width.max(other.width);
#    let h = self.height.max(other.height);
#    Rectangle { 
#      width: w,
#      height: h,
#      name: String::from("max")
#    }
#  }
    fn set_to_max(&mut self, other: Rectangle) {
        `[]`let max = self.max(other);`[]`
        drop(*self);`[]` // This is usually implicit,
                         // but added here for clarity.
        *self = max;
    }
}

fn main() {
    let mut r1 = Rectangle { 
        width: 9, 
        height: 9, 
        name: String::from("r1") 
    };
    let r2 = Rectangle {
        width: 16,
        height: 16,
        name: String::from("r2")
    };
    r1.set_to_max(r2);
}
```

In questo programma, chiamiamo `set_to_max` con due rectangles `r1` e `r2`. `self` è un riferimento mutabile a `r1` e `other` è uno spostamento di `r2`. Dopo aver chiamato `self.max(other)`, il metodo `max` consuma l'ownership di entrambi i rectangles. Quando `max` ritorna, Rust dealloca entrambe le stringhe "r1" e "r2" nell'heap. Nota il problema: alla posizione L2, `*self` dovrebbe essere leggibile e scrivibile. Tuttavia, `(*self).name` (in realtà `r1.name`) è stato deallocato.

Quindi quando facciamo `*self = max`, incontriamo un comportamento indefinito. Quando sovrascriviamo `*self`, Rust eliminerà implicitamente i dati precedentemente in `*self`. Per rendere quel comportamento esplicito, abbiamo aggiunto `drop(*self)`. Dopo aver chiamato `drop(*self)`, Rust tenta di liberare `(*self).name` una seconda volta. Quell'azione è una doppia liberazione (double-free), che è un comportamento indefinito.

Quindi ricorda: quando vedi un errore come "cannot move out of `*self`", di solito è perché stai cercando di chiamare un metodo `self` su un riferimento come `&self` o `&mut self`. Rust ti sta proteggendo da una doppia liberazione.


## Riepilogo {#summary}

Le struct ti permettono di creare tipi personalizzati che sono significativi per il tuo dominio. Usando le struct, puoi mantenere i pezzi di dati associati collegati tra loro e nominare ogni pezzo per rendere il tuo codice chiaro. Nei blocchi `impl`, puoi definire funzioni che sono associate al tuo tipo, e i metodi sono un tipo di funzione associata che ti permette di specificare il comportamento che le istanze delle tue struct hanno.

Ma le struct non sono l'unico modo per creare tipi personalizzati: passiamo alla funzionalità enum di Rust per aggiungere un altro strumento alla tua cassetta degli attrezzi.

{{#quiz ../quizzes/ch05-03-method-syntax-sec2.toml}}

[enums]: ch06-00-enums.html
[trait-objects]: ch18-02-trait-objects.md
[public]: ch07-03-paths-for-referring-to-an-item-in-the-module-tree.html#exposing-paths-with-the-pub-keyword
[modules]: ch07-02-defining-modules-to-control-scope-and-privacy.html
