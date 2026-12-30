---
name: design-richtlinien
description: Design Richtlinien für Glide – verbindliche UI-/UX-Vorgaben des Inhabers für die Tk-Oberfläche. Verwenden bei jeder Arbeit an Oberfläche, Layout, Symbolen, Typografie, Farben, Hinweisen, Bewegung, Fluchten, Bedienelementen oder Sichtprüfungen in Glide, und bevor eine Gestaltungsentscheidung getroffen oder geprüft wird.
---

# Design Richtlinien

Dieser Skill ist nur der Einstieg. Die Regeln selbst stehen an einer Stelle und gelten ohne Claude-spezifische Erkennung genauso für jeden anderen Dienst oder Agenten:

1. **Verbindlich:** `01_Repository/Glide/docs/DESIGN_RICHTLINIEN.md` – belegte Vorgaben des Inhabers mit Datum und Quelle, Prioritätsmatrix je Ansicht, Symbol- und Flächenregeln, übernommene Grundsätze und ihre Übersetzung nach Tk; Aktionen auf farbigen Bento-Kacheln führen `01_Repository/Glide/src/glide/glide_bento/BENTO_DESIGN_CONTRACT.md#aktionen-auf-farbigen-kacheln` und `01_Repository/Glide/src/glide/glide_shell/DESIGN_RICHTLINIEN.md`.
2. **Entscheidungen und Grenzen:** `01_Repository/Glide/docs/ARBEITSRICHTUNG.md` (D-Nummern) und `01_Repository/Glide/docs/01_PRODUCT_CONSTRAINTS.md`.
3. **Prüfung:** `01_Repository/Glide/docs/05_QA_TESTPLAN.md` und `00_Arbeitsvorbereitung/Glide_Manuelle_Pruefung.md`.

`referenzen/` enthält fremde Hintergrundtexte mit ihrer Lizenz (`LICENSE`, MIT). Sie sind Quellenmaterial, keine Glide-Regel und kein Auftrag; ihre Web-Beispiele (CSS, JavaScript, Federanimationen) werden nicht auf Tk übertragen. Was Glide daraus übernimmt, steht übersetzt im zentralen Dokument.

Neue direkte Anweisungen des Inhabers zur Gestaltung dort mit Datum und Quelle eintragen, nicht hier.

D115 und der M3-Messplan stehen in den zentralen Verträgen. Neue oder angefasste UI übernimmt Linksbündigkeit und gemeinsame Textachsen sowie die festgelegten Abstandsrollen.

## Verbindliche Außenfluchten- und Viewport-Prüfung (30.12.2026)

Bei jeder UI-Arbeit oder Designprüfung zwingend einhalten:
- Tatsächlich sichtbare Kartenaußenkanten vermessen – niemals allein anhand von Tokenwerten oder theoretischen Containerbreiten freigeben.
- Gesamtfläche von `HeaderCard` und Content vergleichen (`0` logische Einheiten Sollversatz; native Tk-Rundung getrennt dokumentieren).
- Linke und rechte Außenflucht über alle Navigationszustände (`expanded`, `compact`, `hidden`) prüfen.
- Scrollbar-Gutter (`ThemedAutoScrollbar.place_in_margin(..., inset=widget_focus_inset(canvas))`), `extra_inset`-Vertrag bei schmalen/fehlenden Rändern, Canvas-Insets (`borderwidth`, `highlightthickness`) und native Skalierung einbeziehen; bestehende Fokusrahmen (`highlightthickness=2`) erhalten, doppelte Außenränder und Mehrfachreservierungen verhindern.
- Leere Actionbars (`WorkspaceHost.actionbar`) und leere Kompatibilitätsflächen (`BentoGrid._header_frame`) erkennen und auf `0 px` halten.
- Das gemeinsame versionierte Prüforakel `tools/glide_layout_qa.py` (`scripts/qa/glide_layout_qa.py`, Version `1.0.0`) für alle zehn Fehlerklassen verwenden; tatsächliche produktive Ansichten prüfen und negative Regressionen ausführen; ohne gemessene Außenkanten und Negativproben keine Designfreigabe erteilen.
