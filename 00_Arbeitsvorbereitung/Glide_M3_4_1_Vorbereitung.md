# Glide M3.4.1 – Vorbereitung der ersten Migrationswelle (keine Ausführung)

Stand: 26.12.2026 · Glide 1.4.2, System V1.141.38 · **Nur Planung.** M3.4.1 bleibt gesperrt bis zur persönlichen Pilotabnahme **und** zur gesonderten Freigabe. Datengrundlage: statische Auswertung von `app.pyw` (AST, 55 Dialogfunktionen, 612 Abstandsargumente). Es gibt **keine Nutzungstelemetrie**; „Aufrufstellen“ (Zahl der Verweise in `app.pyw`) ist nur ein Näherungswert für die Nutzungshäufigkeit.

**Ausführungsstand (20.12.2026, Nachtrag):** Die sechs vorbereiteten Dialoge wurden gemessen und lokal umgesetzt (Commit `a31c84e4`, System V1.141.1, im offenen Draft-PR #270; die übrigen sechs Dialoge sind ebenfalls gemessen: Tabellenspalten, Austauschformat und die Seitendetails-Überschrift wurden migriert, Journal-Filter, Tageshinweise und gespeicherte Filter bleiben nach dokumentierter Prüfung unverändert). `themed_input_dialog`, `themed_choice_dialog`, `themed_due_dialog`, `edit_task_field` und `ask_template_fields` nutzen das Hostmodul `form_dialog.py` (feste Aktionsleiste, Bildlauf bei Bedarf, umbrechende Titel). `create_container_dialog` wurde geprüft und bewusst nicht migriert, weil er bereits eigenen Bildlauf und eine feste Aktionsleiste hat. Messwerte, Defekte und Nachweise stehen im [Vollständigkeitsaudit](Glide_1_4_Vollstaendigkeitsaudit.md) (A-30) und im CHANGELOG. Die übrigen sechs Dialoge des Plans bleiben offen (A-31).

## 1. Auswahlkriterien
Häufigkeit (Aufrufstellen), Vergleichbarkeit mit der Schnellerfassung (Beschriftung + Feld + Hinweis + Aktionsleiste), belegte Inkonsistenz, mögliche Kleinfensterprobleme, wiederkehrende Formularrollen, geringes funktionales Risiko (kurze Funktion, keine Domänenlogik im Layout).

**Belegte Inkonsistenz, gilt für alle Kandidaten:** `DIALOG_PAD_Y = SPACING[22]` (Vertrag: `inset.dialog` vertikal 18, horizontal 24 identisch). Die Umstellung ändert den vertikalen Innenrand um 4 px; das liegt an der Toleranzgrenze „bewusst vereinheitlicht ≤ 4 px je Rolle“ und ist je Dialog auszuweisen. Außerdem nutzen die Kandidaten Abstände wie `(0, 6)`, `(0, 12)`, `(0, 14)`, `(18, 0)`, `(20, 0)`, `(16, 0)`, `(10, 0)`, die Rollen `space.tight` (6), `space.group` (12) und `space.control` (8) nahekommen; 14, 16, 18, 20 sind **keine** Rollenwerte und müssen einzeln begründet (≤ 4 px Angleichung) oder als Ausnahme belassen werden.

## 2. Erste Welle (6 Dialoge, Reihenfolge)

| # | Funktion | Aufrufstellen | Zeilen | Abstandsargumente (Literale) | Bestehende Gestaltung | Anwendbare Rollen | Erwartete Verbesserung | Kleinfenster |
|---|---|---|---|---|---|---|---|---|
| 1 | `themed_input_dialog` | 14 | 92 | 10 (4) | Rand `DIALOG_PAD_X/Y` (24/22), Beschriftung `(0,6)`, Feld über `FIELD_*`, Aktionen `(20,0)` | `inset.dialog`, `space.tight`, `space.group`, `space.control`, `control.dialog` | vertikaler Rand 22→18, Aktionsabstand 20→ Gruppe 12/16 (≤ 4 px), gleiche Textachse wie Schnellerfassung | kurz, kein Bildlauf nötig; Mindestgröße messen |
| 2 | `themed_choice_dialog` | 26 | 83 | 10 (4) | wie 1, zusätzlich `(0,12)` | wie 1 | wie 1; häufigster Auswahldialog | Listenlänge variabel → Bildlauf-Bedarf messen |
| 3 | `themed_due_dialog` | 12 | 92 | 7 (5) | Feld + Hinweis + Aktionen `(0,14)`, `(18,0)`, `padx(0,10)` | wie 1 plus `space.inline` | Fälligkeitsfeld identisch zur Schnellerfassung (gleiches Feldmuster) | kurz |
| 4 | `edit_task_field` | 8 | 130 | 8 (6) | `(8,0)`, `(0,4)`, `(0,10)`, `(12,0)` | wie 1 | Beschriftung→Feld 6, Gruppen 12 | Inhalt je Feldtyp unterschiedlich: messen |
| 5 | `ask_template_fields` | 4 | 39 | 6 (4) | `(4,12)`, `(16,0)`, `(6,2)` | wie 1 | einheitliche Feldfolge | **Feldzahl dynamisch → höchstes Kleinfensterrisiko der Welle**, Bildlauf nach Referenzprinzip |
| 6 | `create_container_dialog` | 25 | 281 | 22 (18) | eigener Bildlauf und `minsize`, Abstände `(8,4)`, `24`, `12`, `18` | wie 1 | größte sichtbare Konsistenzwirkung (häufiger Anlegedialog) | hat bereits Bildlauf: nur Prüfung, kein Umbau |

Begründung der Reihenfolge: 1–3 sind kurz, sehr häufig und der Schnellerfassung strukturell am ähnlichsten (geringes Risiko, erster Nachweis der Übertragbarkeit); 4–5 prüfen den Bildlaufmechanismus; 6 zuletzt wegen Umfang. **Zweite Welle (nicht Teil der ersten Freigabe):** `show_print_dialog`, `show_calendar_export_dialog`, `ask_app_backup_sections`, `themed_page_details_dialog`, `show_daily_hint_settings`, `show_journal_filter_dialog`, `show_table_columns_dialog`, `show_exchange_spec_dialog`.

## 3. Pro Dialog festzulegende Belege und Kriterien (gleich für alle sechs)

- **Betroffene Module/Funktionen:** die genannte Methode in `01_Repository/Glide/src/glide/app.pyw`, eine rollenbasierte Layoutfunktion in `ui_design.py` je Dialog (kein neues `ListApp`-Methodenbudget, WA-50), Lieferkopie in `07_Python-Versionen`.
- **Vorher-/Nachher-Belege:** Messung wie `pilot_geometrie.py` (Widget-Geometrien, Textachsen, Abstände) für DE/EN, hell/dunkel, Schriftstufe mittel/groß, normale und kleinste Größe, mit synthetischen Daten; Aufnahmen für Normalfall, Fokus, Fehlerzustand.
- **Gezielte Tests:** Vertragstest (Rollen statt Rohzahlen im Dialog), die bestehende Suite des Dialogs, eine Kleinfensterprüfung nach dem Muster in `test_eingabe3333`, Lieferparität, Shell-Importregel. Keine Vollprüfung je Dialog.
- **Abnahmekriterien:** Toleranzen (ungewollt ≤ 2 px je Kante, vereinheitlicht ≤ 4 px je Rolle); nichts abgeschnitten, keine Überlappung, alle Bedienelemente erreichbar, Fokusreihenfolge und Funktionsreihenfolge unverändert, Trefferflächen nicht kleiner, Mindestgröße nicht schlechter, D112/D113 unberührt.
- **Rückkehr:** ein Commit je Dialog; `git revert`; keine Daten- oder Formatänderung.

## 4. Kleinfensterkorrektur als Referenzprinzip – Übertragbarkeit

**Prinzip (aus der Schnellerfassung):** scrollbarer Formularinhalt bei begrenzter Höhe; feste, immer erreichbare Aktionsleiste; natürliche Dialoggröße bleibt (Inhaltshöhe, höchstens 88 % der Bildschirmhöhe); unterstützte Mindestgröße bleibt; Meldungen und Fokusziele werden ins Sichtfeld gescrollt; Bildlaufleiste nur bei Bedarf; **keine verschachtelten Bildlaufbereiche** (wo ein Dialog bereits eine Tabelle/Liste mit eigenem Bildlauf hat, bleibt dieser; kein zweiter äußerer).

**Voraussetzungen für die Übertragung:** Aktionsleiste liegt außerhalb des Inhaltsbereichs und wird zuerst gepackt; Inhalt ist ein einziger Frame; die Dialoggröße kommt aus `_center_dialog` (Anfangsgröße aus dem Inhalt); kein eigener Bildlauf im Dialog; Texte umbrechen über `wraplength` nach Breite.

**Tatsächlich zu prüfende Ansichten (Heuristik, noch nicht gemessen):** 28 der 55 Dialogfunktionen enthalten bereits Bildlauf, Tabelle oder Liste und sind **nicht** betroffen. Übrig bleiben 17 Dialoge ohne Bildlauf mit mindestens 60 Zeilen, die zuerst **gemessen** werden (Öffnen bei `minsize`, Suche nach nicht abgebildeten Widgets wie in `probe_klein`): `show_exchange_export_dialog`, `show_usage_locations_dialog`, `open_label_manager`, `show_data_safety_overview`, `show_home_tiles_dialog`, `edit_task_field`, `themed_page_details_dialog`, `show_exchange_import_dialog`, `page_icon_dialog`, `show_backup_compare_dialog`, `themed_input_dialog`, `themed_due_dialog`, `show_calendar_export_dialog`, `show_print_dialog`, `ask_app_backup_sections`, `show_exchange_patch_dialog`, `show_table_columns_dialog`. Erst die Messung entscheidet, ob ein Dialog tatsächlich betroffen ist; kurze Dialoge (themed_input/due) werden voraussichtlich nicht betroffen sein. Keine pauschale Übertragung.

## 5. Freigabetore
Pilotabnahme (macOS/Windows) → Entscheidung zum Merge der M3-Commits → Freigabe M3.4.1 → je Dialog Nachweis und Abnahme.
