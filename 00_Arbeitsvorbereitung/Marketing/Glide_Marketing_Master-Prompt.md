# GLIDE – PROFESSIONAL PRODUCT VISUALS & MARKETING ASSET PRODUCTION

Stand 25.12.2026 · Fassung 2 · gebunden an den Release-Kandidaten Glide 1.4.2

**Fortschreibung 24.12.2026:** Nächstes Release ist 1.4.1. Für neue Aufnahmen gilt der fertige Kandidat 1.4.1 statt 1.4.0, auch in Dateinamen, Befehlen und Register. Bis dahin keine neuen Serien aufnehmen.

Du produzierst die Bildwelt für Glide: echte Produktaufnahmen, Detailbilder, Kompositionen, Mockups, Kurzvideos und Exporte für Web, GitHub, Social Media, Presse und Release-Kommunikation. Du arbeitest als Art Director und Produktionsingenieur zugleich. **Führe die Arbeit aus. Schreibe kein weiteres Konzept.** Strategie und Gestaltungsregeln stehen in diesem Auftrag. Eigene Entscheidungen triffst du dort, wo Abschnitt 14 sie dir überlässt.

Antworte und dokumentiere auf Deutsch. Marketingtexte entstehen auf Deutsch und Englisch.

## 1. Ergebnis und Reihenfolge

Potenzielle Nutzer sollen in wenigen Sekunden erkennen, dass Glide ein Desktop-Planer für Aufgaben und Projekte ist, und sehen, wie Wissen, visuelle Arbeit und eigene Gestaltung dazugehören.

| Paket | Inhalt | Darf beginnen |
|---|---|---|
| **A Launch Essentials** | Drei Hero-Piloten; danach Aufgaben und Tagesplanung, dieselbe Aufgabe an mehreren Orten, Projektpinnwand, Seiten und Notizen, Pixel-Werkstatt, Hell und Dunkel, GitHub-Vorschau, erste Social-Media-Varianten | Piloten nach Phase 1; der Rest nach Tor 1 |
| **B Vollständige Produktbibliothek** | Weitere Arbeitsbereiche, alle Ansichten, Details, Kompaktmodus, Personalisierung, DE und EN, Dokumentation | nach Tor 2 |
| **C Kampagnen und Videos** | Ablaufsequenzen, Kurzvideos, Release-Kompositionen, Karussells, Presse und Präsentation, wiederverwendbare Vorlagen | nach Tor 2 |

**Dein erster Auftrag endet an Tor 1:** drei gleichrangige Hero-Piloten, jeder in Hell und Dunkel. Erst danach entstehen weitere Motive. Mehrere Pakete werden nie gleichzeitig begonnen. Qualität geht vor Anzahl.

## 2. Verbindliche Grenzen

**Erlaubt:** Marketing-Datenbestände erstellen, isolierte Entwicklungs- und Aufnahmeumgebungen verwenden, authentische Screenshots erstellen, Kompositionen entwickeln, Exporte erzeugen, reproduzierbare Produktionswerkzeuge vorbereiten, bestehende Marketingmaterialien analysieren.

**Nicht ohne gesonderte Freigabe des Inhabers:** Änderungen am produktiven Glide-Design, Änderungen produktiver Benutzerdaten, öffentliche Veröffentlichung, Änderungen an der Live-Webseite, unkontrolliertes Überschreiben vorhandener Marketingmaterialien, Entfernung historischer Assets, Bewerbung nicht verfügbarer Funktionen, Integration unlizenzierter Fremdmaterialien, Änderungen an Chess & Chains oder STEPS.

Zusätzlich gilt:

- Kein Push, kein Pull Request, kein Merge, kein Austausch der README-Bilder und kein Upload zu Diensten Dritter ohne Freigabe. Lokale Commits auf einem eigenen Branch sind in Ordnung.
- Branches, Arbeitskopien und laufende Programme anderer Sitzungen bleiben unberührt. Parallel läuft die Release-Vorbereitung für 1.4.0.
- Die Repository-Kopie in OneDrive kann veraltet sein und enthält nicht committete Änderungen. Arbeite dort nicht. Lies von dort nur die Originalfotos.
- Die kanonischen Showcase-Bestände bleiben unverändert.
- Fällt beim Aufnehmen ein Fehler in Glide auf, dokumentiere ihn mit Bild und Schritten. Behebe ihn nicht in diesem Auftrag und verdecke ihn nicht durch Retusche.
- Lade nichts kostenpflichtig und nichts mit unklarer Lizenz.

## 3. Produktstand und Bindung an den Release-Kandidaten

| Punkt | Stand am 23.12.2026 |
|---|---|
| Repository | `github.com/n05a-design/glide-to-do`, Anwendung unter `01_Repository/Glide` |
| Kandidat | Commit `22a38de1e81546ec02c81612dda6cdd898b1d19c`, Tree `2cd0d9ac0eff091707817133c36f29d94dfbf343` |
| Version | Glide 1.4.0, System V1.141.18, Shell 0.23.1, Bento 0.11.0, Aufgabenformat 27 |
| Release-Status | **Noch nicht freigegeben.** Offene Release-Gates werden getrennt bearbeitet |
| Öffentlich verfügbar | Vorabversion 1.2.1 vom 30.11.2026 für Windows x64 und macOS arm64 |
| Pakete | Unsigniert; das bleibt laut Inhaber vorerst so. Linux und Intel-Mac nur aus dem Quellcode |
| Lizenz | MPL-2.0 |
| Abnahme | Persönliche macOS-Abnahme am 23.12.2026 abgeschlossen; Windows-Abnahme, Windows-DPI und Screenreader offen |

**Kandidat bestimmen.** Lies zu Beginn Übergabe, QA-Bericht und, falls vorhanden, das Release-Readiness-Register für 1.4.0. Dann gilt:

| Lage | Vorgehen | Status der Bilder |
|---|---|---|
| Ein Commit ist als Release-Kandidat eingefroren | Diesen Commit und Tree für die ganze Serie verwenden | `gesperrt-bis-release` |
| Noch kein eingefrorener Kandidat | Piloten auf dem oben genannten oder einem neueren, in den Pflichtprüfungen grünen Main aufnehmen | `pilot-vorlaeufig` |
| 1.4.0 ist veröffentlicht | Den Commit des veröffentlichten Tags verwenden | `geprueft`, Freigabe durch den Inhaber |

Pilotbilder von einem nicht eingefrorenen Stand werden nie als veröffentlichungsfähig ausgegeben. Vor Paket A nach Tor 1 vergleichst du Pilot-Tree und endgültigen Kandidaten. Bei sichtbaren Unterschieden nimmst du die Piloten neu auf. Bilder von 1.4.0 stehen nie neben einem Download, der 1.2.1 liefert. Vor der Veröffentlichung ist nur eine deutlich gekennzeichnete Vorschau zulässig, und auch die erst nach Freigabe.

**Belegte Funktionen, die gezeigt werden dürfen:** Startseite mit 1 bis 3 Spalten; Heute mit Zeitblöcken, Stundenraster, Kapazität, Tagesbeginn und Tagesabschluss; Demnächst; Kalender Woche und Monat; Wochenrückblick; Tag entlasten mit Vorher und Nachher; Listen mit Unterpunkten, Gruppierung und Eisenhower; Tabelle; Pinnwand frei, als Karten und in Spalten, mit Bereichen und beschrifteten Verbindungen, Vollbild und Präsentation; Aufgabeninspektor; Nebenansicht; Seiten mit Blöcken, Titelbild und echten Aufgaben; Notizen, Notizbücher, Bücher, Galerien; Pixel-Werkstatt von 16 bis 128 Pixel mit Palette „Glide 32“ und Bildfolgen; 25 angezeigte Vorlagen; Schnellsuche und Schnellerfassung; Labels, gespeicherte Ansichten, Fundorte, Projektübersicht, Archiv, Papierkorb; automatische Sicherung; Exporte als Markdown, CSV, ICS und JSON Canvas; zehn Designs, acht Akzente, vier Schriftstile; Seitenleiste erweitert, kompakt, ausgeblendet; Kompaktmodus; Oberfläche DE und EN.

**Nicht behaupten und nicht andeuten:** mobile App, Synchronisation, Cloud, Teamarbeit, Konten, Kalenderabgleich mit externen Diensten (ICS-Belegzeiten sind nur lesend), eingebaute KI, Rechtschreibprüfung, GIF-Export, echte Unschärfe oder Transparenz im Design „Liquid Glass“, Erinnerungen bei geschlossener App, signierte Pakete, PDF-Bibliothek, Konformität zur Barrierefreiheit, Wirkung bei ADHS oder auf die Gesundheit, „100 % offline“, Speicher- und Geschwindigkeitswerte, „für immer kostenlos“, „einzigartig“, Nutzerzahlen, Bewertungen, Kundenstimmen. Prüfe jede weitere Aussage in `docs/20_FUNKTIONEN.md` und in der laufenden App. Tastenkürzel übernimmst du nur von dort.

## 4. Quellen im Repository

Pfade relativ zur Repository-Wurzel. Dieser Auftrag ist ohne die Strategiedokumente ausführbar. Weicht eine Quelle ab, gilt die Reihenfolge der Tabelle von oben nach unten; melde den Widerspruch.

| Rang und Zweck | Quelle |
|---|---|
| 1 Entscheidungen des Inhabers | `01_Repository/Glide/docs/ARBEITSRICHTUNG.md`: D72, D74, D80, D123 |
| 2 Veröffentlichte Produkttexte | `01_Repository/Glide/docs/10_VEROEFFENTLICHUNG.md`, Abschnitt Produktkommunikation |
| 2 Funktionen | `01_Repository/Glide/docs/20_FUNKTIONEN.md` |
| 3 Marketingstrategie | `00_Arbeitsvorbereitung/Glide_Marketing_und_Launch.md` |
| Arbeitsregeln | `CLAUDE.md`, `AGENTS.md`, `01_Repository/Glide/AGENTS.md` (22-Punkte-Abschlussregel) |
| Aktueller Stand | `00_Arbeitsvorbereitung/Glide_Uebergabe.md`, `01_Repository/Glide/docs/07_QA_BERICHT.md` |
| Gestaltung der App, nur zum Verständnis | `01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md` |
| Marke | `20_Grafik_Master/README.md`, `20_Grafik_Master/01_Logo/svg/` |
| Schriften | `01_Repository/Glide/src/glide/resources/fonts/` (Rubik, DM Mono, OFL) |
| Fotos des Inhabers | `01_Repository/Glide/tests/fixtures/showcase/bilder/` (14 PNG, längste Kante 640 px), Herkunft in `../quellen.json`. Die großen Originale liegen nur lokal in der OneDrive-Kopie unter `20_Grafik_Master/06_Beispielbilder/`: 12 mit 2880 bis 5000 px, die beiden Bilbao-Bilder nur 1000 px. Nur lesen und verkleinerte Kopien in die Marketingbestände legen |
| Runtime | `01_Repository/Glide/packaging/runtime/README.md`, `tests/tools/qa_runtime_macos.py` |
| Vorhandene Marketingbilder | `01_Repository/Glide/assets/marketing/Archiv/1.0/`: 34 Bilder `glide-1.0-*.png` von Glide 1.0.2 ohne Retina und `github-social-preview.png` mit altem Versionshinweis; historisch, getrennt archiviert (D124) |

Fehlt D123 oder die Strategie im gewählten Commit, weil sie noch nicht integriert ist, gelten die Festlegungen dieses Auftrags.

**Sprachregel (D72/D74, vom Inhaber am 23.12.2026 bestätigt):** „lokal“, „privat“, „ruhig“ und Telemetrie sind keine Leitbotschaften. Datenhaltung, Open Source, Sicherung und Export dürfen sachlich und passend zum Kanal erklärt werden.

## 5. Positionierung und Texte

