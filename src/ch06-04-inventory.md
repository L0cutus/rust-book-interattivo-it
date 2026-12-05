## Inventario dell'Ownership #1 {#ownership-inventory-1}

L'Inventario dell'Ownership è una serie di quiz che verifica la tua comprensione dell'ownership in scenari del mondo reale. Questi scenari sono ispirati a domande comuni su StackOverflow relative a Rust. Puoi usare queste domande per testare quanto bene hai compreso l'ownership finora.

### Una nuova tecnologia: l'IDE nel browser {#a-new-technology-the-in-browser-ide}

Queste domande coinvolgeranno programmi Rust che utilizzano funzioni che non hai ancora visto. Pertanto, useremo una tecnologia sperimentale che supporta le funzionalità IDE nel browser. L'IDE ti permette di ottenere informazioni su funzioni e tipi sconosciuti. Ad esempio, prova a eseguire le seguenti azioni nel programma qui sotto:

* Passa il mouse su `replace` per vederne il tipo e la descrizione.
* Passa il mouse su `s2` per vederne il tipo dedotto.

---------


<pre>
<code class="ide">
/// Turns a string into a far more exciting string
fn make_exciting(s: &str) -> String {
  let s2 = s.replace(".", "!");
  let s3 = s2.replace("?", "‽");
  s3
}
</code>
</pre>

---------

Alcune avvertenze importanti su questa tecnologia sperimentale:

**COMPATIBILITÀ DELLA PIATTAFORMA:** l'IDE nel browser non funziona sugli schermi touch. L'IDE nel browser è stato testato solo su Google Chrome 109 e Firefox 107. Potrebbe non funzionare su versioni più vecchie di Safari.

**UTILIZZO DI MEMORIA:** l'IDE nel browser utilizza una build [WebAssembly](https://rustwasm.github.io/book/) di [rust-analyzer](https://github.com/rust-lang/rust-analyzer), che può occupare una quantità considerevole di memoria. Ogni istanza dell'IDE sembra occupare circa ~300 MB. (Nota: abbiamo ricevuto anche alcune segnalazioni di utilizzo di memoria >10GB.)

**SCROLLING:** l'IDE nel browser "inghiottirà" il tuo cursore se questo interseca l'editor durante lo scorrimento. Se hai difficoltà a scorrere la pagina, prova a spostare il cursore sulla barra di scorrimento più a destra.

**TEMPI DI CARICAMENTO:** l'IDE potrebbe impiegare fino a 15 secondi per inizializzarsi per un nuovo programma. Mostrerà "Loading..." mentre interagisci con il codice nell'editor.

### Il Quiz {#the-quiz}

{{#quiz ../quizzes/ch06-04-inventory.toml}}
