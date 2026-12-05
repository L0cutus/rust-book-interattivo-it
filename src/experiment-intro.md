# Cosa c'è di diverso in questo libro? {#whats-different-about-this-book}

<div style="display: flex; gap: 2em"> 

Questo libro è un fork sperimentale di [*The Rust Programming Language*](http://doc.rust-lang.org/book/) creato dai ricercatori del <a href="https://cel.cs.brown.edu/">Cognitive Engineering Lab</a> della Brown University. Se sei curioso, questa pagina spiega cosa rende questo libro diverso dall'originale TRPL. Ma se vuoi solo iniziare a imparare Rust, sentiti libero di saltare questa pagina e tornare più tardi.

<div style="display: flex; flex-direction: column; justify-content: center">
  <img src="img/experiment/brown-logo.png" style="min-width: 150px" />
</div>

</div>


## Meccaniche interattive {#interactive-mechanics}

Questo libro introduce delle meccaniche per coinvolgerti attivamente con Rust mentre impari. Per prima cosa, vedrai dei quiz come quello qui sotto. Prova a usarlo cliccando su "Start".

{{#quiz ../quizzes/example-quiz.toml}}

Se sbagli una domanda, puoi scegliere se ritentare il quiz o vedere le risposte corrette. Ti incoraggiamo a ritentare il quiz fino a ottenere il 100% &mdash; sentiti libero di ripassare i contenuti prima di ritentare. Nota che una volta viste le risposte corrette, non potrai più ritentare il quiz.

In secondo luogo, puoi anche annotare qualsiasi pezzo di testo per registrare i tuoi pensieri al riguardo. Una volta selezionato del testo, clicca sul pulsante ✏️ e lascia un commento opzionale.

👉 Prova a evidenziare questo testo! 👈

> **Nota:** le tue evidenziazioni spariranno se modifichiamo il contenuto che hai evidenziato. Inoltre, le tue evidenziazioni sono salvate come cookie. Se blocchi i cookie o cambi browser, non vedrai le tue evidenziazioni precedenti.

## Modifiche ai contenuti {#content-changes}

I contenuti di questo libro sono per lo più simili a quelli di TRPL e sincronizziamo i libri ogni pochi mesi. La differenza più grande è il capitolo su [Capire l'ownership][understanding-ownership]. Questo libro spiega l'ownership usando idee e visualizzazioni che, secondo la nostra ricerca, possono migliorare meglio la tua comprensione di Rust rispetto al libro originale. Vedrai molti diagrammi come quelli qui sotto, che visualizzano il comportamento di Rust in fase di compilazione e di esecuzione usando [Aquascope][aquascope]:

```aquascope,interpreter,horizontal
#fn main() {
let mut s = String::from("Hello world");`[]`
let hello = &s[0..5];`[]`
s.push_str("!");`[]`
drop(s);`[]`
#}
```

Oltre all'ownership, abbiamo apportato una serie di piccole modifiche al libro per affrontare le concezioni errate osservate nelle risposte ai quiz. Se noti un problema in un quiz o in un'altra parte del libro, puoi aprire una issue sul nostro repository Github: <https://github.com/cognitive-engineering-lab/rust-book>

_Interessato a partecipare ad altri esperimenti per rendere Rust più facile da imparare e usare? Iscriviti qui:_ <https://forms.gle/U3jEUkb2fGXykp1DA>


## Pubblicazioni {#publications}

Finora, questo esperimento ha portato a due pubblicazioni ad accesso aperto. Dai un'occhiata se sei interessato a vedere la ricerca accademica alla base di questo libro:

* ["Profiling Programming Language Learning"](https://dl.acm.org/doi/10.1145/3649812) <br />
  [Will Crichton][will] e [Shriram Krishnamurthi][shriram]. OOPSLA 2024. (Distinguished Paper.)

* ["A Grounded Conceptual Model for Ownership Types in Rust"](https://dl.acm.org/doi/10.1145/3622841) <br />
  [Will Crichton][will], [Gavin Gray][gavin] e [Shriram Krishnamurthi][shriram]. OOPSLA 2023. (SIGPLAN Research Highlight e Communications of the ACM Research Highlight.)

## Ringraziamenti {#acknowledgments}

Questo lavoro è stato parzialmente supportato dalla DARPA nell'ambito dell'Accordo No. HR00112420354, parzialmente supportato dalla NSF nell'ambito del Premio No. CCF-2227863 e parzialmente supportato da Amazon Web Services. Le opinioni, i risultati e le conclusioni o raccomandazioni espresse in questo materiale sono quelle degli autori e non riflettono le opinioni dei nostri finanziatori. Siamo grati a Carol Nichols e alla Rust Foundation per aver aiutato a pubblicizzare l'esperimento. TRPL è il frutto del duro lavoro di molte persone prima che iniziassimo questo esperimento.

[understanding-ownership]: ch04-00-understanding-ownership.html
[aquascope]: https://cognitive-engineering-lab.github.io/aquascope/
[will]: https://willcrichton.net/
[gavin]: https://gavinleroy.com/
[shriram]: https://cs.brown.edu/people/sk/
