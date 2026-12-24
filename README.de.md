# Tempo: Tausch nach Alter oder nach Verschleiß?

*[English](README.md) · [Español](README.es.md) · Deutsch*

**[Ausprobieren](https://huggingface.co/spaces/JesusRLGonzalez/predictive-maintenance-survival-cmapss)** (Spanisch) | **[Projektseite](https://jesusrlgonzalez.github.io/tempo-maintenance/)** (Englisch)

**Die Frage.** Eine Werkstatt tauscht Teile nach Kalender, und viele sind noch in gutem Zustand. Lohnt es sich, auf Anzeichen von Verschleiß zu warten?

**Die Antwort: nach Verschleiß, wenn das Messen wenig kostet.** Bei 100 von der NASA **simulierten** Triebwerken kostet die Entscheidung nach Verschleiß 40 % weniger als der Tausch aller Triebwerke im gleichen Alter. Der Vorteil verschwindet aber, wenn eine Inspektion mehr als 1,9 % einer vorbeugenden Wartung kostet.

**Was mich gebremst hat.** Mein erstes Modell sah gut aus (0,82), nutzte aber Daten aus der Zeit nach der Entscheidung. Ohne sie kam es auf 0,69, weniger als das Alter allein (0,71). Neu aufgebaut, mit dem aktuellen Zustand jedes Triebwerks und ohne Blick in die Zukunft, erreicht es 0,85: Bei 85 von 100 Paaren erkennt es, welches zuerst ausfällt. Raten ergibt 50.

**Was ich nicht verspreche.** 40 % in jedem Werk. Die Triebwerke sind simuliert, und die Zahl setzt kostenlose Inspektionen voraus.

**Nächster Schritt.** Zuerst fragen, was das Messen kostet. Misst ein Sensor, lohnt sich ein Versuch. Muss jedes Mal jemand hingehen, ist der Tausch nach Alter vielleicht besser.

**Kontakt:** [Produkte und Dienstleistungen](https://jesusrlgonzalez.github.io/landing/productos/) (Spanisch)
