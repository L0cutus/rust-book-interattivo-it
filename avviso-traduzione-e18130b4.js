// Avviso in cima a ogni pagina: traduzione automatica non ufficiale.
(function () {
  var main = document.querySelector("#content main") || document.querySelector("main");
  if (!main) return;
  var d = document.createElement("div");
  d.className = "avviso-traduzione";
  d.innerHTML = "Traduzione automatica <strong>non ufficiale</strong> e non ancora rivista, " +
    "non affiliata alla Brown University né al progetto Rust. " +
    "Originale: <a href=\"https://rust-book.cs.brown.edu/\">rust-book.cs.brown.edu</a> · " +
    "<a href=\"https://github.com/L0cutus/rust-book-interattivo-it/issues\">segnala un errore</a>";
  d.style.cssText = "font-size:0.85em;padding:0.5em 0.8em;margin:0 0 1em;border-left:4px solid #e0a800;" +
    "background:rgba(224,168,0,0.12);border-radius:4px";
  main.insertBefore(d, main.firstChild);
})();