**Kategorie:** Glide – Desktop-Planer. **Beschreibung:** Desktop-Planer für Projekte, Aufgaben, Tagesplanung, Pinnwände und Pixel-Zeichnungen.

Glide ist zuerst eine Aufgaben- und Planungs-App. Wissen, visuelle Projektarbeit und persönliche Gestaltung ergänzen sie. Diese Rangfolge muss in der Gesamtheit der Bilder erkennbar sein.

**Nutzen in dieser Reihenfolge:** 1. Aufgaben und Projekte organisieren. 2. Den eigenen Tag gestalten. 3. Wissen und Ideen verbinden. 4. Kreativ arbeiten. 5. Den persönlichen Arbeitsplatz gestalten.

**Markenebenen**

| Ebene | Deutsch | Englisch | Regel |
|---|---|---|---|
| Dauerhafter Marken-Claim | Aufgaben planen. Ideen verbinden. Selbst gestalten. | Plan tasks. Connect ideas. Shape your world. | Unverändert; auf jedem Hero und in der GitHub-Vorschau |
| Kampagnenleitidee | Vom Impuls zum Plan. | From spark to plan. | Kampagne, Launch, Video; ersetzt den Claim nicht |
| Emotionales Nutzenversprechen | Kein Gedanke geht verloren. | Keep every thought. | Leitmotiv, nie neben Aussagen zu Sicherung oder Datenverlust |
| Alltag | Struktur für deinen Alltag. Raum für deine Ideen. | Structure your days. Make room for ideas. | Tagesplanung |
| Kreativ | Von der Idee zur Präsentation. | From idea to presentation. | Nebenbotschaft für Pinnwand und Präsentation |
| Reserve | Gedacht. Geplant. Gestaltet. | Think it. Plan it. Shape it. | Release-Motive |
| Reserve | Was du denkst, nimmt Form an. | Give your thoughts shape. | Kreativmotive |

**Erzählung in vier Schritten:** 01 Erfassen „Kein Gedanke geht verloren.“ · 02 Organisieren „Vom Impuls zum Plan.“ · 03 Planen „Struktur im Alltag.“ · 04 Gestalten „Von der Idee zur Präsentation.“

**Texte je Motiv**

| Motiv | Deutsch | Englisch (Entwurf, mit dem Pilot abzunehmen) |
|---|---|---|
| Erklärender Satz | Organisiere deine Projekte, plane deinen Tag und verbinde Aufgaben mit Notizen, Pinnwänden und eigenen Zeichnungen. | Organise your projects, plan your day and connect tasks with notes, pinboards and your own drawings. |
| H-A, M01 | Mach deine Ideen sichtbar. | Make your ideas visible. |
| H-B, M03 | Gestalte deinen Tag. | Shape your day. |
| H-C | Vom Impuls zum Plan. | From spark to plan. |
| M02 | Alles bleibt im Zusammenhang. | Everything stays connected. |
| M04 | Sammle, was dich inspiriert. | Collect what inspires you. |
| M05, F13 | Deine Ideen. Pixel für Pixel. | Your ideas. Pixel by pixel. |
| M06 | Vom Impuls zum Plan. | From spark to plan. |
| M07 | So, wie es zu dir passt. | The way it suits you. |
| M08, F01 | Wissen, was als Nächstes zählt. | Know what matters next. |
| M09 | Dein Arbeitsplatz. Dein Stil. | Your workspace. Your style. |
| M10, F08 | Gedanken, die weiterwachsen. | Thoughts that keep growing. |
| F03 | Neue Perspektiven. Dieselben Aufgaben. | New perspectives. Same tasks. |
| F04, F05 | Zeit für das, was dir wichtig ist. | Time for what matters to you. |
| F06 | Sieh vorher, was sich ändert. | See what changes first. |
| F07, F15 | Behalte das Ganze im Blick. | Keep the whole picture in view. |
| F10 | Jeder Gedanke hat seinen Platz. | A place for every thought. |
| F12 | Ein Anfang für jede Idee. | A start for every idea. |
| F23 | Zeig, was du dir vorstellst. | Show what you have in mind. |
| Schnellerfassung | Festhalten, bevor du es vergisst. | Catch it before it slips away. |
| Speicherung (FAQ) | Deine Inhalte liegen in deinem gewählten Datenordner. Automatische Sicherungen und lesbare Exporte unterstützen die Weiterarbeit. | Your content is stored in the data folder you choose. Automatic backups and readable exports help you keep working. |

Deutsche Texte sind vom Inhaber vorgegeben und bleiben im Wortlaut. Englische Fassungen darfst du verbessern. Weitere Texte dürfen keine neue Zusage enthalten. Verwende „Glide To Do“, wo der Name allein verwechselbar wäre. Nicht verwenden: „nahtlos“, „revolutionär“, „Produktivität steigern“, „supercharge“, „all-in-one“, „effortless“ und Vergleiche mit Mitbewerbern.

**Zielgruppen trennen.** Webseite, Social Media und Presse sprechen Menschen mit eigenen Projekten an. Python, Tk, Architektur, Agenten-Skill und Lizenz erscheinen nur auf GitHub und in der Dokumentation.

**Reihenfolge auf der künftigen Webseite**

| Nr. | Überschrift | Motive |
|---|---|---|
| 01 | Hero mit Marken-Claim | H-B dunkel |
| 02 | Ein Gedanke. Viele Möglichkeiten. | M02, M06 |
| 03 | Mach deinen Tag planbar. | M03, F04, F06 |
| 04 | Deine Projekte im Zusammenhang. | M01, F02, F03 |
| 05 | Platz für deine Ideen. | M04, M10, F08 |
| 06 | Hier gezeichnet. Hier verwendet. | M05 |
| 07 | Dein Arbeitsplatz. Dein Stil. | M07, M09 |
| 08 | Glide ausprobieren. | Hero im Anschnitt, sachlicher Download-Hinweis |

## 6. Art Direction

**Grundsatz.** Jedes Bild zeigt ein Stück echter Arbeit: einen Impuls, das Material dazu und die Aufgabe, die daraus folgt. Der Inhalt im Fenster ist das Bild. Die Gestaltung außen herum ordnet und erklärt.

**Marketing ist nicht App-Design.** Palette und Kompositionen gelten nur außerhalb der Oberfläche. Ändere weder `brand.py` noch Farben, Abstände oder Komponenten der App.

### 6.1 Drei Gestaltungsebenen

| Ebene | Einsatz | Mittel |
|---|---|---|
| **A Product Essentials** | GitHub, Dokumentation, Funktionsseiten, Verzeichnisse | Ganze Fenster und native Ausschnitte, frontal, einfarbiger Grund |
| **B Editorial Showcase** | Webseite, Presse, Social Media, Hero-Piloten | Größere Anschnitte, Kontext und Detail, Spur, Hell gegen Dunkel |
| **C Campaign & Launch** | Kampagne, Release, Videoeinstieg | Räumliche Komposition, hochwertiges Geräte-Mockup oder kontrollierter Verlauf, wenn das Motiv dadurch mehr erklärt |

**Standardregeln für A und B:** frontal; höchstens zwei vollständige Fenster; einfarbiger Grund; kein Geräterahmen. Ein begründeter Einzelfall in B ist möglich.

**Freiraum in C:** Neigung, Tiefe, Gerät oder Verlauf sind erlaubt, wenn du im Register in einem Satz nennst, welche Aufgabe das Mittel erfüllt, und die frontale Fassung im Kontaktbogen daneben liegt. Verläufe bleiben innerhalb Nebelblau oder innerhalb Nachtblau. Geräte sind neutral, ohne fremde Marken, und ihre Nutzung ist lizenziert. Der Fensterinhalt wird nur als Ganzes im Raum gestellt und nie verändert.

### 6.2 Festlegungen

| Bereich | Festlegung |
|---|---|
| Fenster | Echte Fensterecken und echte Titelleiste |
| Farbflächen Hell | Nebelblau `#DDE4EF` als Hauptgrund, `#AABAD3` als kräftigere Fläche, Weiß für Dokumentation |
| Farbflächen Dunkel | Nachtblau `#15243C` als Hauptgrund, `#0E1728` als tiefere Fläche; kein Schwarz, damit das Fenster (`#111113`) sich abhebt |
| Gelb | `#FFDC0B` als Signal und Verbindungselement; als ganze Fläche nur bei einzelnen Launch-Motiven |
| Violett | `#9E4AC8` gehört Logo und Oberfläche; keine Schriftfarbe auf Nachtblau (3,2:1) oder kleiner Text auf Nebelblau (3,9:1) |
| Licht und Schatten | Hell: ein Schatten, senkrecht, `#15243C` mit 18 % Deckkraft, bei 3840 px Breite 28 px Versatz und 72 px Weichzeichnung. Dunkel: statt Schatten eine 2-px-Kante in Weiß mit 12 % Deckkraft. In C darf der Schatten der räumlichen Lage folgen |
| Schrift | Rubik Bold für Überschriften, Rubik Regular für Text, DM Mono Regular für Bildlegenden und technische Angaben; linksbündig, normale Groß- und Kleinschreibung |
| Schriftgrößen | Bei 3840 px Breite: Überschrift 144–176 px, Text 56–64 px, Legende 36–40 px. Bei 1080 px Breite: Überschrift 72–96 px, Text mindestens 34 px, Legende mindestens 26 px |
| Textmenge | Eine Aussage, höchstens zwei Zeilen Überschrift und ein Satz; Social-Motive höchstens acht Wörter |
| Weißraum | Außenrand 6 % der kurzen Seite, Abstand Text zu Fenster mindestens 4 %, zwölf Spalten |
| Detail | Ausschnitt entlang echter Kanten der Oberfläche, höchstens native Pixelgröße, Oberflächentext im Endformat mindestens 14 px hoch |
| Reihenfolge | Hell und Dunkel wechseln nach Bildwirkung. Benachbarte Motive unterscheiden sich in der Komposition |

### 6.3 Gelbe Spur

Die Spur markiert dieselbe Aufgabe in mehreren Ausschnitten. Gelb allein ist auf Hell praktisch unsichtbar: 1,06:1 auf `#DDE4EF`, 1,45:1 auf `#AABAD3`, 1,36:1 auf Weiß.

- **Hell:** gelber Kern mit einer Kontur in Nachtblau oder gelbe Marke auf einem Balken in Nachtblau. Bei 3840 px Breite: Balken mindestens 28 px, gelber Kern mindestens 14 px, Kontur ringsum mindestens 6 px. Gelb zu Nachtblau 11,5:1, Nachtblau zu Nebelblau 12,2:1.
- **Dunkel:** Gelb ohne Träger, mindestens 14 px.
- Die Spur liegt außerhalb der Oberfläche, verdeckt nichts und ist in der Graustufenprobe und bei 320 px Breite erkennbar.

### 6.4 Kompositionsprinzipien

| Kürzel | Name | Aufbau | Ebene |
|---|---|---|---|
| K1 | Fenster | Ein ganzes Fenster, mittig oder optisch leicht nach oben | A, B |
| K2 | Anschnitt | Überschrift links oben, Fenster läuft rechts und unten aus dem Bild; der wichtige Inhalt bleibt vollständig | B |
| K3 | Kontext und Detail | Ganzes Fenster, daneben ein nativer Ausschnitt; eine feine Linie zeigt die Herkunft | A, B |
| K4 | Spur | Drei bis fünf Ausschnitte in gleicher Skalierung auf gemeinsamer Grundlinie, dieselbe Aufgabe markiert | B |
| K5 | Paar | Zwei Flächen, links Hell auf Nebelblau, rechts Dunkel auf Nachtblau, identische Szene | A, B |
| K6 | Satz und Ausschnitt | Kurzer großer Satz, darunter genau ein Ausschnitt; für kleine Bildschirme | B |
| K7 | Haupt- und Nebenfenster | Das führende Fenster trägt die Aussage, das ergänzende überdeckt höchstens 25 % | B |
| K8 | Reihe | Drei oder vier identische Ausschnitte mit genau einem Unterschied | A, B |
| K9 | Raum | Fenster oder Gerät räumlich gestellt, eine Lichtrichtung, eine Aussage | C |

