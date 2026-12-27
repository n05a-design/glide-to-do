# Glide M3.2 – Rollenreferenz des Gestaltungsvertrags (D115)

Stand: 27.12.2026 · Glide 1.4.5, System V1.141.44 · Quelle: `glide_shell/design_contract.py` (Shell 0.24.1), erzeugt aus dem Code; bei Abweichung gilt der Code. Diese Übersicht beschreibt **nur die tatsächlich vorhandenen 26 Rollen** (nicht geplante). Bento projiziert sie auf 28 Tokennamen (`glide_bento/design_projection.py`), Werte identisch mit `DEFAULT_TOKENS`.

Skalierungsarten: `geometry` = Pixelwert, skaliert mit der Fenster-/Anzeigeskalierung des Hosts; `font` = Grundwert, Schriftstufe über `scaled_font_size`; `fixed` = skaliert nicht (Haarlinie, Fokusring).

| Rolle | Wert | Bedeutung | Skalierung | Ebene | Anwendung | Bento-Token | Genutzt von |
|---|---|---|---|---|---|---|---|
| `space.inline` | 4 | Smallest gap between related elements on one line | geometry | shell | icon and text, chip and chip, counter beside a field | — | Pilot Schnellerfassung |
| `space.tight` | 6 | Tight gap inside one group | geometry | shell | label and field, rows of one group | `header_icon_gap` | Pilot Schnellerfassung |
| `space.control` | 8 | Gap between controls of one bar | geometry | shell | action bars, field groups | `gap_compact`, `header_gap`, `footer_gap` | Schnellerfassung, Kopfkachel mit Werkzeugzeile |
| `space.group` | 12 | Gap between functional groups | geometry | shell | dialog and form groups, card to card (gap_default) | `gap_default` | Schnellerfassung, Ende der Seitenleiste |
| `space.section` | 16 | Gap between sections | geometry | shell | section to section, grid margin (gap_relaxed, grid_margin) | `gap_relaxed`, `grid_margin` | — |
| `inset.dialog` | 24 / 18 | Outer margin of dialog content (horizontal, vertical) | geometry | shell | modal dialogs of the Glide surface; Ausnahme: dialogs with their own domain geometry | — | Pilot Schnellerfassung |
| `inset.card` | 18 / 15 | Card inner margin (D112) | geometry | bento | cards of the Bento start page; Ausnahme: compact cards use inset.card_compact | `card_padding_x`, `card_padding_y` | — |
| `inset.card_compact` | 12 / 10 | Inner margin of compact cards (D112) | geometry | bento | compact cards | `card_compact_padding_x`, `card_compact_padding_y` | — |
| `type.caption` | 9 | Additional note, source line | font | shell | counters, sources | `font_size_caption` | — |
| `type.small` | 10 | Small helper text | font | shell | hints, messages | `font_size_small` | — |
| `type.body` | 12 | Running text and field content | font | shell | fields, lists, descriptions | `font_size_body` | — |
| `type.subtitle` | 13 | Subtitle | font | shell | card subtitles | `font_size_subtitle` | — |
| `type.section` | 16 | Section and dialog title | font | shell | dialog titles, section heads | `font_size_title` | — |
| `type.title` | 22 | Page title | font | shell | page heads | `font_size_headline` | — |
| `row.task` | 36 | Height of a task row | geometry | shell | task lists | `row_height_task` | — |
| `row.compact` | 28 | Height of a compact row | geometry | shell | compact lists; Ausnahme: the sidebar follows D113 | `row_height_compact` | — |
| `control.action` | 32 | Height of an action surface on cards | geometry | bento | card actions | `action_button_height` | — |
| `control.dialog` | 40 | Height of a dialog button | geometry | shell | dialog buttons; Ausnahme: the D32 control edge stays the upper limit | `dialog_button_height` | — |
| `icon.default` | 16 | Default icon size | geometry | shell | icons beside text | `icon_size` | — |
| `radius.card` | 18 | Corner radius of cards | geometry | shell | cards | `card_radius` | — |
| `radius.field` | 16 | Corner radius of input fields | geometry | shell | fields | `field_radius` | — |
| `radius.button` | 10 | Corner radius of buttons | geometry | shell | buttons | `button_radius` | — |
| `radius.badge` | 8 | Corner radius of small badges | geometry | shell | chips, badges | `badge_radius` | — |
| `border.none` | 0 | No border | fixed | shell | surfaces without outline | — | — |
| `border.hairline` | 1 | Hairline | fixed | shell | outlines | `border_width` | Pilot Schnellerfassung |
| `border.focus` | 2 | Focus ring | fixed | shell | keyboard focus | `focus_width` | — |

