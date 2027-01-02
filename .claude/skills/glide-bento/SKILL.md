---
name: glide-bento
description: Arbeit am Glide Bento Box System (Unterpaket src/glide/glide_bento) oder seine Nutzung in Glide und Folgeprojekten. Verwenden bei Änderungen an BentoCard, BentoGrid, BentoLayoutPlanner, BentoTokens, BentoContext, BentoHeader, BentoMetric, BentoActions, BentoEmptyState, BentoDivider, ProductAboutView, beim Erstellen oder Überarbeiten von Bento-Karten, bei der Startseitenkomposition (render_home), BENTO_VERSION (Bandmodell mit span=2, Host-Token-Vertrag Variante C, ProductAboutView, Aktionen auf farbigen Kacheln), dem Bento-Selbsttest, der Bento-Demo, dem Referenzhost oder den Bento-Tests T341–T344, T349 und T384 sowie dem Bento-Designvertrag.
---

# Glide Bento Box System

Produktarbeit auf dem festgelegten Framework-Stand fortsetzen. Für die Entwicklung gelten [Q1–Q5](../../../01_Repository/Glide/docs/05_QA_TESTPLAN.md#produktentwicklung-und-prüfstufen) nach Risiko. Vollprüfungen bündeln, Pflichtgates erhalten.

Dieser Skill dient als verbindlicher Einstieg für KI-Agenten bei jeder Arbeit am **Glide Bento Box System** (Ebene B, D100).

## Verbindliche Quellen

1. **Architekturkonzept:** `01_Repository/Glide/docs/GLIDE_BENTO_SYSTEM_KONZEPT.md` – Führendes Architekturkonzept, Ebenentrennung (Ebene A -> Ebene B -> Ebene C), Schichtenmodell, Unabhängigkeitsversprechen und Integrationsmuster.
2. **Designvertrag:** `01_Repository/Glide/src/glide/glide_bento/BENTO_DESIGN_CONTRACT.md` – Verbindliche visuelle und ergonomische Vorgaben für Bento-Komponenten (P1–P6, B11, B15, Maßskalen, Breakpoints 616/932 px).
3. **Dokumentation:** `01_Repository/Glide/src/glide/glide_bento/README.de.md` (deutsch, führend) und `README.md` (englisch).
4. **Entscheidungen:** D100 und D106 (Shell-First) in `01_Repository/Glide/docs/ARBEITSRICHTUNG.md`.
5. **Version und Shell:** Bento 0.16.2 verlangt Shell 0.27.1 (Prüfung beim Import über `glide_shell.compat`); für [Aktionen auf farbigen Kacheln](../../../01_Repository/Glide/src/glide/glide_bento/BENTO_DESIGN_CONTRACT.md#aktionen-auf-farbigen-kacheln) greift die gemeinsame Vererbung mit Shell 0.13.4 (`BentoCard.fill_key` steuert Außenfläche und Innenbereiche gemeinsam, `set_theme()` aktualisiert synchron, neutrale Karten beenden die Vererbung). Neue Komponenten bekommen einen Eintrag in `glide_bento/showcase.py` und einen Einsatzort in `src/glide/component_gallery.py`. Übernahme in Folgeprojekte nur mit `shell_uebernehmen.py --mit-bento`.
6. **Visualisierungen & Marketing (ab 0.4.0, erweitert 0.5.0 / 0.5.5):** `glide_bento.charts`, `glide_bento.data`, `glide_bento.marketing` (`CatalogLogoProvider` inkl. CSS-SVG-PNG-Fallback, `ProductCard`, `PortfolioView`, `ProductAboutView` für die gemeinsame Über- und Produktfamilienansicht ohne Doppelung mit offiziellen Markenressourcen aus `glide_shell/brand_assets/`) und `glide_bento.gallery` explizit importieren; Datenvertrag und Farbregeln im [Bento-Designvertrag](../../../01_Repository/Glide/src/glide/glide_bento/BENTO_DESIGN_CONTRACT.md#gemeinsame-über--und-produktfamilienansicht-bento-056); Tests T378, T379, T353, T384.

## Harte Architektur- und Importgrenzen (D100)

- **Ebenentrennung:** `glide_bento` gehört zur **Ebene B**. Es darf **keine** Module oder Fachlogik aus Ebene A (`app.pyw`, `home_tiles`, etc.) importieren. Es kennt keine Produktfarben und keine `ListApp`-Instanz. (Erzwungen durch T341 `test_bento_importregel.py`).
- **Framework Shell:** `glide_shell` (Ebene C) darf kein `glide_bento` importieren.
- **Portabilität:** `glide_bento` kann gemeinsam mit `glide_shell` vollständig isoliert in jedem Python/Tkinter-Folgeprojekt ohne Glide-Checkout betrieben werden.
- **Deterministische Planung:** Layoutberechnungen erfolgen rein mathematisch und Tk-frei über `BentoLayoutPlanner`; seit 0.2.0 im Bandmodell (`plan.bands`, `BentoBand`/`BentoLane`, `span=2` nur im Dreispaltenraster zweispaltig). Regeln: `docs/GLIDE_BENTO_SYSTEM_KONZEPT.md` §10.3a. Die Bezeichnung `col_span` gibt es nicht.
- **Tokens (Variante C):** Hosts liefern Theme und Tokens über `BentoContext.for_host(theme_provider=…, token_provider=…, button_factory=…)` und `refresh_from_host()`; Glide über `ui_design.bento_token_values()` und `ListApp.glide_bento_context`. Keine zweiten Skalen in Bento pflegen.

## Schnellprüfung

Immer mit `python3 -B` ausführen:
- **Selbsttest (16/16 Checks):** `PYTHONPATH=01_Repository/Glide/src/glide python3 -B -m glide_bento.selftest`
- **Demo-Galerie:** `PYTHONPATH=01_Repository/Glide/src/glide python3 -B -m glide_bento.demo --test`
- **Bento Unit-Tests:** `python3 -B -m unittest discover -s 01_Repository/Glide/tests/unit -p "test_bento*.py"`
- **Bento Integrationstests:** `python3 -B -m unittest 01_Repository/Glide/tests/integration/test_bento_integration.py`
- **Glide Startseite:** `python3 -B 01_Repository/Glide/tests/integration/test_startseite3332.py` und `python3 -B 01_Repository/Glide/tests/integration/test_glide_110.py`
- **Referenzhost ohne Glide (T349):** `python3 -B -m unittest 01_Repository/Glide/tests/integration/test_bento_referenzhost.py`
- Prüfkopien außerhalb OneDrive anlegen (CLAUDE.md); Werkzeugtests mit kopierten Dateien scheitern sonst am Löschen.

Dieser Skill liegt wortgleich unter `.agents/skills/glide-bento/SKILL.md` (Antigravity, Codex, Gemini) und `.claude/skills/glide-bento/SKILL.md` (Claude Code, Copilot).

Für eine produktive Startseite zusätzlich den [verbindlichen Startseitenvertrag](../../../01_Repository/Glide/docs/GLIDE_BENTO_SYSTEM_KONZEPT.md#verbindlicher-startseitenvertrag) anwenden. Das [kanonische Integrationsmanifest](../../../01_Repository/Glide/GLIDE_INTEGRATION_MANIFEST.json) beschreibt die gemeinsame Form, die echte Einbindung und die Pflichtprüfungen. Der Referenzhost ersetzt keine produktive Startseite.

Bento 0.16.2 benötigt Shell 0.27.1. Glide setzt SettingsView produktiv ein. Host-Aktionen je Karte, Validierung mit Rücksprung und fensterbezogenes Scrollen folgen dem Bento-Konzept (T395/T402). `SettingsView` nutzt `ThemedAutoScrollbar.place_in_margin(tokens.grid_margin, inset=widget_focus_inset(canvas))` samt `extra_inset`-Anwendung ohne doppelten Breitenabzug (G1), gibt `search_var`- und Menubutton-Traces beim Abbau frei (G4), bricht kompakte Radio-Gruppen über `_RadioFlowFrame` ohne Clipping um (G5), und `BentoGrid._header_frame` beansprucht im Leerzustand `0 px` (G2).

Verbindliche Bento-Prüfpunkte: über `tools/glide_layout_qa.py` (`QA_CONTRACT_VERSION = "1.1.0"`, 16 Fehlerklassen) tatsächlich sichtbare Kartenaußenkanten gegen die `HeaderCard` vermessen (linke/rechte Außenflucht, `0` logische Einheiten Sollversatz), Navigation (`expanded`/`compact`/`hidden`), Scrollbar-Gutter, Fokusrahmen, `extra_inset`, Clipping, vertikale Verschiebung, Rasterabstände, keine doppelten Außenränder, keine leeren Actionbars/Kompatibilitätsflächen, native Skalierung, produktive Ansichten und negative Regressionen prüfen – niemals allein nach Tokenwerten oder Komponentenexistenz freigeben.

D115 gilt für Karten, Kennzahlen, Aktionen und SettingsView. Hosts verwenden gemeinsame Referenzwerte für dieselbe Abstandsrolle. D112 führt 18 × 15 auch für die kompakte Kopfkarte; 12 × 10 gilt für ausdrücklich kompakte Inhaltskarten.

## Historisch: FW09/Ecosystem (15.12.2026)

Glide Shell 0.19.1 (kompatibel seit 0.6.2), Glide Bento 0.10.2 (Mindest-Shell 0.19.1). Statische sichtbare Aktionsbeschriftungen DE/EN ohne Auslassungspunkte; funktionale Kürzung, Benutzerdaten und Mehr-Symbole bleiben unverändert. Dialogöffnung und Bestätigung nach expliziter semantischer Rolle, nicht aus Textsuffixen ableiten. Fensterwegtests über explizite Menüinventur und unveränderte Mindestabdeckung. Folgeprojekte übernehmen ausschließlich aus qualifiziertem, freigegebenem Git-Blob-Checkpoint; dieser lokale Kandidat ist noch nicht freigegeben.

Bento 0.12.1 prüft die Hexfarben der Diagramme direkt. Für die Farbmischung keine private Shell-Funktion importieren. Die Mindestversion bleibt 0.24.0. Der Checkpoint e0ab6d03 bleibt historisch gebunden. Vor jeder Host-Übernahme die tatsächlichen Dateien vergleichen.


D125: `design_projection.contract_values()` projiziert zusätzlich Rasterbreiten und Breakpoints (`width.card_min`, `breakpoint.*`); verpflichtende 15 Geometrie-Governance-Regeln in `.agents/skills/design-richtlinien/SKILL.md` (`T431`/`T432`).

Kachelpflicht und strukturelle Flächen (01.01.2027): Siehe `01_Repository/Glide/src/glide/glide_bento/BENTO_DESIGN_CONTRACT.md#kachelpflicht-und-strukturelle-flächen-01012027` – kein sichtbarer Anwendungsinhalt ungruppiert außerhalb einer vorgesehenen Kachel/Kartenoberfläche, keine unnötigen Kartenverschachtelungen oder doppelten Abstände.