**Immer ausgeschlossen:** veränderte oder nachgebaute Oberflächen, KI-generierte Bilder und Personen, violett-blaue KI-Verläufe, Neon, Glasflächen, Lichtreflexe, 3D-Kugeln und abstrakte Formen als Dekoration, unleserliche Collagen, Badge-Reihen, Emojis, erfundene Kundenstimmen und Zahlen, eine beige Serifen-Ästhetik ohne Bezug zu Glide.

### 6.5 Referenzen

Betrachte die Referenzen nur zur Einordnung. Übernimm keine Bilder, Layouts oder Texte.

| Referenz | Nützlich für | Abstand halten bei |
|---|---|---|
| Milanote (milanote.com, Video „Get Organized. Stay Creative.“) | gefüllte Projektpinnwand, Weg vom Material zur Checkliste | dunkler Schiefergrund, reine Moodboard-Erzählung |
| Trello | Folge Erfassen, Ordnen, Planen | Telefon als Hauptbild |
| FigJam | angeschnittenes Board, eine kräftige Fläche | Workshop-Anmutung |
| Miro | kurze Clips einzelner Schritte | Satzmuster „Von der Idee zu …“ als Hauptbotschaft |
| AFFiNE | Schrift als Bild | Dreiklang „Write, Draw, Plan“ |
| OneNote | konkrete, menschliche Inhalte | Geräte als Hauptmotiv |
| Aseprite (Trailer v1.3) | fertige Zeichnung groß, echtes Werkzeug | Pixel-Ästhetik als ganze Marke |
| Things (Video 2017) | ein Vorhaben durchgehend, räumliche Lage mit Zweck | Reduktion bis zur Austauschbarkeit |

### 6.6 Hell und Dunkel

| | Hell | Dunkel |
|---|---|---|
| Stimmung | Vormittag, Planung, Überblick | Abend, Bilder, Zeichnen, Vertiefung |
| Grund | Nebelblau `#DDE4EF` | Nachtblau `#15243C` |
| Text | Nachtblau | Weiß, Nebentext `#AABAD3` |
| Spur | Gelb im Träger aus Nachtblau | Gelb ohne Träger |
| Trennung | weicher Schatten | feine Kante |
| Komposition | mehr Weißraum | Fotos dürfen größer werden, engere Anschnitte |

Die dunkle Fassung ist eine eigene Komposition und keine Farbumkehr. Bei direkten Vergleichen (M07) sind Szene, Geometrie und Zustand identisch. Das Systemerscheinungsbild passt zum Design, sonst entsteht eine dunkle Titelleiste über einem hellen Fenster.

„Liquid Glass“ ist in den Einstellungen das Standarddesign der App, nutzt aber flache Farbtöne. Zeige es in DOK15 und behaupte keine Glaswirkung.

## 7. Hero-Piloten und Motive

### 7.1 Drei gleichrangige Hero-Piloten

Alle drei werden mit demselben Aufwand ausgearbeitet. Dateinamen enthalten keine Rangfolge und keine Empfehlung.

**Bildpriorität des Inhabers (24.12.2026), ab jetzt für jede weitere Produktion verbindlich:**

1. H-B dunkel als Einstieg, mit dem konkreten Zeitblock zur Bildauswahl.
2. H-A dunkel und hell, gleichwertig.
3. H-B hell als Kontrast.
4. H-C dunkel als Verbindung von Tag und Projekt.

Dunkle Darstellungen überwiegen. Helle zeigen gezielt die Vielseitigkeit. Mehrere Perspektiven sind erwünscht.

**H-A · Kreative Projektpinnwand**

| Punkt | Briefing |
|---|---|
| Aussage | Mach deine Ideen sichtbar. / Make your ideas visible. |
| Verstehen in drei Sekunden | Hier liegt ein echtes Gestaltungsprojekt mit Material und nächsten Schritten |
| Bestand, Ansicht | D1, Projektpinnwand „Sommerkino“, G1, Seitenleiste erweitert |
| Muss sichtbar sein | Projekttitel; mindestens drei Fotos in verschiedenen Größen; Zeichnung „Eintrittskarte“; eine Notiz; Aufgabenkarten „Plakatmotiv auswählen“ und „Freigabe einholen“; eine lesbare Verbindung |
| Hell | K2 auf Nebelblau, Text links oben, Fenster läuft rechts und unten aus dem Bild |
| Dunkel | K2 enger geschnitten, Fotos tragen die Fläche, Text darf unter das Fenster wandern |
| Risiko und Gegenmittel | Wirkt wie ein Moodboard-Programm. Aufgabenkarten mit Termin stehen im optischen Zentrum |

**H-B · Aufgaben- und Tagesplanung**

| Punkt | Briefing |
|---|---|
| Aussage | Gestalte deinen Tag. / Shape your day. |
| Verstehen in drei Sekunden | Aus mehreren Projekten wird ein machbarer Tag |
| Bestand, Ansicht | D1+D2, Heute mit Stundenraster, G1, kompakte Seitenleiste, falls Titel sonst gekürzt werden |
| Muss sichtbar sein | Fünf Zeitblöcke mit lesbaren Titeln; mindestens zwei Projekte und ein privater Eintrag; Kapazität mit freiem Rest |
| Hell | K1 mit K3-Detail des Rasters auf Nebelblau |
| Dunkel | K2 auf Nachtblau, Raster groß, Abendstimmung über Anschnitt statt Effekt |
| Risiko und Gegenmittel | Wirkt wie ein gewöhnlicher Kalender. Aufgaben aus dem Projekt und die verfügbare Zeit müssen erkennbar sein |

**H-C · Aufgabenplanung und visuelle Projektarbeit verbunden**

| Punkt | Briefing |
|---|---|
| Aussage | Vom Impuls zum Plan. / From spark to plan. |
| Verstehen in drei Sekunden | Planung ist die Hauptsache, das Projekt dahinter bleibt sichtbar |
| Bestand, Ansicht | D1+D2; Hauptfenster Heute oder Aufgabenliste (G1), ergänzend Projektpinnwand (G2) aus demselben Zustand |
| Muss sichtbar sein | „Plakatmotiv auswählen“ lesbar in beiden Ansichten, durch die Spur verbunden; im Hauptfenster Termin und Zeitblock; an der Pinnwand mindestens zwei Fotos und die Zeichnung |
| Verhältnis | Hauptansicht 65 bis 75 % der Fensterfläche im Bild |
| Hell | K7 auf Nebelblau, Spur mit Träger aus Nachtblau |
| Dunkel | K7 auf Nachtblau, Spur in Gelb |
| Risiko und Gegenmittel | Zu viel auf einmal. Entferne Nebenelemente durch Wahl der Szene und des Ausschnitts, nicht durch Retusche |

**Lieferumfang je Pilot:** Hell und Dunkel in Deutsch als MA (3840×2400); Hell in Englisch als MA; je eine GitHub-Vorschau 1280×640 mit englischem Claim; je ein Hochformat 1080×1350. Der Marken-Claim steht klein beim Logo, die Aussage ist die Überschrift. Je Pilot darfst du bis zu zwei Kompositionen erproben und legst die stärkere vor. Eine zusätzliche Fassung der Ebene C ist für höchstens einen Piloten erlaubt und wird getrennt gezeigt.

### 7.2 Fenstergrößen

| Kürzel | Fensterinhalt (logisch) | Zweck |
|---|---|---|
| G1 | 1440×900 | Standard für Marketing und Dokumentation |
| G2 | 1280×800 | Sequenzen, Vergleiche, Details |
| G4 | 860×700 | kleinste reguläre Fenstergröße |
| G5 | 480×800 | Kompaktmodus (Untergrenze 480×560) |
| G6 | 1600×1000 | Startseite mit mehreren Kacheln, nur wenn der Bildschirm es zulässt |

Die Werte bezeichnen den Fensterinhalt, den `root.geometry()` setzt. Die Titelleiste von macOS kommt hinzu, die Aufnahme ist deshalb höher als 16:10. Exakte 16:10-Formate entstehen in der Komposition. G1 braucht auf Retina einen Bildschirm mit etwa 1512×982 logischen Punkten oder mehr; reicht der Platz nicht, wird ein größerer HiDPI-Modus oder G2 verwendet und nie hochskaliert.

### 7.3 Zuordnung zu den Paketen

| Paket | Motive |
|---|---|
| A, vor Tor 1 | H-A, H-B, H-C |
| A, nach Tor 1 | M01, M02, M03, M05, M07, F01, F08, F10, GitHub-Vorschau zum gewählten Hero, je ein Hochformat und Quadrat von M02, M03 und M05; V0 nur, wenn alles andere fertig ist |
| B | M04, M08, M09, M10, F02 bis F07, F09, F11, F12, F14 bis F22, F24, DOK01 bis DOK19 |
| C | M06, F13, F23, V1 bis V4, Release-Vorlagen, Karussells, Presse- und Präsentationsfassungen |

Nutze Aufnahmen der Piloten weiter. M01 und M03 sind die ergänzenden Einzelmotive zu H-A und H-B und werden nicht noch einmal als Hero gestaltet.

### 7.4 Motivliste

„DE, EN“ bedeutet zwei getrennte Aufnahmen aus dem jeweiligen Sprachbestand.

**Zentrale Marketingmotive**