## Bewusst ausgeschlossen (`EXCLUDED`)

| Schlüssel | Grund |
|---|---|
| `null_spacing` | zero spacings are technical geometry, not a design value |
| `canvas_coordinates` | drawing, board and calendar coordinates are domain data |
| `scroll_regions` | scroll regions are computed at run time |
| `native_geometry` | menus, file dialogs and DPI metrics belong to the platform |
| `computed_widths` | dynamic column widths (today_columns, metadata widths) |
| `one_off_domain` | one-off domain metrics (image preview, pixel workshop) |
| `sidebar_geometry` | the sidebar follows D113 in glide_shell.workspaces |
| `home_grid_limits` | column thresholds of the start page stay in Bento |

## Genutzt von · Hauptansichten und Komponenten

Die gemeinsame Kopfkachel setzt `space.control` über `sync_header_card_tools` nur bei aktiver Werkzeugzeile. Windows, Python 3.14.7, Tk 9.1.0, 1360 × 860, Schrift mittel, künstlicher T420-Bestand. Der Abstand stammt aus der Pack-Konfiguration der Werkzeugzeile. Er ist kein Kartenaußenabstand.

| Bereich | Geprüfte Nutzung |
|---|---|
| Startseite, Notizen, Seiten, Zeichnungen | Kopfkachel mit 8 px |
| Listen und Ordner, Vorlagen, Kalender, Wochenrückblick | Kopfkachel mit 8 px. Kalender- und Drag-Koordinaten sind fachlich. |
| Verspätet, Heute, Tagesplanung, In Bearbeitung | Kopfkachel mit 8 px. Die Zeilenberechnung bleibt im Host. |
| Labels, Papierkorb, Liste, Tabelle, Notizbuch | Kopfkachel mit 8 px. Tabellenbreiten und Zeichenraster bleiben unabhängig. |
| Verlauf | Keine aktive Werkzeugzeile im geprüften Zustand. Kein zusätzlicher Abstand. |
| Navigation, Einstellungsfuß | `mount_listapp_workspace_host` setzt `sidebar_end_gap` aus `space.group`. |
| Schnellerfassung | `show_quick_capture` liest Innenrand, Feldrahmen und die vier Abstandsrollen über `quick_capture_layout`. |
| Formulare, Einstellungen, Galerie, Startseitenkarten | `form_dialog.build` bleibt Host-Gerüst. Bento nutzt seit V1.141.41 die Projektion über `ui_design.bento_token_values` (Projektion zuerst, Host-Grenzen und `layout` zuletzt). |

## Regeln

- Eine Rolle hat genau einen Namen, eine Bedeutung und einen Wert; `validate()` prüft Eindeutigkeit und Vollständigkeit (T409).
- Neue Rollen nur mit nachgewiesenem Bedarf (mindestens zwei Ansichten mit gleicher Bedeutung); keine zusätzliche Token-Ebene.
- Hosts übernehmen Rollen ausdrücklich; die Einführung ändert keine Oberfläche. Direkte Zugriffe über `ui_design.quick_capture_layout` und `header_layout` zählen als Nutzung. Gleiche Zahlen allein belegen keine Rollenbindung. Die gemeinsame Kopfkachel verwendet `tools_gap` in `app.pyw`, die Navigation `sidebar_end_gap` in `sidebar_host.py`. Ein Strich bezeichnet fehlende direkte Nutzung über den Vertrag.
- Der Vertrag importiert kein Tkinter, keine Bento- oder Hostmodule und enthält keine Nutzerdaten.
