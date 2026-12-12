# GLIDE – PHASE III
## E – Design System, DPI, Accessibility & Owner Acceptance

**Repository:** https://github.com/n05a-design/glide-to-do
**Owner-Freigaben:** D32 Option A und Wiederherstellung der MPL-2.0-Lizenzangabe
**Rolle:** Design-System- und native GUI-Verantwortlicher

### 1. D32 verbindlich weiterentwickeln

Option A ist beschlossen.

Die Bedienflächenobergrenze wird oberhalb der Referenzskalierung proportional angepasst.

Ausgangsbefund:

- Tk-Skalierung 1,387: 120 px.
- Tk-Skalierung 1,501: 122 px.
- Bisheriger Referenzwert: 120 px bei 1280 × 800.

Entwickle einen gemeinsamen, plattformübergreifenden Geometrievertrag.

Vorgeschlagenes Modell:

`round(0.15 * Fensterhöhe * max(1, Skalierung / Referenzskalierung))`

Verifiziere vor der Implementierung:

- Tatsächliche Referenzskalierung.
- Bedeutung logischer und physischer Pixel.
- Fenster- und Inhaltskoordinaten.
- Rundungsregel.
- Windows-DPI-Awareness.
- Retina-Skalierung unter macOS.
- Schriftgrößen.
- Nutzbare Mindestarbeitsfläche.

Eine unbegrenzt wachsende Kopfzeile ist nicht das Ziel. Bei hohen Skalierungen müssen Umbruch und responsive Komposition eine weiterhin nutzbare Arbeitsfläche sicherstellen.

Die bisherige 15-Prozent-Grenze bleibt für den Referenzbereich erhalten.

### 2. Betroffene Systeme aktualisieren

Die Entscheidung muss konsistent dokumentiert und implementiert werden in:

- D32.
- D112-HeaderCard-Vertrag.
- Glide-System.
- Glide Shell Framework.
- Glide Bento Box System, soweit betroffen.
- DESIGN_RICHTLINIEN.md.
- Komponenten-Galerie.
- Agenten-Skills.
- QA-Testplan.
- Geometrie- und DPI-Prüfungen.
- Integrationsverträgen für Folgeprojekte.

Keine ausschließlich Glide-spezifische Sonderlösung, wenn der Vertrag sinnvoll im gemeinsamen Framework definiert werden kann.

### 3. DPI-Prüfmatrix

Prüfe insbesondere:

- Tk-Skalierungen um 1,249, 1,387 und 1,501.
- Weitere verfügbare native DPI-Stufen.
- 860 × 700.
- 1280 × 800.
- 1400 × 700.
- Kleine, mittlere und große Schrift.
- DE/EN.
- Light/Dark und weitere Themes.

Erhalte vollständige Werkzeughöhen, 38-px-Suchrahmen und die D112-Kartenkomposition.

Windows-DPI-Awareness anhand des tatsächlichen Prozess- und Paketzustands prüfen.

Keine ungeprüfte Ergänzung eines DPI-API-Aufrufs.

### 4. About-Dialog

Die MPL-2.0-Lizenzangabe wird im Produkt wiederhergestellt.

Erhalte die bisherige D111-Gestaltung:

- Produktlogo.
- Persönliche Geschichte.
- Mit Herz programmiert, KI-verstärkt.
- Mit Herz gestaltet, ohne KI.
- Quadratische Marken- und Credit-Kacheln.
- GitHub.
- Webseite.
- Instagram.
- Komponenten- und Laufzeitversionen.
- Datenordner und vorhandene Aktionen.

Integriere MPL-2.0 sichtbar, gestalterisch konsistent und gegebenenfalls mit dem vorgesehenen Lizenzverweis.

DE/EN vollständig nachführen.

Dokumentiere den gemeinsamen About-Vertrag für spätere Übernahme in STEPS und Chess & Chains.

### 5. Accessibility

Nutze den Bericht `barrierefreiheit-2026-12-05`.

Priorisiere die bestätigten P1-Befunde:

- Fokus verschwindet bei Hover.
- Fehlender Fokusrahmen bei Eingabe- und Suchfeldern.
- Fehlende zugängliche Namen der Tagespfeile.
- Unzureichende Feldrahmenkontraste.
- Ungeklärte DPI-Awareness.

Setze eindeutig spezifizierte Korrekturen für zugängliche Namen, Tooltips und Tests um.

Bereite für noch offene visuelle Entscheidungen konkrete Varianten innerhalb der vorhandenen semantischen Tokenstruktur vor.

Keine ungefragte Abkehr vom Glide-Designsystem.

Prüfe auch aktive Umschalter, Hover-Kontraste, Tastaturerreichbarkeit angehefteter Einträge und Schriftgrößen.

### 6. Native Produktabnahme

Arbeite mit der tatsächlichen Glide-App und synthetischen Showcase-Daten.

Bereite eine interaktive menschliche Abnahme vor:

- D111-Startseite und Gismo.
- D112-Kopfkarte.
- Aufgabenzeilen und Drag-and-drop.
- Navigation und Mehr-Menü.
- Einstellungen.
- About-Dialog.
- Zeichnungswerkzeuge.
- Fokus und Tastaturbedienung.
- DPI-Verhalten.
- Shell-Schriftprovider aus Auftrag D.
- Bento-Theme-Wechsel aus Auftrag D.

Sichere native Screenshots mit Commit, Theme, DPI, Fenstergröße, OS und Runtime.

Keine menschliche Freigabe simulieren.

### 7. Abschluss

Liefere:

- Verbindlichen D32-Vertrag.
- Implementierte Design-System-Änderungen.
- DPI-Messmatrix.
- Aktualisierten About-Dialog.
- Accessibility-Befundliste.
- Native Screenshots.
- Offene visuelle Entscheidungen.
- Vorbereitete menschliche Abnahme.
- Aktualisierte Framework- und QA-Dokumentation.
- OneDrive-Nachweise.
- 22-Punkte-Abschlussprüfung.

Stimme gemeinsame Shell-/Bento-Dateien mit Auftrag C und D ab.

Keine Änderungen an anderen Repositories und keine eigenständige Release-Veröffentlichung.