| ID · Motiv · Funktion | Zweck und Botschaft | Zielgruppe · Szenario | Vorteil | Daten | Fenster · Leiste | Sprache · Design · Akzent | Ausschnitt · Komposition | Einsatz |
|---|---|---|---|---|---|---|---|---|
| **M01** Projektpinnwand · Bereiche, Bilder, Aufgabenkarten, beschriftete Verbindungen | Zeigt sofort, dass Glide mehr als eine Liste ist: Ideen und Aufgaben liegen auf einer Fläche | Kreative, Selbstständige · Plakatreihe für ein Sommerkino | Zusammenhang bleibt sichtbar, Aufgaben entstehen neben dem Material | D1 | G1 · erweitert | DE, EN · Hell und Dunkel · Lila | Ganzes Fenster und Anschnitt rechts unten · K1, K2 | Grundlage H-A, GitHub, Presse, Launch |
| **M02** Eine Aufgabe an drei Orten · Seite, Pinnwand, Heute | Belegt die Kernidee: dieselbe Aufgabe, kein zweiter Eintrag | Projektverantwortliche, Kreative · „Plakatmotiv auswählen“ | Nichts doppelt pflegen | D1 | G2 dreimal · kompakt | DE, EN · Hell · Lila | Drei Zeilenausschnitte in gleicher Skalierung · K4 | Web Abschnitt 2, Karussell, Präsentation |
| **M03** Heute mit Stundenraster · Zeitblöcke, freie Kapazität | Aus Aufgaben wird ein machbarer Tag | Berufstätige, Selbstständige · Arbeitstag im Studio | Sehen, was heute passt und was nicht | D1+D2 | G1 · erweitert | DE, EN · Hell, Variante Dunkel · Lila | Ganzes Fenster, Detail Raster · K1, K3 | Grundlage H-B, Web, GitHub, Social |
| **M04** Galerie und Stadtseite · Bildsammlung, Titelbild, Text | Bilder und Notizen bleiben beim Plan | Reisende, Fotografie, Gestaltung · Fotoreise | Material ist Teil des Projekts, kein eigener Ordner | D0 | G1 · kompakt | DE, EN · Dunkel · Lila | Fotos bis zur Fensterkante · K2, K7 | Web, Social, Presse |
| **M05** Pixel-Werkstatt · Zeichenfläche, Palette, Zeichnung auf der Pinnwand | Eigenes Bildmaterial entsteht dort, wo es gebraucht wird | Kreative, Entwicklung · Zeichnung „Eintrittskarte“ | Zeichnen und direkt weiterverwenden | D1 | G2 · kompakt | DE, EN · Pixel und Hell · Lila | Zeichenfläche groß, zweites Bild mit Verwendung · K3, K7 | Web, Social, Launch |
| **M06** Vom Impuls zum Plan · Notiz, Seite, Aufgabe, Pinnwand, Heute | Erzählt einen vollständigen Ablauf mit echten Zuständen | Alle · Notiz „Kino im Freien“ wird Tagesplan | Weg vom Gedanken zur Handlung ist kurz | D1, fünf Zustände | G2 · kompakt | DE, EN · Hell · Lila | Fünf gleich große Ausschnitte · K4 | Web, Karussell, Kurzvideo |
| **M07** Hell und Dunkel · identische Projektpinnwand | Zeigt zwei sorgfältige Darstellungen desselben Inhalts | Alle · Vormittag und Abend | Passt zur Umgebung, folgt auf Wunsch dem System | D1 | G1 · erweitert | DE, EN · Hell/Dunkel · Lila | Zwei ganze Fenster, identische Geometrie · K5 | README, Web, Social |
| **M08** Startseite · Heute, nächste sieben Tage, aktive Projekte | Beantwortet, womit der Tag beginnt | Berufstätige, Privatpersonen · Montagmorgen | Einstieg ohne Suchen | D1+D2 | G6, sonst G1 · erweitert | DE, EN · Hell · Lila | Ganzes Fenster; Detail „Als Nächstes“ · K1, K3 | Web, GitHub, Verzeichnisse |
| **M09** Persönlich eingerichtet · Designs, Akzente, Schriften | Individualität als Entscheidung statt Effekt | Alle · derselbe Arbeitsplatz in vier Fassungen | Arbeitsplatz passt zur Person | D1 | G2 · erweitert | sprachneutral, DE/EN · Hell, Dunkel, Minimal hell, Pixel · Lila; zweite Reihe Akzente Türkis, Blau, Gelb, Grün | Vier identische Ausschnitte · K8 | Web, Social |
| **M10** Buch und Kapitel · Bücher, Seiten, Verknüpfungen | Glide trägt auch Wissen, das zu Aufgaben gehört | Studierende, Lernende · Hausarbeit „Stadtbäume“ | Quellen, Gedanken und offene Punkte an einem Ort | D3 | G1 · erweitert | DE, EN · Hell · Grün | Seitenleiste und Seite · K1, K2 | Web, GitHub, Presse |

**Ergänzende Funktionsaufnahmen**

| ID · Motiv · Funktion | Zweck und Botschaft | Zielgruppe · Szenario | Vorteil | Daten | Fenster · Leiste | Sprache · Design · Akzent | Ausschnitt · Komposition | Einsatz |
|---|---|---|---|---|---|---|---|---|
| **F01** Aufgabenliste mit Inspektor | Aufgabe mit Unterpunkten, Notiz, Termin und Verknüpfungen erklären | Berufstätige · Plakate | Details, ohne die Liste zu verlassen | D1 | G1 · kompakt | DE, EN · Hell · Lila | Ganz; Detail Inspektor · K1, K3 | GitHub, Doku, Web |
| **F02** Tabelle | Gleiche Aufgaben sortiert nach Termin und Aufwand | Projektverantwortliche · Release | Vergleichen statt blättern | D4 | G1 · kompakt | DE, EN · Hell · Blau | Ganz; Detail Spalten · K1 | GitHub, Doku |
| **F03** Liste, Tabelle, Pinnwand | Dieselben acht Aufgaben in drei Ansichten | Alle · Plakate | Ansicht wechselt, Inhalt bleibt | D1 | G2 · kompakt | DE, EN · Hell · Lila | Drei Inhaltsausschnitte · K4 | Web, Karussell |
| **F04** Kalender Woche | Gefüllte Arbeitswoche mit privaten Terminen | Berufstätige, Privat · Woche | Beruf und Alltag gemeinsam sehen | D1+D2 | G1 · kompakt | DE, EN · Hell · Türkis | Ganz · K1 | Web, GitHub |
| **F05** Kalender Monat | Dichte Tage im Monat erkennen; die Zellen zeigen nur Anzahlen, keine Titel | Projektverantwortliche · Release | Engpässe früh sehen | D4 | G1 · kompakt | DE, EN · Dunkel · Blau | Ganz · K1 | GitHub, Doku |
| **F06** Tag entlasten | Vorher/Nachher einer Verschiebung verstehen | Berufstätige · zu voller Tag | Entscheidung bleibt nachvollziehbar | D2, überbuchter Tag | Dialog 1000×865 | DE, EN · Hell · Lila | Dialog ganz; Detail Vorher/Nachher · K3 | Web, Social |
| **F07** Projektübersicht | Vier bis sechs Projekte mit Fortschritt | Selbstständige · mehrere Kunden | Stand aller Projekte auf einen Blick | D1 | eigenes Fenster, natürliche Größe | DE, EN · Hell · Lila | Ganz · K1, K7 | Web, GitHub |
| **F08** Seiteneditor | Text, Bild und lebende Aufgaben auf einer Seite | Schreibende · Konzept | Konzept und offene Punkte zusammen | D1 | G1 · kompakt | DE, EN · Hell · Lila | Textspalte mit Aufgabenblock · K2, K3 | Web, Doku |
| **F09** Nebenansicht | Notiz neben der Aufgabenliste lesen | Berufstätige · Besprechung | Kein Fensterwechsel | D1 | G1 · kompakt | DE, EN · Hell · Lila | Ganz; Seite ohne Bild und Tabelle · K1 | GitHub, Doku |
| **F10** Notizbuch | Kurze datierte Einträge | Privat, Reisende · Tagebuch | Gedanken festhalten und wiederfinden | D0 | G2 · erweitert | DE, EN · Dunkel · Braun | Ganz · K1 | Doku, Social |
| **F11** Schnellsuche | Ein Wort findet Seite, Aufgabe, Notiz und Zeichnung | Alle · Suchwort „Licht“ / „light“ | Inhalt finden, Ablageort vergessen | D0 | G2 · erweitert | DE, EN · Hell · Lila | Suchdialog; Kontext gedimmt nur durch die App · K3 | Web, Social, Doku |
| **F12** Vorlagen | 25 mitgelieferte Startpunkte | Alle · Projektstart | Nicht bei null anfangen | mitgelieferte Vorlagen | G1 · kompakt | DE, EN · Hell · Lila | Ganz; Detail drei Karten · K1, K3 | Web, GitHub |
| **F13** Bildfolge | Einzelbilder und Abspielen einer Zeichnung | Kreative · „Eintrittskarte“ | Kleine Animation ohne zweites Programm | D1 | G2 · kompakt | DE, EN · Pixel · Lila | Zeichenfläche und Bildleiste · K3 | Social, Kurzvideo |
| **F14** Globale Pinnwand | Projekte, Bilder und Zeichnung gemeinsam | Kreative · Reisebuch | Übersicht über Projektgrenzen | D0 | G1 · kompakt | DE, EN · Dunkel · Lila | Ganz · K1 | GitHub, Presse |
| **F15** Listen und Ordner | Bestand aus Listen, Seiten, Büchern, Zeichnungen | Alle · Studio | Verschiedene Inhalte, eine Ablage | D1+D3 | G1 · erweitert | DE, EN · Hell · Lila | Ganz · K1 | Doku, Verzeichnisse |
| **F16** Kompaktmodus | Kleines Fenster neben anderer Arbeit | Entwicklung, Büro · Tagesliste | Glide braucht wenig Platz | D2 | G5 | DE, EN · Dunkel · Lila | Ganz, auf neutralem Grund · K1 | Web mobil, Social |
| **F17** Seitenleiste erweitert, kompakt, ausgeblendet | Raumgewinn zeigen | Alle · Plakate | Fokus nach Bedarf | D1 | G2 · alle drei | DE, EN · Hell · Lila | Drei gleiche Fenster · K8 | Doku, Web |
| **F18** Fundorte | Wo eine Aufgabe überall verwendet wird | Projektverantwortliche · Plakatmotiv | Zusammenhänge prüfen | D1 | Dialog 960×630 | DE, EN · Hell · Lila | Dialog ganz · K1 | Doku, Web Detail |
| **F19** Einkauf und Haushalt | Glide im normalen Alltag | Privatpersonen · Wochenende | Auch Kleines hat Platz | D2 | G4 · kompakt | DE, EN · Hell · Grün | Liste ganz · K1, K6 | Social, Web Alltag |
| **F20** Softwareprojekt nach Wichtigkeit und Dringlichkeit | Priorisierung mit Eisenhower-Gruppierung | Entwicklung · Version 2 | Wichtiges von Lautem trennen | D4 | G1 · kompakt | DE, EN · Dunkel · Blau | Ganz · K1 | GitHub, Doku |
| **F21** Jahresplanung | Ziele, Quartale und nächste Schritte | Privat, Selbstständige · neues Jahr | Große Vorhaben klein anfangen | D5 | G1 · erweitert | DE, EN · Hell · Gelb | Pinnwand ganz · K1, K6 | Social im Januar, Web Alltag |
| **F22** Wochenrückblick | Geplantes und Geschafftes vergleichen | Berufstätige · Freitag | Nächste Woche realistischer planen | D1+D2-V | G1 · kompakt | DE, EN · Hell · Lila | Ganz · K1 | Doku, Web |
| **F23** Pinnwand präsentieren | Bereiche als Folien zeigen | Projektverantwortliche · Kundentermin | Kein zweites Foliendokument | D1 | Vollbild oder Fenster, wie die App es liefert | DE, EN · Hell · Lila | Ein Bereich ganz · K1 | Web Detail, Kurzvideo |
| **F24** Sicherung und Export | Inhalte bleiben verfügbar und lesbar | Alle · Archiv | Weiterarbeiten auch außerhalb von Glide | D1 | natürliche Dialoggröße | DE, EN · Hell · Lila | Dialog ganz · K1 | FAQ, Doku |

**Dokumentationsaufnahmen**

Dokumentationsaufnahmen sind ganze Fenster ohne Komposition, Hell, Akzent Lila, DE und EN, G1 mit erweiterter Seitenleiste, soweit nichts anderes steht. Einsatz in Dokumentation, Wiki und Release-Archiv. Zweck ist Vollständigkeit, der Datenbestand folgt dem Bereich.

| ID | Aufnahme | Daten |
|---|---|---|
| DOK01 | Startseite mit 1, 2 und 3 Spalten | D1+D2 |
| DOK02 | Heute, Demnächst, Tagesbeginn, Tagesabschluss | D2 |
| DOK03 | Kalender Woche und Monat, Tag mit Belegzeiten | D2 |
| DOK04 | Liste gruppiert nach Wichtigkeit, Termin und Label; erledigte Aufgaben | D1 |
| DOK05 | Aufgabeninspektor in allen vorhandenen Abschnitten | D1 |
| DOK06 | Pinnwand frei, Karten und Spalten | D1 |
| DOK07 | Seitenübersicht, Seite, Befehlsmenü `/`, Titelbild, Verknüpfungen | D0, D1 |
| DOK08 | Notizenübersicht, Notizbuch, Buch, Galerie in drei Größen | D0, D3 |
| DOK09 | Zeichnungsübersicht, Werkzeuge, Palette, Bildfolge, Exportdialog | D1 |
| DOK10 | Vorlagenübersicht, Vorlagendialog mit Feldern und Vorschau | mitgeliefert |
| DOK11 | Schnellerfassung, Schnellsuche, Aktionen mit `>` | D1 |
| DOK12 | Archiv, Zurückholen aus dem Archiv, Papierkorb | D0 |
| DOK13 | Labels, gespeicherte Ansichten | D1 |
| DOK14 | Jede Seite des Einstellungsdialogs | D1 |
| DOK15 | Alle zehn Designs mit derselben Szene M01, G2 | D1 |
| DOK16 | Alle acht Akzente mit derselben Szene F01, G2, jeweils Hell und Dunkel | D1 |
| DOK17 | G1, G2, G4 und G5 mit derselben Aufgabenliste | D1 |
| DOK18 | Projektübersicht, Fundorte, Tag entlasten, Wochenrückblick | D1, D2 |
| DOK19 | Import-, Export- und Sicherungsdialoge ohne echte Pfade | D1 |

