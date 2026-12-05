## Estendere Cargo con comandi personalizzati {#extending-cargo-with-custom-commands}

Cargo è progettato in modo da poter essere esteso con nuovi sottocomandi senza doverlo modificare. Se un eseguibile nella tua variabile `$PATH` è denominato `cargo-something`, puoi eseguirlo come se fosse un sottocomando di Cargo lanciando `cargo something`. Anche questi comandi personalizzati vengono elencati quando esegui `cargo --list`. La possibilità di usare `cargo install` per installare estensioni e poi eseguirle proprio come gli strumenti Cargo integrati è un vantaggio estremamente comodo del design di Cargo!

## Riepilogo {#summary}

Condividere codice con Cargo e [crates.io](https://crates.io/)<!-- ignore --> è parte di ciò che rende l'ecosistema Rust utile per molti compiti diversi. La libreria standard di Rust è piccola e stabile, ma le crate sono facili da condividere, usare e migliorare su una tempistica diversa da quella del linguaggio. Non esitare a condividere su [crates.io](https://crates.io/)<!-- ignore --> il codice che ti è utile; è probabile che sarà utile anche a qualcun altro!
