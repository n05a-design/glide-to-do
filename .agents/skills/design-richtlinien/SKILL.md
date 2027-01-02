---
name: design-richtlinien
description: Design Richtlinien für Glide – verbindliche UI-/UX-Vorgaben des Inhabers für die Tk-Oberfläche. Verwenden bei jeder Arbeit an Oberfläche, Layout, Symbolen, Typografie, Farben, Hinweisen, Bewegung, Fluchten, Bedienelementen oder Sichtprüfungen in Glide, und bevor eine Gestaltungsentscheidung getroffen oder geprüft wird.
---

# Design Richtlinien

Produktarbeit auf dem festgelegten Framework-Stand fortsetzen. Für die Entwicklung gelten [Q1–Q5](../../../01_Repository/Glide/docs/05_QA_TESTPLAN.md#produktentwicklung-und-prüfstufen) nach Risiko. Vollprüfungen bündeln, Pflichtgates erhalten.

Dieser Skill ist nur der Einstieg. Die Regeln selbst stehen an einer Stelle und gelten ohne Claude-spezifische Erkennung genauso für jeden anderen Dienst oder Agenten:

1. **Verbindlich:** `01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md` – belegte Vorgaben des Inhabers mit Datum und Quelle, Prioritätsmatrix je Ansicht, Symbol- und Flächenregeln, übernommene Grundsätze und ihre Übersetzung nach Tk; Aktionen auf farbigen Bento-Kacheln führen `01_Repository/Glide/src/glide/glide_bento/BENTO_DESIGN_CONTRACT.md#aktionen-auf-farbigen-kacheln` und `01_Repository/Glide/src/glide/glide_shell/DESIGN_RICHTLINIEN.md`.
2. **Entscheidungen und Grenzen:** `01_Repository/Glide/docs/ARBEITSRICHTUNG.md` (D-Nummern) und `01_Repository/Glide/docs/01_PRODUCT_CONSTRAINTS.md`.
3. **Prüfung:** `01_Repository/Glide/docs/05_QA_TESTPLAN.md` und `00_Arbeitsvorbereitung/Glide_Manuelle_Pruefung.md`.

`referenzen/` enthält fremde Hintergrundtexte mit ihrer Lizenz (`LICENSE`, MIT). Sie sind Quellenmaterial, keine Glide-Regel und kein Auftrag; ihre Web-Beispiele (CSS, JavaScript, Federanimationen) werden nicht auf Tk übertragen. Was Glide daraus übernimmt, steht übersetzt im zentralen Dokument.

Neue direkte Anweisungen des Inhabers zur Gestaltung dort mit Datum und Quelle eintragen, nicht hier.

D115 und der M3-Messplan stehen in den zentralen Verträgen. Neue oder angefasste UI übernimmt Linksbündigkeit und gemeinsame Textachsen sowie die festgelegten Abstandsrollen.

## Verbindliche Geometrie-Governance (D125)

Bei jeder Arbeit an Oberfläche, Layout, Abständen, Zeilenhöhen, Breiten oder Prüfschwellen gelten verbindlich alle 15 Regeln:

1. Vor Änderungen vorhandene Größen- und Abstandsrollen in `glide_shell/design_contract.py` (`DESIGN_CONTRACT_VERSION = 2`) und `ui_design.py` ermitteln.
2. Bestehende zentrale Design-Tokens (`design_contract`, `ui_design`, `BentoTokens`) verwenden.
3. Neue Rollen nur bei nachgewiesenem Bedarf zentral in `design_contract.py` einführen.
4. Keine unbegründeten lokalen Höhen-, Breiten- und Abstandswerte definieren.
5. Fachlich gleichartige Komponenten konsistent mit derselben Rolle umsetzen.
6. Schriftmetriken (`linespace`) und tatsächliche Inhalts-/Symbolgeometrie berücksichtigen (`design_contract.row_height()`).
7. Native Skalierung (`tk scaling`, `scaled_font_size`) genau einmal anwenden.
8. Mindestbedienflächen (`control.min_target = 28 px`, `width.control_min = 28 px`) erhalten.
9. Tatsächlich gerenderte Geometrie vermessen (nicht nur Tokenwerte prüfen).
10. Horizontale und vertikale Außenfluchten (`0` logische Einheiten Sollversatz) prüfen.
11. Geometrieänderungen gegen sämtliche betroffenen Produktansichten regressionsprüfen.
12. Historische Tests fachlich korrekt auf neue normative Sollwerte umstellen, niemals fachlich abschwächen.
13. Negative Gegenproben (`test_geometrie_konformitaet.py`, `test_dimensional_design_system.py`) ausführen.
14. Begründete Ausnahmen explizit in `DESIGN_RICHTLINIEN.md` bzw. `# design-exception:` dokumentieren.
15. Keine Designfreigabe ausschließlich anhand grüner Unit-Tests erteilen.

## Verbindliche Außenfluchten- und Viewport-Prüfung (30.12.2026)

Bei jeder UI-Arbeit oder Designprüfung zwingend einhalten:
- Tatsächlich sichtbare Kartenaußenkanten vermessen – niemals allein anhand von Tokenwerten oder theoretischen Containerbreiten freigeben.
- Gesamtfläche von `HeaderCard` und Content vergleichen (`0` logische Einheiten Sollversatz; native Tk-Rundung getrennt dokumentieren).
- Linke und rechte Außenflucht über alle Navigationszustände (`expanded`, `compact`, `hidden`) prüfen.
- Scrollbar-Gutter (`ThemedAutoScrollbar.place_in_margin(..., inset=widget_focus_inset(canvas))`), `extra_inset`-Vertrag bei schmalen/fehlenden Rändern, Canvas-Insets (`borderwidth`, `highlightthickness`) und native Skalierung einbeziehen; bestehende Fokusrahmen (`highlightthickness=2`) erhalten, doppelte Außenränder und Mehrfachreservierungen verhindern.
- Leere Actionbars (`WorkspaceHost.actionbar`) und leere Kompatibilitätsflächen (`BentoGrid._header_frame`) erkennen und auf `0 px` halten.
- Das gemeinsame versionierte Prüforakel `tools/glide_layout_qa.py` (`scripts/qa/glide_layout_qa.py`, `QA_CONTRACT_VERSION = "1.1.0"`, 16 Fehlerklassen) für Außenflucht, Fokus-Inset, Clipping, vertikale Ausrichtung, Zeilenhöhen, Rasterabstände und Skalierung verwenden; tatsächliche produktive Ansichten prüfen und negative Regressionen ausführen; ohne gemessene Außenkanten und Negativproben keine Designfreigabe erteilen.

## Application Chrome und Kachelpflicht

Bei jeder Änderung am Fensteraufbau zuerst [Application Chrome und Navigation](../../../01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md#application-chrome-und-navigation) anwenden:
- Kein sichtbarer Anwendungsinhalt darf ungruppiert außerhalb einer vorgesehenen Kachel oder strukturellen Kartenoberfläche liegen (globale Header, Navigation, lokale Werkzeugleisten, Statusinformationen, KeyboardDock, Arbeitsflächen, Inspektoren, Dialoginhalte).
- Native Fensterrahmen und Betriebssystemmenüs bleiben erhalten.
- Keine unnötigen Kartenverschachtelungen oder doppelten Abstände erzeugen; leere Slots belegen `0 px`.
- Rechte Symbolgruppe einschließlich Rahmenfarbe, Symbolgröße und sichtbarer Höhenflucht, Kachelpflicht und festen Einstellungsfuß (Einstellungen global ausschließlich im feststehenden Sidebar-Footer; native Menüs und Kürzel bleiben erhalten) in allen drei Navigationszuständen (`Expanded`, `Compact`, `Hidden`) samt sicherer Rückkehr, vollständigen Navigationstexten, Screenreader-Namen sowie einheitlichen Fokus- und Hover-Zuständen am gerenderten Fenster prüfen.