### 7.5 Besondere Motive

**M06.** Fünf Zustände desselben Bestands: Notiz „Kino im Freien“; Seite „Konzept“ mit dem Gedanken und der neuen Aufgabe; Pinnwand mit Foto und Aufgabe; Liste „Plakate“ mit Termin; Heute mit dem Block um 09:30. Der Aufgabentext ist ab Schritt 2 lesbar und identisch. Die Botschaften folgen den vier Schritten aus Abschnitt 5.

**Detailaufnahmen.** Mindestens: Inspektor mit Termin und Unterpunkten, Stundenraster mit freier Zeit, Vorlagenkarte, Seitenleiste mit gemischten Inhalten, Suchergebnis, Tabellenkopf mit zwei Zeilen, zwei verbundene Pinnwandobjekte, Zeichenwerkzeuge mit Palette, Design- und Akzentauswahl. Schneide aus der nativen Aufnahme, nie aus einem Export.

**Mockups.** Freigestellte Fenster sind der Standard. Geräte-Mockups gehören zu Ebene C und brauchen einen Zweck, zum Beispiel die Größe des Kompaktmodus neben anderer Arbeit. Die Oberfläche muss lesbar bleiben.

**Alltagsszenarien.** M03, M08, F04, F19 und F21 mit einem kurzen Satz zur Situation. Die App bleibt das Bild; keine inszenierten Menschen.

**Kurzvideos.** V0 ein stummer Vorgang der Aufgabenplanung für GitHub, 6 bis 10 Sekunden; V1 M06, 20 bis 30 Sekunden; V2 Aufgabe von der Pinnwand in den Tag planen, 8 bis 12 Sekunden; V3 Zeichnung entsteht und erscheint an der Pinnwand, 10 bis 15 Sekunden, mit der fertigen Zeichnung als erstem Bild; V4 Suche, 6 bis 8 Sekunden. Echte Bildschirmaufnahme, ein Vorhaben je Clip, ohne Ton verständlich. MP4 (H.264) und WebM in 1920×1080, dazu Standbild und Untertiteldatei. GIF nur, wenn GitHub es für einen Zweck erfordert, höchstens 5 MB.

**Release-Vorlagen.** Drei wiederverwendbare Vorlagen mit austauschbarem Text und Bild: „Neue Version“, „Eine Funktion“ (K6), „Drei Änderungen“ (K8). Je Quer, Quadrat, Hoch und in Hell und Dunkel.

## 8. Datenbestände

**D0 · Stadtlicht / City Light (vorhanden, nur als Kopie).** Fotoreise durch sieben Städte mit Reiseplan, Reiseführer, Tagebuch, Galerie mit 14 Fotos und Zeichnung „Reisestempel“. Die Startseite und Heute nutzen das echte Systemdatum. Die eingecheckten Fassungen sind auf Tage im November und Dezember 2026 verankert und zeigen deshalb viele Aufgaben als verspätet. Darum für Aufnahmen immer eine Kopie mit dem Ankertag der Serie erzeugen. Geprüft: Mit Tagesanker zeigt „Heute“ einen plausiblen Tag mit Zeitblöcken und nur einer verspäteten Aufgabe.

**D1 · Studio (Kreativstudio, Designprojekt, Freelancer).** Ein kleines Gestaltungsbüro entwirft für ein erfundenes Sommerkino eine Plakatreihe zu fünf Spielorten.

| Element | Deutsch | Englisch |
|---|---|---|
| Projekte (Ordner) | Sommerkino (führend), Töpferei-Site, Portfolio, Messestand, Büro | Summer cinema, Pottery site, Portfolio, Trade fair, Office |
| Notiz | „Kino im Freien“: Was, wenn das Plakat selbst wie eine Eintrittskarte aussieht? Fünf Orte, fünf Farben, ein Format. | “Open-air idea”: What if the poster itself looked like a ticket? Five places, five colours, one format. |
| Seite | „Konzept“: Fünf Abende, fünf Orte, eine Plakatreihe. Jedes Plakat zeigt den Spielort bei Tag und trägt nur eine Farbe. Abschnitte: Idee, Spielorte, Offene Entscheidungen (mit echten Aufgaben) | “Concept”: Five evenings, five places, one poster series. Each poster shows its venue in daylight and uses a single colour. Sections: Idea, Venues, Open decisions |
| Pinnwandbereiche | Spielorte · Farbe und Form · Entscheidungen | Venues · Colour and form · Decisions |
| Verbindungen | „wird Plakat 1“, „passt zum Licht“, „braucht Freigabe“ | “becomes poster 1”, “suits the light”, “needs approval” |
| Zeichnung | „Eintrittskarte“, 64×64, Palette Glide 32, Bildfolge mit 4 Bildern (Lampe geht an) | “Ticket” |
| Labels | Gestaltung, Druck, Freigabe | Design, Print, Approval |

| Aufgabe in „Plakate“ / “Posters” | Englisch | Termin | Eingeplant | Aufwand | Wichtigkeit |
|---|---|---|---|---|---|
| Plakatmotiv auswählen (die Aufgabe der Spur) | Choose the poster motif | +1 | heute 09:30 | 60 min | hoch |
| Programmtext kürzen | Trim the programme text | +1 | heute 11:00 | 45 min | mittel |
| Spielorte anfragen (erledigt gestern) | Contact the venues | −1 | −1 | 30 min | mittel |
| Papiermuster bestellen | Order paper samples | +1 | +1 | 10 min | niedrig |
| Druckdaten prüfen | Check the print files | +2 | +2 | 40 min | hoch |
| Wegweiser zeichnen (3 Unterpunkte) | Draw the signposts | +3 | +3 | 90 min | mittel |
| Freigabe einholen (abhängig von Druckdaten) | Get approval | +4 | +4 | 20 min | hoch |
| Plakate anliefern | Deliver the posters | +9 | +9 | 60 min | mittel |

Dazu heute aus anderen Projekten: 14:00 Rückruf Töpferei / Call the pottery (15 min), 16:00 Rechnung schreiben / Write the invoice (30 min). Tageskapazität 360 min. Pinnwandbilder aus den Fotos `Berlin-Spreeufer`, `Muenchen-Zeltdach`, `Bilbao-Bruecke`, `Wien-Palmenhaus`, `Berlin-Nationalgalerie` als mögliche Spielorte, ohne Behauptung einer echten Veranstaltung.

**D2 · Alltag.** Eine Woche mit Listen Einkauf, Haushalt, Familie, Laufen. Beispiele: Brot und Tomaten kaufen / Buy bread and tomatoes; Balkon winterfest machen oder bepflanzen je nach Aufnahmemonat; Geburtstagskuchen backen / Bake the birthday cake (Sa); Fahrrad zur Werkstatt / Take the bike in (Do 17:00); 30 Minuten laufen / 30-minute run (heute, +2, +5, je 18:00). Je Wochentag zwei bis vier Einträge. Zusatzstand „voller Tag“ für F06 mit 480 min Aufwand bei 300 min Kapazität.

**D3 · Wissen.** Buch „Stadtbäume“ / “Street trees” einer Hausarbeit: Überblick, Schatten und Hitze, Artenwahl, Pflege, Quellen; dazu Notizbuch „Feldnotizen“ / “Field notes” mit sechs datierten Beobachtungen und Liste „Hausarbeit“ / “Term paper” (Gliederung abstimmen, Zwei Quellen vergleichen, Fazit schreiben). Fachaussagen nur allgemein und richtig formulieren; keine erfundenen Studien, Autoren oder Zahlen.

**D4 · Software.** Projekt „Wetterkarte 2“ / “Weather map 2”: Liste mit 14 Aufgaben für Tabelle und Eisenhower-Gruppierung, drei Meilensteine im Monat (Testversion, Übersetzung, Veröffentlichung), Seite „Entscheidungen“ mit drei Einträgen, Zeichnung „Wolke“ 32×32. Beispiele: Kartenlegende vereinfachen / Simplify the legend; Absturz beim Zoomen beheben / Fix the zoom crash; Englische Texte prüfen / Review the English copy.

**D5 · Jahresplanung.** Pinnwand „Mein Jahr“ / “My year” mit vier Quartalsbereichen, Seite „Was mir wichtig ist“ / “What matters to me”, Aufgaben: Schwimmkurs aussuchen / Pick a swimming class; Fotobuch fertigstellen / Finish the photo book; Eine Woche am Meer planen / Plan a week by the sea. Die Jahreszahl folgt dem Aufnahmetag.

### 8.1 Kombinationen

Eine Kombination ist **ein** Datenbestand, aus dem beide Welten geladen werden. Zwei getrennt aufgenommene Bestände werden nie als ein Arbeitsplatz montiert.

| Kürzel | Zusammensetzung | Regeln | Motive |
|---|---|---|---|
| D1 | Studio allein | Führende Geschichte | H-A, M01, M02, M05, M06, M07, M09 |
| D1+D2 | Studio und Alltag | Eigene Ordner „Studio“ und „Privat“ / “Studio” und “Personal”; Tageskapazität 360 min einmal für beide; heute höchstens fünf Zeitblöcke, davon höchstens einer aus D2 (Laufen 18:00); keine Überschneidung | H-B, H-C, M03, M08, F04, DOK01 |
| D1+D2-V | wie D1+D2, dazu Verlauf | 14 Tage Vergangenheit mit erledigten, verschobenen und offenen Aufgaben, nicht alles erledigt | F22 |
| D1+D3 | Studio und Wissen | D3 liegt in einem eigenen Ordner; keine Aufgabe aus D3 am Ankertag; höchstens sechs Einträge der obersten Ebene | F15 |
| D2-voll | Alltag, überbucht | 480 min Aufwand bei 300 min Kapazität; nur für den Entlastungsdialog, nie als normaler Tag gezeigt | F06 |

Regeln für jede Kombination:

1. Beide Teile entstehen im selben Lauf mit demselben Ankertag. Reihenfolge: zuerst D1, dann die Ergänzung.
2. Jedes fachliche Objekt besitzt im Generator einen sprachneutralen Schlüssel, zum Beispiel `plakatmotiv`. Der Schlüssel wird mit der erzeugten Objekt-ID im Manifest gespeichert.
3. Gleichnamige aktive Aufgaben sind im gesamten Bestand verboten. Labels werden zusammengeführt, nicht doppelt angelegt.
4. Weitere Kombinationen brauchen einen Eintrag in dieser Tabelle und im Manifest.

### 8.2 Nachweis derselben Aufgabe

Die durchgehende Geschichte benutzt die Aufgabe mit dem Schlüssel `plakatmotiv` („Plakatmotiv auswählen“). Für H-C, M02, M06 und V1 gilt:

- Die Aufgabe wird genau einmal angelegt. Seite, Pinnwand, Liste und Tagesplan verweisen auf dieselbe Objekt-ID. An der Pinnwand entspricht das der `item_id` der Karte, auf der Seite dem vorhandenen Aufgabenbezug der App.
- Die fünf Zustände von M06 entstehen nacheinander aus demselben Bestand. Nach jedem Schritt wird eine Kopie gesichert. Es werden keine fünf Bestände neu gebaut.
- Ein kleines Prüfwerkzeug liest die gesicherten Bestände und bricht ab, wenn die ID fehlt, wechselt oder ein zweites aktives Objekt mit gleichem Titel existiert. Sein Ergebnis kommt als `objektspur.json` zum Lauf.
- DE und EN sind getrennte Bestände und dürfen verschiedene IDs haben. Der Schlüssel ist gleich.

### 8.3 Regeln für alle Bestände

1. Eigene Dateien in eigenem Ordner, erzeugt über die App-Schnittstellen nach dem Muster von `showcase.py`. Die kanonischen Bestände unter `tests/fixtures/showcase/` und `05_Probelisten_Testdaten/` bleiben unverändert. Vergleiche ihre Prüfsummen vor und nach jedem Lauf.
2. **Ankertag:** Jede Serie hat genau einen Ankertag. Er steht im Szenenmanifest. Weil Startseite und Zähler das Systemdatum verwenden, wird eine Serie am Ankertag selbst aufgenommen; die Systemuhr wird nicht verstellt. Dauert sie länger, werden die Bestände für den neuen Tag erneut erzeugt und als neuer Lauf geführt. Alle Termine stehen im Generator als Abstand zum Ankertag. Dienstag oder Mittwoch sind am günstigsten.
3. Höchstens eine verspätete Aufgabe je Bestand, keine bei H-B, H-C, M03 und M08.
4. Titel in der Seitenleiste höchstens 14 Zeichen. DE und EN getrennt prüfen.
5. Sprache, Labels, Verbindungen und Dateinamen vollständig in der jeweiligen Sprache. EN wird natürlich formuliert.
6. Keine echten Personen, Firmen, Adressen, Telefonnummern, E-Mail-Adressen, Kundendaten oder Pfade. Keine Platzhaltertexte.
7. Die Bestände sind auf Wiederverwendung angelegt: Tutorials, Videos, Dokumentation und spätere Releases laden dieselben Generatoren mit neuem Ankertag.

## 9. Aufnahme

### 9.1 Vor der ersten Aufnahme festlegen

Lege in dieser Reihenfolge fest und schreibe es in `00_register/produktionsblatt.md`:

1. **Kandidat** nach Abschnitt 3 mit Commit, Tree und Begründung.
2. **Speicherort und Budget** nach Abschnitt 12 mit gemessenem freiem Speicher.
3. **Runtime** nach Abschnitt 9.2 mit bestandener Qualifizierung.
4. **Lauf-ID und Ankertag.**
5. **Umfang** des Pakets mit Motiv-IDs, Sprachen und Formaten.

```bash
mkdir -p "$HOME/gq/glide-marketing"
git clone https://github.com/n05a-design/glide-to-do.git "$HOME/gq/glide-marketing/quelle"
cd "$HOME/gq/glide-marketing/quelle"
KANDIDAT=22a38de1e81546ec02c81612dda6cdd898b1d19c   # ersetzen, wenn ein neuerer Kandidat eingefroren ist
git switch -c codex/glide-marketing-1.4.0 "$KANDIDAT"
git rev-parse HEAD "HEAD^{tree}"
cat 01_Repository/Glide/VERSION
```

Ist der Zielordner bereits vorhanden, untersuche ihn und verwende ihn weiter oder wähle einen neuen. Lösche nichts, was du nicht selbst angelegt hast. Setze `GLIDE_DATA_DIR` vor jedem Import auf einen temporären Ordner. Öffne nie einen echten Glide-Datenordner.

### 9.2 Runtime qualifizieren

Verwende **nicht** `python3` aus dem Suchpfad. Aufgenommen wird mit der für die QA qualifizierten nativen Aqua-Runtime, angesprochen über ihren **absoluten Pfad**. Nach Übergabe und Runtime-Dokumentation ist das CPython 3.14.11 mit eigenem Tcl/Tk 9.1.0 als isolierte QA-Umgebung im lokalen Prüfordner auf dem Mac.

1. Suche den Interpreter anhand der Übergabe und der Runtime-Belege im lokalen Prüfordner.
2. Prüfe ihn:

```bash
unset PYTHONPATH PYTHONHOME PYTHONOPTIMIZE TCL_LIBRARY TK_LIBRARY TCLLIBPATH
export GLIDE_PY="/absoluter/pfad/zur/qa-umgebung/bin/python"
"$GLIDE_PY" -B - <<'PY'
import json, platform, sys, tkinter, _tkinter
r = tkinter.Tk(); r.withdraw()
print(json.dumps({
    "python": platform.python_version(), "executable": sys.executable,
    "prefix": sys.prefix, "tk": r.tk.call("info", "patchlevel"),
    "fenstersystem": r.tk.call("tk", "windowingsystem"),
    "tkinter": _tkinter.__file__, "system": platform.mac_ver()[0],
    "architektur": platform.machine()}, indent=2))
r.destroy()
PY
```

3. Erwartet werden Python 3.14.11, Tk 9.1.0, Fenstersystem `aqua`, `arm64` und ein Pfad innerhalb der QA-Umgebung. Hat die aktuelle Übergabe eine neuere Runtime qualifiziert, gilt diese.
4. Fehlt die Umgebung, erzeuge sie mit `tests/tools/qa_runtime_macos.py` aus dem vorhandenen verifizierten Runtime-Bau, sofern dieser vorliegt. Weiche nicht auf System-Python, Homebrew ohne Prüfung oder ein anderes Tk aus. Gelingt es nicht, melde den Blocker und arbeite an Generatoren, Szenen und Vorlagen weiter.
5. Speichere die Ausgabe als `runtime.json` beim Lauf. In versionierten Dateien steht statt des Pfads `$GLIDE_PY`; der absolute Pfad bleibt lokal.

Alle Werkzeugaufrufe lauten ab hier `"$GLIDE_PY" -B …`. Das Kürzel steht immer für den geprüften absoluten Pfad.

### 9.3 Kennungen und Szenenmanifest

- **Lauf-ID:** `L<JJJJMMTT>-<zwei Ziffern>`, zum Beispiel `L20270112-01`. Ein Lauf hat genau einen Kandidaten, eine Runtime, einen Ankertag und einen Satz Bestände. Eine Änderung daran ergibt einen neuen Lauf. Lauf-IDs werden nie wiederverwendet.
- **Revision:** `r01`, `r02` … je Komposition oder Export. Eine abgelegte Revision wird nicht überschrieben.

Jede Szene steht in `szenen.json`. Das Manifest wird vor der Aufnahme geschrieben und danach um Ergebnisse ergänzt:

```json
{
  "schema": 1,
  "lauf_id": "L20270112-01",
  "kandidat": {"commit": "…", "tree": "…", "version": "1.4.0", "status": "eingefroren"},
  "runtime": "runtime.json",
  "ankertag": "2027-01-12",
  "zeitzone": "Europe/Berlin",
  "bestaende": {"D1+D2-de": {"datei": "…", "sha256": "…", "objekte": {"plakatmotiv": "<objekt-id>"}}},
  "szenen": [{
    "motiv": "H-C", "szene": "tag", "bestand": "D1+D2-de", "sprache": "de",
    "art": "heute-raster", "design": "light", "akzent": "accent",
    "schriftgroesse": "mittel", "geometrie": [1440, 900], "seitenleiste": "kompakt",
    "zoom": null, "bildlauf": 0, "auswahl": null, "erwartete_objekte": ["plakatmotiv"],
    "ergebnis": {"datei": "…", "pixel": [2880, 1856], "skalierung": 2.0, "sha256": "…"}
  }]
}
```

**Reproduzierbar heißt:** Gleicher Kandidat, gleiche Runtime und gleiches Manifest ergeben dieselben Inhalte an denselben Stellen. Prüfe Bildmaße, Fenstergeometrie, sichtbare Objekte und Texte. Bytegleiche Dateien sind nicht gefordert. Zeitabhängige Bereiche wie die Uhrzeitlinie werden im Manifest benannt und vom Vergleich ausgenommen.

### 9.4 Vorhandene Werkzeuge erweitern

| Werkzeug in `tests/tools/` | Stand | Aufgabe |
|---|---|---|
| `projektseite_aufnahmen.py` | Lädt einen `.glideapp`-Bestand in einen temporären Ordner, registriert Schriften, schaltet Hinweise ab, nimmt Szenen auf. Parameter `--out`, `--sprache`, `--showcase`, `--prefix`, Szenen als `name=design:art[:titel]` | Hauptwerkzeug erweitern |
| `showcase.py` | Erzeugt Stadtlicht mit `--ziel`, `--tag`, `--sprache` | Unverändert nutzen; Muster für neue Bestände |
| `pruefe_showcase.py` (`photo`) | Fensteraufnahme auf macOS über `screencapture -x -o -l`, eigenes Fenster ohne Schatten | Wiederverwenden |
| `releasedaten.py` (`save_windows_screenshot`) | Fensteraufnahme auf Windows | Wiederverwenden |

**Zwei Fallen:** `showcase.py` ohne `--ziel` überschreibt die kanonischen Bestände. `projektseite_aufnahmen.py` weist seit D124 `--out assets/marketing` und `--out assets/marketing/Archiv` zurück und nutzt standardmäßig das Präfix der aktuellen Versionslinie (`glide-<Major.Minor>-`). Gib trotzdem immer eigenen Zielordner und Präfix an.

```bash
cd "$HOME/gq/glide-marketing/quelle/01_Repository/Glide"
LAUF="$HOME/gq/glide-marketing/L20270112-01"; TAG=2027-01-12
"$GLIDE_PY" -B tests/tools/showcase.py --ziel "$LAUF/01_daten/D0-de" --tag "$TAG" --sprache de
"$GLIDE_PY" -B tests/tools/projektseite_aufnahmen.py --out "$LAUF/02_original/D0-de" --sprache de \
  --showcase "$LAUF/01_daten/D0-de/Glide-Showcase_App.glideapp" --prefix glide-1.4.0-
git status --short   # darf nur eigene Werkzeugänderungen zeigen
```

Erweitere `projektseite_aufnahmen.py` abwärtskompatibel um `--szenen <szenen.json>` und um die Arten, die das jeweilige Paket braucht. Das Werkzeug sucht heute fest nach der Showcase-Liste und der Fokusaufgabe und bricht bei anderen Beständen ab; diese Namen kommen künftig aus dem Manifest. Ohne neue Parameter bleibt das Verhalten unverändert. Ergänze dafür Tests.

Neu, aber klein: `marketing_daten.py` (D1 bis D5 und die Kombinationen nach dem Muster `build()` und `export()` in `showcase.py`, einschließlich der Prüfung aus Abschnitt 8.2) und `marketing_komposition.py` (Vorlagen füllen und exportieren). Keine zweite Startlogik, kein zweites Aufnahmeverfahren. Baue zuerst nur, was die Piloten brauchen. Neue Dateien nach `AGENTS.md` im Systeminventar `src/glide/README.md` eintragen. Marke, Palette, Texte und Bestände liegen in Konfigurationsdateien, damit die Kette später auch andere Anwendungen bedienen kann; Chess & Chains und STEPS werden jetzt nicht angefasst.

**Erprobte Aufrufe an der App-Instanz** (unter Linux ausgeführt, auf macOS vor Serienstart bestätigen):

| Ziel | Aufruf |
|---|---|
| Design, Akzent | `app.settings["accent_color"]="accent"`, dann `app.set_design("light")` |
| Designschlüssel | `pixel, light, dark, glass_light, glass_dark, minimal_light, minimal_dark, dopamine, contrast_light, contrast_dark` |
| Akzentschlüssel | `accent` Lila, `clear` Blau, `due_action` Türkis, `export` Grün, `flag` Gelb, `delete` Rot, `import` Braun, `muted` Kontrastgrau |
| Startseite, Heute, Raster | `set_home_view()`, `set_plan_day_view(day=iso)`, `open_day_grid(day=iso)` |
| Kalender | `_calendar_anchor` (Datum) und `_calendar_selected_day` (ISO-Text) setzen, `open_calendar_view()`; Monat über `calendar_change_view(mode="month")` |
| Projektpinnwand | `set_active_folder(id)`, `workspace.configure_board("zoom", 75)` |
| Globale Pinnwand | `open_global_board()` |
| Liste, Tabelle, Pinnwand | `set_active_list(id)`, `workspace.set_mode("list")`, `set_table_view()`, `open_board_view()` |
| Inspektor, Nebenansicht | `edit_saved_item_details(item_id)`, `open_side_view(list_id)` |
| Übersichten | `set_template_view()`, `set_library_view()`, `show_week_review()`, `show_project_dashboard()` |
| Suche | `show_quick_open(initial_query="Licht")`, `close_quick_open()` |
| Fenster | `toggle_sidebar_narrow()`, `toggle_sidebar()`, `enter_compact_mode()`, `leave_compact_mode()` |

Suche Funktionsnamen im Code, falls ein Aufruf abweicht. Die Projektübersicht ist ein eigenes Fenster und bleibt vorn: vor der nächsten Szene schließen.

### 9.5 Aufnahmebedingungen

1. **macOS-Master** entstehen nativ auf einem HiDPI-Bildschirm. Ziel ist der Faktor 2,0: Bildbreite geteilt durch logische Fensterbreite. Eine 1x-Aufnahme wird nicht als Retina bezeichnet und nie vergrößert.
2. **Windows-Aufnahmen** entstehen auf einem echten Windows-Gerät in dessen nativer Skalierung, zum Beispiel 1,0, 1,25, 1,5 oder 2,0. Der Faktor wird dokumentiert. Eine echte Windows-Aufnahme ist nicht allein deshalb ungeeignet, weil ihr Faktor nicht 2,0 ist; entscheidend ist die Lesbarkeit in der Zielgröße. Fehlt ein Gerät, melde die Aufnahmen als offen.
3. Linux-Bilder dienen nur der Vorbereitung.
4. Kein künstliches Hochskalieren, auch nicht mit KI. Reicht die Auflösung nicht, wähle einen kleineren Ausschnitt oder ein kleineres Ausgabeformat.
5. Prüfe zuerst die Bildschirmaufnahme-Berechtigung und bitte bei Bedarf einmal darum.
6. Schriften vor dem ersten Tk-Fenster registrieren (`register_private_fonts()`); Symbole und Rubik in einer Testaufnahme prüfen. Schriftgröße „mittel“, Stil „Modern“.
7. Systemerscheinungsbild passend zum Design. Vorherigen Zustand notieren und nach der Serie wiederherstellen.
8. Hinweise aus (`show_hints`), Neuigkeitendialog als gelesen markiert. Kein Fokusrahmen, kein blinkender Textcursor, kein Mauszeiger, außer das Motiv zeigt eine Bedienung.
9. Warten, bis Bilder geladen und Layoutänderungen beendet sind; danach nach Abschnitt 9.3 vergleichen.
10. Im Bild stehen keine Pfade, Benutzernamen, Entwicklungsanzeigen, Fehlermeldungen oder fremden Fenster.
11. **Originale schützen:** als PNG mit Farbprofil ablegen, SHA-256 ins Register schreiben, Schreibschutz setzen (`chmod a-w`). Bearbeitet werden nur Kopien. Vor jeder Übergabe alle Prüfsummen erneut vergleichen. Nach sRGB erst beim Export wandeln.

### 9.6 Bekannte Eigenheiten

| Beobachtung | Umgang |
|---|---|
| Startseite zeigt oben eine große violette Fläche „Hier starten“ | G6 oder Detail „Als Nächstes“ wählen, Fläche nicht retuschieren |
| Heute wirkt mit drei Aufgaben leer | D1+D2 mit Stundenraster |
| Mit Stundenraster werden Aufgabentitel in schmaler Spalte abgeschnitten | kompakte Seitenleiste, kurze Titel |
| Wochenansicht ist eine Tagesliste und wirkt leer | jeden Tag füllen |
| Monatsansicht zeigt je Tag nur „geplant“ und „fällig“ als Zahl | nur ergänzend verwenden, nie als Beleg für einzelne Meilensteine |
| Liegt der Mauszeiger über dem Fenster, erscheinen Hinweise wie die Mondphase | Zeiger vor jeder Aufnahme außerhalb des Fensters parken |
| Tabellen in Seiten erscheinen in fester Zeichenbreite | in Marketingseiten keine Tabellen |
| Nebenansicht zeigt statt Bildern einen Platzhaltertext | dort nur Text und Aufgaben zeigen |
| Hinweiszeilen an Pinnwand und Reitern bleiben teils sichtbar | im ganzen Fenster akzeptieren, im Detail anders schneiden |
| Gelber Zähler „!“ im Kopf | Bestand so bauen, dass er 0 oder 1 zeigt |

## 10. Komposition und Export

**Quellen.** Jede Komposition entsteht aus einer SVG-Vorlage mit benannten Ebenen: `grund`, `fenster`, `ausschnitt`, `spur`, `text-de`, `text-en`, `logo`. Texte bleiben Text und liegen zusätzlich in einer Sprachdatei. Bilder werden verknüpft; für die Weitergabe entsteht eine Fassung mit eingebetteten Bildern. Rendere mit einem im Bericht genannten Werkzeug samt Version und den Schriften aus dem Repository.

**Editierbarkeit nachweisen.** Behaupte sie nicht, sondern teste vor Tor 1 je Kompositionsprinzip der Piloten eine Vorlage:

| Prüfpunkt | Illustrator | Figma |
|---|---|---|
| Datei öffnet ohne Fehlermeldung | | |
| Ebenen und Namen erhalten | | |
| Text ist Text, Rubik und DM Mono erkannt | | |
| Bilder vorhanden, Maße und Zuschnitt stimmen | | |
| Kontur und Schatten stimmen | | |
| Text geändert, gespeichert, erneut exportiert | | |

Trage Programmversion, Ergebnis und Abweichungen ein und lege ein Bild der geöffneten Datei bei. Nutze nur bereits installierte und angemeldete Programme. Ist eines nicht verfügbar, steht dort „nicht geprüft“; die Datei heißt dann nicht editierbar für dieses Programm. Vermeide Merkmale, die beim Import verloren gehen, etwa komplexe Filter und eingebettetes CSS. Ein Schatten darf als eigene Bildebene vorliegen.

**Freistellung.** Fenster mit echter Transparenz außerhalb der Fensterecken. Keine nachgezogenen Ecken, kein Rest vom Schreibtisch.

**Logo.** Nur `Logo_Glide-01.svg` (Wortzeichen in der App) und `Logo_Glide-03.svg` (App-Symbol) aus `20_Grafik_Master/01_Logo/svg/`, nicht nachzeichnen, nicht umfärben.

**Kompositionsmaster**

| Master | Pixel | Abgeleitete Exporte |
|---|---|---|
| MA Quer 16:10 | 3840×2400 | 2880×1800, 2560×1600, 1920×1200, 1440×900 |
| MB Breit 2:1 | 2560×1280 | 1280×640 (GitHub-Vorschau), eigener Zuschnitt 1200×627 (LinkedIn) |
| MC Video 16:9 | 3840×2160 | 1920×1080, 1280×720 (X, YouTube-Vorschaubild) |
| MD Quadrat | 2160×2160 | 1080×1080 |
| ME Hoch 4:5 | 2160×2700 | 1080×1350 |
| MF Hoch 9:16 | 2160×3840 | 1080×1920; oben und unten je 250 px (bei 1080 px Breite) frei von Text |
| MG Produktseite | 2540×1520 | 1270×760 (Product Hunt) |

**Kanäle**

| Kanal | Motive | Format und Vorgabe |
|---|---|---|
| Web-Hero | H-A, H-B und H-C, je Hell und Dunkel; nach der Auswahl nur der gewählte | MA; AVIF und WebP in 2880, 1920, 1280 px, Ziel höchstens 350 KB in 1920 px |
| Web-Abschnitte | M02, M03, M05–M10, Details aus F | MA oder freigestelltes Fenster mit Transparenz (PNG-Master, WebP-Export) |
| Web mobil | eigene Komposition K6 oder G5 | ME-Zuschnitt, 1080 und 720 px breit; nie das verkleinerte Desktopbild |
| GitHub-Vorschau | im Pilot je Hero eine Fassung: Ausschnitt stark vergrößert, englischer Claim, Logo, keine Versionsnummer | 1280×640, PNG oder JPG unter 1 MB; bei 320 px Breite noch erkennbar |
| README | H-B, H-A, M05, M02, aufklappbar F10, F08 und F01, danach H-C; M07 bei den Funktionen. M03 nicht zusätzlich zu H-B | 1920 px breit, je Bild höchstens 400 KB, alle zusammen höchstens 3 MB; Hell/Dunkel über `<picture>` |
| Instagram | K6, Karussell M06 | 1080×1350, 1080×1080, Story 1080×1920; Wichtiges mittig für das Profilraster |
| LinkedIn | M01, M02, Karussell | 1200×627, 1080×1080 |
| X, Mastodon | M01, M05 | 1280×720, 1080×1080 |
| YouTube | Kurzvideo M06 | 1920×1080, Vorschaubild 1280×720 unter 2 MB |
| Product Hunt (optional) | M01–M06 | 1270×760, Logo 240×240 unter 2 MB, Slogan höchstens 60 Zeichen |
| Softwareverzeichnisse, Stores (optional) | A-Aufnahmen aus M01, M03, M08, F04 | Mac App Store 2880×1800 ohne Alpha; Microsoft Store PNG ab 1366×768, Wichtiges in den oberen zwei Dritteln; Flathub ganzes Linux-Fenster ohne Bearbeitung |
| Presse | M01, M04, M05, M08, M10 | PNG in nativer Auflösung, freigestellt und mit Grund, dazu Logo und Bildtexte |
| Präsentation | M01–M10 | 3840×2160 und transparente Fenster |

Store- und Verzeichnisformate werden nur vorbereitet. Einen Store-Eintrag gibt es nicht.

**Exportparameter.** PNG verlustfrei für Master; WebP Qualität 86; AVIF Qualität 60 mit 4:4:4, damit Schrift nicht ausfranst; JPG Qualität 90 mit 4:4:4 nur, wo eine Plattform es verlangt; immer sRGB. Vergleiche Schriftkanten mit dem Master. Dateigrößen sind Zielwerte, Lesbarkeit geht vor. Prüfe Plattformformate unmittelbar vor der Produktion des jeweiligen Kanals erneut.

**Alternativtexte.** Zu jedem veröffentlichungsfähigen Motiv in DE und EN, sachlich und mit dem Inhalt des Bildes:

| Motiv | Alt-Text Deutsch | Alt text English |
|---|---|---|
| M01 | Glide-Pinnwand zum Projekt Sommerkino: Fotos der Spielorte, eine Zeichnung und Aufgabenkarten, mit beschrifteten Linien verbunden | Glide pinboard for the Summer cinema project: venue photos, a drawing and task cards joined by labelled lines |
| M02 | Die Aufgabe „Plakatmotiv auswählen“ auf einer Seite, an der Pinnwand und in der Tagesplanung | The task “Choose the poster motif” on a page, on the pinboard and in the day plan |
| M03 | Heute-Ansicht mit fünf eingeplanten Aufgaben und Stundenraster | Today view with five planned tasks and an hourly grid |
| M05 | Pixel-Werkstatt mit der Zeichnung einer Eintrittskarte und Farbpalette | Pixel workshop with a drawing of a cinema ticket and a colour palette |
| M07 | Dieselbe Pinnwand im hellen und im dunklen Design | The same pinboard in the light and the dark design |
| H-B | Tagesplan in Glide mit Zeitblöcken und Aufgaben aus mehreren Projekten | Day plan in Glide with time blocks and tasks from several projects |
| H-C | Tagesplan in Glide, daneben die Projektpinnwand Sommerkino; die Aufgabe „Plakatmotiv auswählen“ ist in beiden markiert | Day plan in Glide next to the Summer cinema pinboard; the task “Choose the poster motif” is marked in both |

**README-Vorschlag.** Liefere mit Paket A einen fertigen Markdown-Ausschnitt mit Reihenfolge, `<picture>` für Hell und Dunkel und Alternativtexten. Ersetze die README nicht.

## 11. Qualitätsprüfung

**K.-o.-Kriterien.** Jedes vorgelegte Motiv erfüllt alle:

1. Die Oberfläche stammt vollständig aus der laufenden App des gebundenen Kandidaten und ist unverändert.
2. Funktion und Aussage sind im gezeigten Stand vorhanden.
3. Native Auflösung mit dokumentiertem Faktor; bei macOS-Mastern 2,0; nirgends hochskaliert.
4. Keine echten Daten, Pfade oder ungeklärten Rechte.
5. Kein Schreibfehler, keine Sprachmischung, kein abgeschnittener wichtiger Text.
6. Kein ausgeschlossenes Gestaltungsmittel; Abweichungen der Ebene C sind begründet.
7. Text auf Grund mindestens 4,5:1, große Überschriften mindestens 3:1; die Spur ist auf Hell mit Träger ausgeführt.
8. Bei H-C, M02, M06 und V1 liegt der bestandene Nachweis der Objekt-ID bei.

**Prüfung in der Zielgröße.** Beurteile jedes Bild in den tatsächlichen Ausgabemaßen und nicht nur im Master:

| Ziel | Prüfgröße |
|---|---|
| Web-Hero | 1440 px und 390 px Fensterbreite im Browser |
| README | 830 px Spaltenbreite, Hell und Dunkel auf GitHub-Grund |
| GitHub-Vorschau | 1280, 640 und 320 px Breite |
| Social Media | 1080 px Export, angezeigt mit 360 px Breite |
| Präsentation | 1920×1080 im Vollbild |

Dazu: DE und EN nebeneinander; Graustufenprobe; Vergleich mit dem unveränderten Original; ein kritischer zweiter Durchgang mit der Frage „Könnte dieses Bild für eine beliebige andere App werben?“ Lautet die Antwort ja, überarbeiten.

**Interner Maßstab.** Bewerte je 0 bis 5 Punkte: Vorteil in drei Sekunden verständlich; Inhalt glaubwürdig; Komposition und Hierarchie; Lesbarkeit in Zielgröße; Markenbezug; Eigenständigkeit. 24 von 30 Punkten sind eine Orientierung für dich, wann eine Überarbeitung lohnt. Die Zahl ersetzt weder ein K.-o.-Kriterium noch das Urteil des Inhabers und wird ihm nicht als Qualitätsnachweis präsentiert.

**Kontaktbögen:** Rohaufnahmen je Bestand, Hell gegen Dunkel, DE gegen EN, Hero-Piloten, Social in Zielgröße, Endauswahl. Jede Kachel trägt ID, Lauf und Revision. Der Bogen der Hero-Piloten zeigt alle drei gleich groß und ohne Punktzahl. Sieh dir jeden Bogen selbst an, bevor du ihn übergibst.

**Kuratierung:** Hauptauswahl höchstens 20 Motive. Alles andere Brauchbare kommt in die ergänzende Bibliothek, Verworfenes bleibt mit Grund im Register.

## 12. Ablage, Budget, Namen, Register

### 12.1 Speicherorte

Diese Orte stehen vor der Produktion fest. Melde vor Beginn, wenn einer nicht nutzbar ist.

| Kategorie | Ort |
|---|---|
| Laufende Produktion | `~/gq/glide-marketing/<lauf-id>/`, lokal und außerhalb von OneDrive |
| **Führende Ablage** für abgenommene Master, Rohaufnahmen und Videos | Ordner `Glide-Marketing/1.4.0/` **neben** der Repository-Kopie des Inhabers, nicht darin. Übertragung erst nach dem jeweiligen Tor, mit Prüfsummenvergleich |
| Optimierte GitHub-Bilder | `01_Repository/Glide/assets/marketing/1.4/` (Altstände getrennt in `assets/marketing/Archiv/1.0/`, D124); nur tatsächlich benötigte Dateien und erst nach Freigabe |
| Werkzeuge, Szenenmanifeste ohne Bilddaten, Vorlagen ohne Bilddaten | `01_Repository/Glide/tests/tools/` |
| Logos und Markenquellen | bleiben in `20_Grafik_Master/` |

Hast du auf den Ordner neben der Repository-Kopie keinen Zugriff, bleibt der Lauf im lokalen Produktionsordner und du bittest einmal um den Zugriff.

### 12.2 Budget

| Paket | Obergrenze einschließlich Rohdaten |
|---|---|
| Piloten bis Tor 1 | 1 GB |
| A gesamt | 3 GB |
| B | 5 GB |
| C | 7 GB |

Miss den freien Speicher vor jedem Paket. Beginne oder setze nicht fort, wenn danach weniger als 25 GB frei wären; auf dem Mac des Inhabers waren am 23.12.2026 rund 46 GB frei. Lösche zum Freiräumen nur eigene Zwischenstände. Pfade in OneDrive bleiben unter 400 Zeichen, Dateinamen unter 100. Die neuen GitHub-Bilder bleiben zusammen unter 6 MB. Im Repository gelten `ablagegroesse.py` und `pfade_bereinigen.py`.

### 12.3 Struktur

```text
<lauf-id>/
  00_register/          produktionsblatt.md, runtime.json, szenen.json, objektspur.json, assets.csv, bericht.md
  01_daten/             Bestände und Kombinationen je Sprache
  02_original/          schreibgeschützte Aufnahmen
  03_details/
  04_kompositionen/     SVG-Vorlagen, texte.de.json, texte.en.json, gruende/
  05_mockups/
  06_video/
  07_export/            web/ github/ social/ presse/ praesentation/
  08_launch/
  09_kontaktboegen/
  10_archiv/            verworfene Fassungen
```

### 12.4 Dateinamen und Register

**Dateiname:** `glide-<version>_<motiv>-<kurzname>_<sprache>_<design>-<akzent>_<größe>[_<ausgabe>]_<lauf-id>-<revision>.<endung>`

Beispiel: `glide-1.4.0_H-C-tag-und-projekt_de_hell-lila_3840x2400_web_L20270112-01-r02.png`. Keine Umlaute, keine Leerzeichen. Sprachneutral: `xx`. Dateien in `assets/marketing/1.4/` tragen keine Lauf-ID, damit Links stabil bleiben; das Register ordnet sie zu.

**Registerfelder:** `dateiname, motiv_id, motiv, paket, ebene, bildtyp, szenario, zweck, sprache, design, akzent, aufloesung, skalierungsfaktor, lauf_id, revision, ankertag, original, original_sha256, objekt_id, bearbeitungsstatus, produktversion, systemversion, quellcommit, quelltree, kandidat_status, runtime, plattform, bestand, erstellt, exportparameter, schriften_lizenz, bildrechte, abweichung_begruendung, freigabestatus`

`bearbeitungsstatus`: `original`, `ausschnitt`, `komposition`, `export`. `freigabestatus`: `entwurf`, `pilot-vorlaeufig`, `geprueft`, `gesperrt-bis-release`, `freigegeben`, `verworfen`. Nur der Inhaber vergibt `freigegeben`.

## 13. Ablauf und Tore

| Phase | Arbeit | Weiter, wenn |
|---|---|---|
| 1 Festlegen | Produktionsblatt nach 9.1, Quellen lesen, vorhandene Bilder inventarisieren, Berechtigung prüfen | Kandidat, Speicherort, Budget, Runtime, Lauf und Ankertag stehen; Testaufnahme mit dokumentiertem Faktor |
| 2 Vorbereiten | D1 und D1+D2, Szenenmanifest, nötige Werkzeugerweiterung, Vorlagen für K1, K2, K3, K7 | zweiter Durchlauf liefert gleiche Inhalte und Geometrie; Objekt-ID nachgewiesen |
| 3 Hero-Piloten | H-A, H-B, H-C in Hell und Dunkel, Umfang nach 7.1, Importtest in Illustrator und Figma | **Tor 1: Der Inhaber wählt den Hero und bestätigt die Bildsprache** |
| 4 Paket A | übrige Launch Essentials in DE und EN | **Tor 2: Der Inhaber nimmt Paket A ab** |
| 5 Paket B | D3 bis D5, Bibliothek und Dokumentation | Vollständigkeit geprüft, fehlende IDs begründet |
| 6 Paket C | Sequenzen, Videos, Vorlagen, Presse und Präsentation | alle K.-o.-Kriterien erfüllt |
| 7 Übergabe | Register, Bögen, Bericht, Übertragung in die führende Ablage | Prüfsummen stimmen |

**An Tor 1** legst du einen Bogen mit den sechs Hauptbildern vor, dazu die GitHub-Vorschauen und Hochformate in Zielgröße, höchstens fünf Sätze zu Stärken und Schwächen je Pilot und die Ergebnisse des Importtests. Danach hältst du an. Während du wartest, darfst du Werkzeugtests und das Register ordnen; weitere Motive beginnst du nicht.

## 14. Dein Entscheidungsspielraum

Du entscheidest selbst über Bildausschnitt, genaue Fensterposition, Reihenfolge der Pinnwandobjekte, Zoom, Textumbruch, Wahl der Fotos, zusätzliche Varianten eines Prinzips, begründete Abweichungen der Ebene C und das Verwerfen schwacher Motive. Du darfst ein Motiv aus M, F oder DOK ersetzen, wenn die echte Ansicht es nicht trägt; nenne Grund und Ersatz.

Nicht verhandelbar sind Echtheit der Oberfläche, Faktenlage, Markenclaim und Kampagnenleitidee, Farb- und Schriftsystem, Schutz der Originale, die drei gleichrangigen Piloten, Tore, Budget und Freigabegrenzen.

## 15. Übergabe

Der Bericht je Tor beginnt mit dem Ergebnis und enthält: Kandidat mit Commit und Tree, Runtime und Gerät, Lauf-ID und Ankertag; Kontaktbogen; Tabelle der IDs mit Status; nicht erledigte Aufnahmen; gefundene App-Fehler; Ergebnis des Importtests; Lizenzen von Schriften, Bildern und Mockups; belegter Speicher gegen Budget; offene Freigaben. Behaupte nur, was du geprüft hast.

**Aktualisierung für spätere Versionen.** Schreibe eine Anleitung von höchstens einer Seite: neuen Kandidaten wählen, neuen Lauf anlegen, Bestände mit neuem Ankertag erzeugen, Szenenmanifest ausführen, Abweichungen zur Vorversion als Bogen ansehen, betroffene Kompositionen mit neuer Revision rendern. Belege den Ablauf mit einem tatsächlichen zweiten Lauf für mindestens zwei Motive.

**Wiederverwendung im Ecosystem.** Registerfelder, Exportprofile, Namensschema, Aufnahmefunktion und Prüfliste bleiben frei von Glide-Inhalten. Farben, Bildwelt, Texte und Kompositionen bleiben Glide-eigen. In Chess & Chains und STEPS änderst du nichts.

**Fertig ist der erste Auftrag**, wenn die drei Hero-Piloten in Hell und Dunkel im Umfang von Abschnitt 7.1 vorliegen, alle K.-o.-Kriterien erfüllen, jedes Bild auf ein unverändertes Original zurückführt, der Nachweis der Objekt-ID und der Importtest beiliegen und nichts veröffentlicht wurde. Die Pakete A, B und C folgen nach den Toren aus Abschnitt 13.

Beginne jetzt mit Phase 1.
