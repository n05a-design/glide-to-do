# Glide 1.4.x – Vollständigkeitsaudit der Unified Foundation

Stand 01.01.2027 · Glide 1.4.6 · Glide-System V1.141.56 · Shell 0.27.3 · Bento 0.16.2 · Formate 27/2/2/2 · Inhaltsstand damals (Main `5fcdf129`): Glide-System V1.141.0

**Aktueller Status (27.12.2026):** Glide 1.4.1 ist veröffentlicht ([Release-Gate-Register](Glide_1_4_Release_Readiness.md)). Ecosystem Foundation 1.4.5 (`V1.141.44`) ist vorbereitet: PR #324 (`e69b1eff`) ist in `main` integriert, STEPS (`85263c8d`, PR #346) und Chess & Chains (`5f278e33`, PR #110) nutzen auf `main` denselben Format-2-Checkpoint `93c5cccf56c69cf0` (Quelle `e0ab6d03`, App `1.4.4`, Blob `0a1c71215be248d27024b180f40720ab6165bcbf`); Null-Diff der Framework-Laufzeitdateien und Werkzeuge gegen `e0ab6d03`. Persönliche Abnahmen R13–R16, Windows-DPI-/Screenreader-Abnahmen und Consumer-`main`-Nachläufe (`STEPS 52160650516`, `Chess 52161970697`) bleiben offen. Fortgeschrieben werden nur das Statusregister 4.0, die Zeilen A-30 bis A-36 in 4.2 und die Zusammenfassung 4.5. Alle übrigen Abschnitte sind datierte Nachweise und behalten ihre damaligen Angaben.

Die macOS-Abnahme auf Main `adc7b316` bestätigte im deutschen Showcase das Vorlagenformular bei schmalem Fenster, die gefüllte Vorschau und den Abbruch (Teilnachweis zu A-30). Rückmeldung zur Auffindbarkeit und Korrekturschnitt siehe [HQA-002](Glide_HQA_Verbesserungsregister.md#hqa-002--vorlagenauswahl-im-dateimenü).

Dieser Bericht ist die verbindliche Soll-/Ist-Matrix für Glide 1.4. Die Versionsnummer gilt nicht als Abschlussnachweis. Maßgeblich ist je Anforderung, ob der Bestandteil vorhanden, belegt und freigegeben ist. Der Soll-Umfang wurde aus den vorhandenen Quellen übernommen und nicht nachträglich umdefiniert. Wo die Quellen eine Anforderung nur mittelbar enthalten, steht das in der Spalte „Quelle“.

## Aktueller Abgleich vom 23.12.2026

Der [Entwicklungsplan](Glide_Entwicklungsplan.md#hqa--lokale-produktabnahme-140) führt den aktuellen Arbeitsstatus. Maßgeblich für konkrete Prüfergebnisse ist der [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md#lokale-freigabeprüfung-für-glide-140-23122026). Die folgenden datierten Auswertungen dokumentieren den damaligen Stand. Insbesondere sind M3.4.1, D116 und die HQA-Korrekturen inzwischen in Main `22a38de1` integriert. Die persönliche macOS-Runde ist abgeschlossen. Die persönliche Windows-/DPI-Abnahme ist offen.

## 1. Verbindlicher Ausgangsstand und Prüfgrundlage

| Gegenstand | Wert | Beleg |
|---|---|---|
| Main | `5fcdf129662565456712dff9ac352691109858cc`, Tree `086c60b24d464c4cff5d777510f40e6250327034` | `git rev-parse`; Tree identisch mit dem Kopf von PR #269 (`6a34c633`) |
| Versionen | App 1.4.0 · System V1.141.0 · Shell 0.22.1 · Bento 0.11.0 · Formate 27/2/2/2 | `VERSION`, `GLIDE_SYSTEM_VERSION`, Checkpoint |
| Remote-Prüfung auf Main | Workflows Glide-Prüfung, Glide-Dokumentation, CodeQL und Glide-Paket macOS arm64 jeweils `success` | `gh run list --branch main` (Lauf 50614600421: Grundstufe Linux, Vollprüfung Windows x64 und Linux/Xvfb mit Tk 9.1, PowerShell-Bootstrap, Windows-Paket, Merge-Tor grün) |
| Remote nicht ausgeführt | Tk 9.1 mit AT-SPI/Orca, Tk 9.1 mit NVDA, UI-Diagnose Windows (übersprungen, kein Fehler) | derselbe Lauf, Status `skipped` |
| Native macOS-Prüfung | Grundstufe, 107 Suiten im Sammellauf plus die 49 übrigen Suiten einzeln, `test_arbeitsmodi --fall alle` 72 Fälle (Vordergrund): grün auf `6a34c633`. Der Tree ist mit Main identisch, deshalb gilt der Nachweis für `5fcdf129` | lokale Läufe vom 20.12.2026, macOS 27.3 arm64, CPython 3.14.11, Tk 9.1.0 Aqua |
| Framework-Checkpoint | Format 2, Kennung `3508f1c50dd6014b…`, aus Commit `5fcdf129…`, 75 Dateien, `--pruefen` bestanden | [Checkpoints/Glide_Framework_Checkpoint_1.4.0.json](Checkpoints/Glide_Framework_Checkpoint_1.4.0.json), Abschnitt 6 |

## 2. Überprüfung der extern festgestellten Befunde

| Nr. | Befund | Ergebnis der eigenen Prüfung |
|---|---|---|
| B1 | 341 von 341 Python-Lieferdateien sind byteidentisch | **Bestätigt.** `scripts/pflege/abgleich_07.py` meldet auf Main 172 Code-Dateien plus 169 Ressourcen = 341 ohne Abweichung (mit dem lokalen Folgeschnitt 173 + 169). |
| B2 | Seit dem Stand vor M3 wurde keine Quelldatei entfernt | **Bestätigt.** `git diff --name-status 4f7a3793 HEAD -- 01_Repository/Glide/src` enthält keine Löschung, nur drei Neuzugänge (`design_contract.py`, `design_projection.py`, im lokalen Schnitt `form_dialog.py`). |
| B3 | VIS-/UX-Korrekturen sind im Quellcode vorhanden | **Bestätigt** über die Regressionssuiten (`test_hintergrund330`, `test_fenster330`, `test_ui39`) und die D32-Kante 128 (`ui_design.py`). |
| B4 | Linux- und Windows-Vollprüfung des 1.4.0-Kandidaten grün | **Bestätigt**, jetzt auch auf Main selbst (Abschnitt 1). |
| B5 | M3.4 ist nicht abgeschlossen | **Bestätigt.** Von sechs Paketen ist keines integriert. M3.4.1 liegt lokal vor (Abschnitt 4). |
| B6 | Produktweite Übernahme der Gestaltungsrollen unvollständig | **Bestätigt.** Migriert war bis zum lokalen Schnitt allein die Schnellerfassung (21 Abstandsargumente). 55 Dialogfunktionen und 678 Argumente außerhalb von Dialogen sind offen (Plan, Abschnitt 1). |
| B7 | D116 ist als Folgeauftrag dokumentiert | **Bestätigt, mit Einschränkung:** Es existiert nur der Planungsauftrag. Eine Typ-/ID-Matrix fehlte bisher. Sie steht in Abschnitt 5. |
| B8 | G6.5 bewusst zurückgestellt | **Bestätigt** (Inhaberentscheidung 18.12.2026, G6-Matrix Abschnitt 11). |
| B9 | Framework-Checkpoint nicht eindeutig belegt | **Bestätigt und behoben.** Der Plan führte den Checkpoint `bc03bb04…` (aus `b6143008`, System V1.139.0) als aktuell. Für den qualifizierten 1.4-Stand gab es keinen. Er ist jetzt erzeugt und verifiziert (Abschnitt 6). |
| B10 | Historische Versionsangaben wurden durch den Versionswechsel teilweise verändert | **Bestätigt, in begrenztem Umfang.** Abschnitt 3. |
| B11 | Native Abschlussqualifizierung noch abzugleichen | **Abgeglichen.** Abschnitt 7. Offen bleiben nur persönliche Abnahmen und M3.4.5. |

## 3. Dokumentations- und Versionsintegrität (dauerhaft behoben, Stand PR #270)

**Befund (PR #269).** Der Versionswechsel auf 1.4.0 ersetzte in rund 170 Dokumenten App-Version und Stand-Datum. Ich habe jede ersetzte Zeile gegen den Vorgängerstand `c1ed57d0` geprüft. Als Verfälschung zählte eine Zeile, die einen datierten oder ausdrücklich historischen Zustand beschreibt und nun die aktuelle App-Version trug.

**Ursache.** `scripts/pflege/versionswechsel.py` schrieb jede Zeile um, die `standpruefung.py` meldete, per Ersetzung der ganzen Zeile samt Datumsmuster. Die Standprüfung kannte keinen Unterschied zwischen einer fortgeschriebenen Standzeile und einem historischen Beleg. Zusätzlich hatte mein Handschnitt für V1.141.x ältere Systemnummern in sechs historischen Verweisen überschrieben. Die Ursache lag also im Werkzeug und im Verfahren, nicht in einer einzelnen Zeile.

**Dauerhafte Lösung (Commit `8a5cba02`).**

| Klasse | Bedeutung | Behandlung |
|---|---|---|
| A | aktuelle Standzeile eines gepflegten Dokuments | wird beim Versionswechsel fortgeschrieben (Datum, App-Version) |
| B | historischer Beleg, Zeile endet mit `<!-- historisch -->` | zählt nicht als Standzeile, wird nie angefasst |
| C | festgeschriebenes Dokument (Version oder Datum im Namen, versionierter Ordner, „historisch“ im Titel) | unverändert; die Standprüfung verlangt dort keinen aktuellen Stand |

Muss eine Standzeile ältere Komponentenstände nennen, trennt sie diese mit „Inhaltsstand damals (Datum): …“ ab. Alles ab diesem Stichwort bleibt unverändert. Neue Regel **R16** in `standpruefung.py`: Eine nicht historische Standzeile mit der aktuellen App-Version darf System, Shell und Bento nur in den aktuellen Werten nennen (Ausnahme: der Teil nach „Inhaltsstand damals“ und „Mindest-Shell“). `versionswechsel.py` schreibt nur Befunde der Regeln R1 und R2 um, ändert über die reine Funktion `fortschreiben(zeile, alt, neu, datum)` nur den Teil vor „Inhaltsstand damals“, lässt Marker-Zeilen unberührt und prüft danach erneut. Bleibt die Standprüfung rot, endet das Werkzeug mit Fehler. Eine grüne Standprüfung wird nicht mit widersprüchlichem Inhalt erkauft.

**Wiederhergestellt oder getrennt** (aus Git `c1ed57d0`): vier Belegzeilen in Entwicklungsplan, Übergabe, `20_FUNKTIONEN` und `07_QA_BERICHT` (Klasse B), dreizehn Standzeilen mit „Inhaltsstand damals“ (Klasse A) und sechs historische V1.140.14-Verweise in Entwicklungsplan, Abnahme-Anleitung, Architektur, Funktionsübersicht und beiden Designrichtlinien. Die Übergabe erhielt einen führenden Abschnitt „Status Glide 1.4.0“.

**Regressionsnachweis.** `test_versionspflege.py` (Namensraum der reinen Funktion, Schonung der Belegzeilen, Beschränkung auf R1/R2) und `test_standpruefung.py` (Klasse `Komponentenstand`: R16 meldet alte Komponenten, erlaubt aktuelle und „Inhaltsstand damals“, Marker-Zeilen sind keine Standzeilen, das Repository hat keine R16-Befunde): 43 Tests grün. Eine Simulation des nächsten Wechsels 1.4.0 → 1.4.1 im Speicher schrieb 136 Zeilen in 134 Dateien fort und ließ alle „damals“-Teile unverändert.

**Grenze der Prüfung.** Die Zuordnung zu A, B oder C habe ich anhand von Schlüsselwörtern, Datum und Komponentenständen getroffen und die Treffer einzeln geprüft. Eine Zeile ohne diese Merkmale lässt sich nicht automatisch als verfälscht erkennen. Der vollständige Diff liegt in Git.

## 4. Soll-/Ist-Matrix

Zustände: COMPLETE · IMPLEMENTED_UNQUALIFIED · PARTIAL · MISSING · DEFERRED_APPROVED · BLOCKED · NOT_APPLICABLE. Spalte „Quelle“: Entwicklungsplan (EP), Inhaberauftrag Unified Foundation vom 13.12.2026 (IA), G6-Matrix (G6), Entscheidung Dxxx (Arbeitsrichtung), M3-Migrationsplan (M3P), VIS-/UX-Aufträge (VIS), Übergabe (ÜB), QA-Bericht (QA).

### 4.0 Verbindliches Statusregister

Jede Anforderung führt sechs getrennte Statusfelder. **Der Gesamtzustand (Spalte rechts) bezieht sich auf den tatsächlich definierten Umfang der Zeile**, nicht auf die Versionsnummer. Felder: *Impl* = Implementierung im Quellcode, *Integr* = in Main (M), auf `entwicklung` (E) oder nicht integriert, *Auto* = automatisierte Qualifizierung (Grundstufe, Suiten, Red-Green), *Nativ* = native macOS-/Windows-Qualifizierung, *Persönl* = persönliche Abnahme des Inhabers, *Veröff* = eigener Veröffentlichungsnachweis; M allein belegt keine Veröffentlichung in v1.4.1. Zeichen: ✔ erfüllt, ○ offen, – nicht anwendbar, ◐ teilweise.

| ID | Anforderung (Kurzform) | Impl | Integr | Auto | Nativ | Persönl | Veröff | Gesamt |
|---|---|---|---|---|---|---|---|---|
| A-01 | M0 Ausgangsstände | ✔ | M | ✔ | – | ✔ | – | COMPLETE |
| A-02 | M1 Modulbasis, Übernahme, Rückkehr | ✔ | M | ✔ | ✔ | ✔ | – | COMPLETE |
| A-03 | Format-2-Checkpoint 1.4.0 | ✔ | M | ✔ | – | ○ (Pin-Freigabe) | – | COMPLETE (Reproduzierbarkeit isoliert: A-58; Nachfolger `c4f322ae` aus v1.4.1) |
| A-04 | G6.1 Hostvertrag | ✔ | M | ✔ | ✔ | ✔ | – | COMPLETE |
| A-05 | G6.2 Seitenleiste | ✔ | M | ✔ | ✔ macOS · ○ Windows-DPI | ○ | – | COMPLETE (technisch) |
| A-06 | G6.3 Einstellungen | ✔ | M | ✔ | ✔ | ✔ | – | COMPLETE |
| A-07 | G6.4 Produktidentität | ✔ | M | ✔ | ✔ macOS | ○ | – | COMPLETE (technisch) |
| A-08 | G6.5 Lizenzdarstellung | – | – | – | – | Zurückstellung erteilt | – | DEFERRED_APPROVED |
| A-09 | G6.6 Matrix, Glide-Anteil | ◐ | M | ✔ | – | – | – | PARTIAL (Schließung: A-61) |
| A-10 | E07A STEPS-Pin | ◐ (Etappe A, Host-Main) | – | – | – | ○ | – | PARTIAL (Abnahme im Host, Etappe B) |
| A-11 | E07B Chess & Chains-Pin | ◐ (Etappe A, Host-Main) | – | – | – | ○ | – | PARTIAL (Abnahme im Host, Etappe B) |
| A-12 | D112 Unified Header Card | ✔ | M | ✔ | ✔ macOS | ✔ 19.12. | – | COMPLETE |
| A-13 | M3.1 Designinventar | ✔ | M | ✔ | – | ✔ | – | COMPLETE |
| A-14 | M3.2 Gestaltungsvertrag | ✔ | M | ✔ | – | ✔ | – | COMPLETE |
| A-15 | M3.3 Pilot Schnellerfassung | ✔ | M | ✔ | ✔ macOS · ○ Windows | ✔ macOS | – | COMPLETE |
| A-16 | VIS-01 bis VIS-05 | ✔ | M | ✔ | ✔ macOS | ✔ | – | COMPLETE |
| A-17 | D115 Textachsen und Abstandsrollen produktweit | ◐ | M | ◐ | ○ | ○ | – | PARTIAL (A-30 bis A-36) |
| A-20 | Persönliche Abnahme, Windows-DPI, Screenreader | – | – | – | ○ | ○ | – | BLOCKED (Inhaber) |
| A-21 | Native Vollprüfung macOS | – | M | ✔ | ✔ übertragen (Baumgleichheit) | – | – | COMPLETE (Umfang siehe Abschnitt 7) |
| A-22 | `kompakt_verlorenes_loslassen` | – | M | ✔ Vordergrund | ✔ | – | – | COMPLETE (Umgebungseffekt Fokus) |
| A-23 | CodeQL | – | M | ✔ | – | – | – | COMPLETE |
| A-30 | M3.4.1 Formulardialoge (12 Dialoge) | ✔ 7 migriert, 5 gemessen ohne Mangel | M (PR #270, Merge `13dcaf48`, 20.12.2026) | ✔ macOS, Fokusvertrag korrigiert (327f4655) | ✔ Windows-Vollprüfung grün (Lauf 50681909594; zuvor rot: 50660317541, 50677294470), Linux, CodeQL, Paketierung grün | ○ (auf dem zusammengeführten Main) | – | IMPLEMENTED_UNQUALIFIED (integriert; persönliche Abnahme offen) |
| A-31 | M3.4.1 übrige sechs Dialoge | ✔ (in A-30 erledigt) | M (PR #270) | ✔ macOS | ✔ wie A-30 | ○ | – | IMPLEMENTED_UNQUALIFIED (wie A-30) |
| A-32 | M3.4.2 Verwaltungs-/Info-Dialoge (26) | ✔ | M #306 und #313 | ✔ | ✔ Mac und Windows, Restbefunde nachgeprüft | ◐ Mac 1.4.2 auf `bb57b79e`, Windows offen | – | IMPLEMENTED_UNQUALIFIED |
| A-33 | M3.4.2b komplexe Masken | ✔ (V1.141.23, Restbefunde V1.141.24) | M #306 und #313 | ✔ | ✔ Mac und Windows, Restbefunde nachgeprüft | ◐ Mac 1.4.2 auf `bb57b79e`, Windows offen | – | IMPLEMENTED_UNQUALIFIED |
| A-34 | M3.4.3 gemeinsame Komponenten | ✔ (V1.141.24) | M #306 und #313 | ✔ | ✔ Mac und Windows, Restbefunde nachgeprüft | ◐ Mac 1.4.2 auf `bb57b79e`, Windows offen | – | IMPLEMENTED_UNQUALIFIED |
| A-35 | M3.4.4 Hauptansichten | ✔ V1.141.33 bis V1.141.39 | M #313 und #319 | ✔ T420 Linux und Windows | ✔ Mac-GUI (T393, T420 26/26, Mindestgröße 75/68) auf `e870a2a9` (Lauf 52026990551), Windows bis V1.141.39 | ○ R13–R16 | – | IMPLEMENTED_UNQUALIFIED |
| A-36 | M3.4.5 Abschlussqualifizierung und Distribution | ✔ V1.141.41/V1.141.42 (Bento-Projektion produktiv, App 1.4.4) | – | ◐ | ◐ Windows | ○ | – | IMPLEMENTED_UNQUALIFIED |
| A-37 | Vorbedingung VIS/UX deckt kein M3.4-Paket ab | – | – | – | – | – | – | NOT_APPLICABLE |
| A-40 | D116 Standardsymbol je Objekttyp | ✔ zehn Arten, Kontrast je Zustand | M | ✔ macOS | ○ (Windows-DPI, nativer Vollauf offen) | ○ (Abnahmekandidat bereitgestellt, nicht abgenommen) | – | IMPLEMENTED_UNQUALIFIED (verbindlicher Bestandteil von 1.4, nicht optional) |
| A-41 | E03 Symbolbibliothek | ✔ | M | ✔ | – | – | – | COMPLETE |
| A-42 | Individuelles Icon je Liste/Ordner | ✔ | M | ✔ | – | – | – | COMPLETE |
| A-43 | Systemglyphen `ICONS` | ✔ | M | ✔ | – | – | – | COMPLETE |
| A-50 | VIS-06 „Über Glide“ Herzzeile | ✔ | M | ✔ | ✔ macOS | ✔ 19.12. | – | COMPLETE |
| A-51 | Design Quality Review II UX-01: Aktionssuche findet Sicherungsbegriffe | ✔ | M | ✔ | ✔ macOS | ✔ 19.12. | – | COMPLETE |
| A-52 | Design Quality Review II UX-02: Datei › Importieren/Exportieren | ✔ | M | ✔ | ✔ macOS | ✔ 19.12. | – | COMPLETE |
| A-53 | Altes UX-01 (D101): Gelb im Dunkelmodus | ✔ | M | ✔ | ✔ macOS | ○ nicht gesondert dokumentiert | – | COMPLETE |
| A-54 | Altes UX-02: Unterstreichung mit Aussparung (Skip Ink) | – | – | – | – | Tk bietet es nicht, technisch bewertet | – | DEFERRED_APPROVED (technisch) |
| A-55 | Altes UX-03 (D103): Verknüpfungschip im Seitenkopf | ✔ | M | ✔ | ✔ macOS | ○ nicht gesondert dokumentiert | – | COMPLETE |
| A-56 | Symbolregistrierung: Standardsymbole, einheitlicher neutraler Fallback | ✔ (`standard_symbols.py`, ICONS, Textrückfälle) | M | ✔ | ○ | ○ | – | IMPLEMENTED_UNQUALIFIED |
| A-57 | Release-Readiness: Verträge, Notizen, Handbuch, Showcase, Lizenzen, Prüfsummen | ✔ | M | ✔ | ✔ | ✔ Freigabe 24.12. | ✔ v1.4.1 | COMPLETE |
| A-58 | Neuer Framework-Checkpoint auf finalem Quellstand, Wiederherstellbarkeit isoliert belegt | ◐ (1.4.0-Punkt vorhanden) | – | ◐ | – | – | – | PARTIAL (Zwischenpunkt `c4f322ae` reproduzierbar und isoliert wiederhergestellt; Abschluss nach M3.4.5) |
| A-59 | Installierbarer Distributionskandidat (macOS arm64, DMG, Windows x64/Installer/portabel, Python-Lieferung, Skill, Handbuch DE/EN, Showcase, Lizenzinventar, SHA-256, Homebrew/winget-Vorlagen) | ◐ | M | ✔ | ◐ | ○ | ✔ v1.4.1 | PARTIAL (Homebrew, winget und Signierung offen) |
| A-60 | Version-/Dokumentationsintegrität dauerhaft | ✔ | M | ✔ | – | – | – | COMPLETE |
| A-61 | G6.6 Glide-seitig (ausführbare Anforderungen) | ◐ | M | ◐ | – | – | – | PARTIAL; E07A/E07B bleiben getrennte Host-Aufträge |

### 4.1 Ursprünglich für 1.4 vorgesehen (M0 bis M3 des Inhaberauftrags)

| ID | Quelle | Soll | Ist | Pfad / Nachweis | Freigabe | Rest | Prio | Nächste Maßnahme | Zustand |
|---|---|---|---|---|---|---|---|---|---|
| A-01 | IA M0, EP M0 | Ausgangsstände, Checkpoints, Abgleich dokumentiert | Vorhanden | EP M0 („GEPRÜFT“) | – | – | – | – | COMPLETE |
| A-02 | IA M1, EP M1 | Gleiche Modulbasis, klare Quelle, reproduzierbare Übernahme, Rückkehr | Werkzeuge `shell_uebernehmen.py`, `framework_checkpoint.py`, Manifest und `--pruefen` vorhanden; Linux/Windows/macOS-CI grün | QA „M2-Checkpoint“ | M2-Pin `d10a9200…` am 13.12.2026 freigegeben | – | – | – | COMPLETE |
| A-03 | IA M1, D109, D104 | Format-2-Checkpoint des qualifizierten Quellstands | Erzeugt: Kennung `3508f1c50dd6014b`, Commit `5fcdf129…`, Shell 0.22.1, Bento 0.11.0, System V1.141.0, 75 Dateien, keine lokalen Abweichungen, `--pruefen` ok | Abschnitt 6, `Checkpoints/` | **Kein** Consumer-Pin freigegeben | Freigabe durch den Inhaber, wenn STEPS oder Chess & Chains übernehmen | P3 | Nachfolger aus v1.4.1: `c4f322ae26da1d21` (`effa859a`, Shell 0.23.2, Bento 0.11.0, System V1.141.21, 75 Dateien), Kandidat für die erste Ökosystem-Synchronisierung | COMPLETE (Checkpoint) |
| A-04 | G6.1 | Hostvertrag und Einstellungsinventar | In Main (PR #249) | G6 Abschnitt 11 | erteilt | – | – | – | COMPLETE |
| A-05 | G6.2, D113 | Seitenleiste mit drei Zuständen, ein Umschalter | In Main (PR #263/#264); Suiten T407, WorkspaceHost | G6 Abschnitt 11 | technisch erteilt | Persönliche macOS-/Windows-Abnahme, Windows-DPI | P2 | Abnahme durch den Inhaber (siehe A-20) | COMPLETE (technisch) |
| A-06 | G6.3, D114 | Einstellungen als kategorisierte Oberfläche | In Main (PR #250), Shell 0.18.0 / Bento 0.9.0 | G6 | erteilt | – | – | – | COMPLETE |
| A-07 | G6.4 | Produktidentität, Info-Menü | In Main (PR #265, `b6143008`) | G6 | erteilt | Persönliche Abnahme | P2 | wie A-20 | COMPLETE (technisch) |
| A-08 | G6.5, D114 | Lizenzdarstellung nur zur Information | Nicht umgesetzt, Bausteine und Tests erhalten | G6 Abschnitt 11 | Zurückstellung durch Inhaberentscheidung 18.12.2026 | Umsetzung nur auf neuen Auftrag | P3 | Keine; Lizenzseite bleibt als zurückgestellt ausgewiesen | DEFERRED_APPROVED |
| A-09 | G6.6 | Systemübergreifende Matrix mit tatsächlichen Pins | Restmatrix Stand 25.12.2026 mit den tatsächlichen Pins der Hauptzweige: STEPS und Chess & Chains seit Etappe A beide `c4f322ae`; native Abnahme offen | G6 Abschnitt 12 | – | Abschluss braucht E07A/E07B und native Abnahmen | P2 | Nach Entscheidung zu A-10/A-11 schließen | PARTIAL |
| A-10 | EP M2, E07A | STEPS: SettingsPanel auf qualifizierten Pin | Host-Auftrag am 25.12.2026 erteilt; Etappe A auf `c4f322ae` in STEPS-Main `2affc41d` ([steps #338](https://github.com/n05a-design/steps/pull/338)) | E07A | – | Native Prüfung und Abnahme im Host | P2 | Etappe B nach M3.4.5 | PARTIAL |
| A-11 | EP M2, E07B | Chess & Chains: SettingsWindow auf freigegebenen Pin | Host-Auftrag am 25.12.2026 erteilt; Etappe A auf `c4f322ae` in Chess-&-Chains-Main `c550a864` ([chess-and-chains #106](https://github.com/n05a-design/chess-and-chains/pull/106)) | E07B | – | wie A-10 | P2 | wie A-10 | PARTIAL |
| A-12 | D112 | Unified Header Card | In Main, Suiten grün, VIS-01 bis VIS-05 aufgesetzt | QA, `test_hintergrund330`, D32-Kante 128 | erteilt, Inhaberabnahme 19.12.2026 | – | – | – | COMPLETE |
| A-13 | M3.1, EP M3 | Designinventar mit gezählten Baselines | `Glide_M3_1_Designinventar.md` | Plan/Inventar | erteilt | – | – | – | COMPLETE |
| A-14 | M3.2, D115 | Gestaltungsvertrag in der Shell, Rollen | `design_contract.py` (Shell), `design_projection.py` (Bento), Rollenreferenz | Vertrags- und Importtests (T409) | Variante A durch den Inhaber | – | – | – | COMPLETE |
| A-15 | M3.3 | Pilot: Schnellerfassung als Referenzdialog | Migriert, R01/R02, Inhaberabnahme 19.12.2026 (macOS, visuell) | `Glide_M3_3_Pilotabnahme.md` | erteilt | Windows-Abnahme (A-20) | – | – | COMPLETE |
| A-16 | VIS-01 bis VIS-05 | Visuelle Produktkorrekturen | Im Quellcode, Suiten angepasst, D32-Kante 128 | Plan Abschnitt 6 | erteilt, Kante 128 durch Inhaberfreigabe | – | – | – | COMPLETE |
| A-17 | D115, M3 Punkt 3 bis 4 | Gemeinsame Textachsen und Abstandsrollen produktweit | Nur Schnellerfassung und Bento-Projektion. Der übrige Host verwendet weiter eigene Abstände | M3P Abschnitt 1 | – | M3.4.1 bis M3.4.5 (A-30 bis A-37) | P1 | siehe Abschnitt 4.2 | PARTIAL |

### 4.2 M3.4 – Gestaltungsrollen im Host

Plan: [Glide_M3_4_Migrationsplan.md](Glide_M3_4_Migrationsplan.md). Keine mechanische Migration. Jedes Paket braucht Messung, belegten Defekt oder Nutzwert, Rot-Grün-Beleg und die volle Grundstufe.

| ID | Paket | Soll | Ist | Nachweis | Freigabe | Rest | Prio | Nächste Maßnahme | Zustand |
|---|---|---|---|---|---|---|---|---|---|
| A-30 | M3.4.1 – die sechs vorbereiteten Formulardialoge | `themed_input_dialog`, `themed_choice_dialog`, `themed_due_dialog`, `edit_task_field`, `ask_template_fields`, `create_container_dialog` | In Main (PR #270, System V1.141.1). Die zunächst rote Windows-Prüfung ist behoben (Abschnitt 4.2a). Fünf Dialoge nutzen das Hostmodul `form_dialog.py`; `create_container_dialog` wurde geprüft und bewusst nicht migriert (eigener Bildlauf, feste Aktionsleiste, kein Mangel) | Messung `dlg_probe.py`; Rot-Grün in `test_eingabe3333` (Dialogbreite 1504 px); 40 Aufnahmen im Normalfall pixelgleich | – | Persönliche Abnahme | P1 | Sichtprüfung durch den Inhaber | IMPLEMENTED_UNQUALIFIED |
| A-31 | M3.4.1 – die übrigen sechs Dialoge des Plans | `show_journal_filter_dialog`, `show_daily_hint_settings`, `show_table_columns_dialog`, `show_exchange_spec_dialog`, `themed_page_details_dialog`, `SavedFilters.edit_dialog` | Gemessen (DE/EN, hell/dunkel, begrenzte Höhe, langer Titel, Probe `dlg_probe2.py`). Mangel bei Tabellenspalten und Austauschformat (Aktionen unerreichbar bei 36 % Bildschirmhöhe) und bei der Seitendetails-Überschrift (Breite 1500 px): migriert bzw. umbrochen, Normalfall pixelgleich. Journal-Filter, Tageshinweise und gespeicherte Filter ohne Mangel, unverändert | `test_eingabe3333` (Rot-Grün gegen vorherigen Stand), zehn betroffene GUI-Suiten grün | – | wie A-30 | P1 | wie A-30 | IMPLEMENTED_UNQUALIFIED |
| A-32 | M3.4.2 | 26 Verwaltungs-, Austausch-, Informationsdialoge, aufgeteilt in drei Teilpakete | Umgesetzt in System V1.141.21 (App 1.4.1), Restbefunde in V1.141.22 | [HQA-Register](Glide_HQA_Verbesserungsregister.md#m342--verwaltungs--austausch--und-informationsdialoge) | – | Windows-Sichtabnahme und Screenreader | P2 | Mac-Restabnahme 1.4.2 bestätigt, Windows nach Prüfliste | IMPLEMENTED_UNQUALIFIED |
| A-33 | M3.4.2b | Komplexe Masken (z. B. `item_form_dialog`) | Umgesetzt in V1.141.23: 22 Zustände gemessen, belegte Mängel behoben | M3P, Abschnitt M3.4.2b | – | Windows-Sichtabnahme und Screenreader | P3 | Zeichen- und Pixelwerkstatt bleiben ausgenommen | IMPLEMENTED_UNQUALIFIED |
| A-34 | M3.4.3 | Gemeinsame Komponenten (`_make_dialog_button`, 246 Aufrufer u. a.) | Umgesetzt in V1.141.24 mit Shell 0.24.0 und Bento 0.12.0: Aufrufer gemessen, belegte Abweichungen behoben | M3P, Abschnitt M3.4.3 | – | Windows-Sichtabnahme und Screenreader | P3 | – | IMPLEMENTED_UNQUALIFIED |
| A-35 | M3.4.4 | Hauptansichten A–F, H1–H8 | In Main über #313, #319 und gebündelten 1.4.4-Stand (#323 `be3512f5`) | [QA](../01_Repository/Glide/docs/07_QA_BERICHT.md), Läufe 51959462145, 51980997670 und Mac-Nachtest 52026990551 | – | R13–R16 | P3 | Persönliche Abnahme R13–R16 (Versionsstand bereits in 1.4.4 gebündelt) | IMPLEMENTED_UNQUALIFIED |
| A-36 | M3.4.5 | Abschlussqualifizierung, Parameter, Rollennutzung und produktive Bento-Projektion | V1.141.40–V1.141.44 umgesetzt (Bento-Projektion produktiv, App 1.4.4 in #323 `be3512f5`, atomarer Rollback #322 `e0ab6d03`, #324 `e69b1eff`, finaler Checkpoint `93c5cccf56c69cf0`, App 1.4.5 ohne Framework-/Tool-Diff) | M3P, Rollenreferenz, QA, Läufe `52124558942`, `52155658131` | CI-Vollmatrix #323/#322/#324 grün | Persönliche Abnahme R13–R16 und Consumer-`main`-Nachläufe | P3 | M4–M7 (`1.5.0`) nach `1.4.5`-PR; R13–R16 offen | IMPLEMENTED_UNQUALIFIED |
| A-37 | Vorbedingung | VIS-/UX-Arbeiten, die M3.4-Anforderungen bereits erfüllen | Erfüllt: Schnellerfassung als Referenz (A-15), Kopfkachel (A-12, D32 128). Kein weiteres M3.4-Paket ist dadurch erledigt | Abschnitt 4.2 | – | – | – | – | NOT_APPLICABLE (kein weiteres Paket abgedeckt) |

### 4.2a Windows-Fokusbefund und Korrektur (20.12.2026)

Die Windows-Vollprüfung beider PRs scheiterte in `test_eingabe3333` (Zeile 653, `ask_template_fields` bei begrenzter Höhe, 12 Felder). Gemessen auf macOS (nicht nur vermutet):

- **Produktfehler:** Tk meldet `FocusIn` auch an die Container des fokussierten Felds. Die Fokusverfolgung reagierte darauf und scrollte zu einem Container (Versatz bis 19 %). Die feste Aktivierung nach 200 ms verdeckte das nur, solange keine solchen Ereignisse eintrafen.
- **Testfehler:** `focus_force()` auf einem Fenster ohne nativen Fokus setzte den Fokus nicht, wie ihn Tab setzt; die feste Wartezeit von 400 ms ersetzte keine Bedingung.
- **Plattformabhängig:** Zustellung von `FocusIn` und `Map` zeitlich verschieden.

Korrektur (PR #270, 5530fb4d, PR #271 aae57106): Nur das tatsächlich fokussierte Feld löst den Bildlauf aus (`focus -lastfor`); Aktivierung folgt dem angeordneten Bildlaufbereich statt einer Uhr; Tab und Umschalt+Tab (`<<NextWindow>>`, `<<PrevWindow>>`) setzen Fokus und Bildlauf selbst; das erste Feld zeigt den Formularkopf; ein verfehlter Rest am Ende wird nachgezogen. Der Test geht vorwärts und rückwärts durch alle zwölf Felder und prüft die Sichtbarkeit je Schritt (Rot-Grün: auf dem vorherigen Gerüst bleibt der Fokus stehen). Offen: Neulauf auf Windows.

### 4.3 Symbolsystem

| ID | Quelle | Soll | Ist | Nachweis | Rest | Zustand |
|---|---|---|---|---|---|---|
| A-40 | D116 / SYM-01 | Standardsymbol je gewöhnlichem Objekttyp | Umgesetzt in PR #271 (`standard_symbols.py`, System V1.141.2); Anzeigeortmatrix in Abschnitt 5 | `test_symbol_policy`, `test_sidebar_teil04` (Rot-Grün), Kontrastmessung | native Vollprüfung, Windows-DPI, persönliche Abnahme | IMPLEMENTED_UNQUALIFIED |
| A-41 | E03, `symbol_library.py` | Symbolbibliothek (eigene Symbole, Import PNG/SVG, Pixeldokument 16 × 16) | Vorhanden, Format `glide-symbol-library` Version 1 | Bibliothekssuiten der Gesamtprüfung | – | COMPLETE |
| A-42 | `page_icon_dialog`, `page_icon_image` | Individuelles Icon je Liste und Ordner im Feld `icon` | Vorhanden | `app.pyw` `page_icon_*` | – | COMPLETE |
| A-43 | `ICONS`, `symbol_policy.py` | Systemglyphen und Aktionssymbole | Vorhanden (über 80 Schlüssel, u. a. `folder`, `list`, `board`, `table`, `drawing`, `gallery`, `pages`) | `app.pyw` `ICONS` | Systemrollen sind nicht automatisch Objekttypsymbole | COMPLETE |

### 4.4 Plattformnachweise und Freigaben

| ID | Gegenstand | Ist | Zustand |
|---|---|---|---|
| A-20 | Persönliche Abnahme macOS und Windows, Windows-DPI 100/125/150/200 %, Screenreader (VoiceOver, NVDA, Orca) | Offen, Inhaber. Wird durch keine simulierte Prüfung ersetzt. Die automatischen NVDA-/Orca-Jobs sind auf Main übersprungen. Die Inhaberabnahme vom 19.12.2026 war macOS und visuell. | BLOCKED (nur der Inhaber kann es schließen) |
| A-21 | Native Vollprüfung macOS | Grün, übertragbar auf Main wegen identischem Tree (Abschnitt 1) | COMPLETE |
| A-22 | `kompakt_verlorenes_loslassen` | Im Hintergrundmodus rot, im Vordergrund grün, auch auf altem Main. Umgebungseffekt (Fokus), kein Produktfehler. Die 72 Arbeitsmodi-Fälle sind im Vordergrund grün | COMPLETE (mit Hinweis) |
| A-23 | CodeQL (I12) | Auf Main `success` | COMPLETE |

### 4.5 Zusammenfassung

| Zustand | Anzahl | IDs |
|---|---|---|
| COMPLETE | 25 | A-01 bis A-07, A-12 bis A-16, A-21 bis A-23, A-41 bis A-43, A-50 bis A-53, A-55, A-57, A-60 (mit den genannten Hinweisen) |
| IMPLEMENTED_UNQUALIFIED | 9 | A-30 bis A-36, A-40, A-56 |
| PARTIAL | 7 | A-09 bis A-11, A-17, A-58, A-59, A-61 |
| MISSING | 0 | – |
| DEFERRED_APPROVED | 2 | A-08, A-54 |
| BLOCKED | 1 | A-20 |
| NOT_APPLICABLE | 1 | A-37 |

Für A-36 gilt der [Entwicklungsplan](Glide_Entwicklungsplan.md) mit M3.4.5 in 1.4.4 (PR #323 `be3512f5`, PR #322 `e0ab6d03`); A-36 steht damit auf `IMPLEMENTED_UNQUALIFIED` (R13–R16 bleiben offen). Die frühere Bündelung mit 1.4.3 bleibt als historischer Vorschlag erhalten.

Die frühere Fassung dieses Berichts führte A-09 und A-17 als PARTIAL und zählte A-31 als MISSING; A-31 ist jetzt bearbeitet. A-09 bleibt PARTIAL, bis die Glide-seitigen Teile geschlossen sind (A-61), ohne die Host-Aufträge E07A und E07B als erledigt auszugeben.

## 5. D116 – Standardsymbolsystem: Bestand, Typ-/ID-Matrix, Plan

**Bestand (aus dem Quellcode):** Fünf Seitenarten (`LIST_KINDS`: Aufgaben, Notiz, Zeichnung, Seite, Galerie), drei Ordnerarten (`FOLDER_KINDS`: standard, library, journal) und das Feld `icon` (Pixeldokument 16 × 16) an Liste und Ordner. `page_icon_image` rendert es. Ohne `icon` entsteht in der Seitenleiste kein Typsymbol. Ein Pfad (`app.pyw` um Zeile 8591) wählt je `list_kind` bereits `pages` oder `description` aus `ICONS`. Eine einheitliche Standardzuweisung, die Navigation, Übersichten und Suche gleich versorgt, gibt es nicht.

**Umsetzungsstand (PR #271, System V1.141.2):** Die Typmatrix SYM-T01 bis T10 ist umgesetzt. Quelle der Art sind `list_kind` und `folder_kind`; nichts wird gespeichert. Seitenleiste und Angeheftet zeigen Bildsymbole, Schnellsuche, Startkachel und Übersicht Textzeichen (neu: Buch ◫, Notizbuch ▧, Filter ▽). Vorlage nutzt das bestehende Zeichen ▤. Seitenkopf zeigt weiter nur das eigene Symbol. Ein neutrales Bild bzw. Zeichen ist der Rückfall. Offen: native und persönliche Abnahme (Kontrast in der gewählten Zeile).

**Rollen, die getrennt bleiben (D116):** Systemglyphen und Aktionen (`ICONS`), Status, Markenlogos, Fachgrafiken, individuelle Objekticons.

**Typ-/ID-Matrix (bestätigt durch den Auftrag vom 20.12.2026: zehn Objektarten; umgesetzt, aber noch nicht vollständig qualifiziert):**

| ID | Objekttyp | Persistente Kennung | Heute | Vorschlag Standardsymbol (bestehender `ICONS`-Schlüssel) | Anzeigeorte |
|---|---|---|---|---|---|
| SYM-T01 | Aufgabenliste | `list_kind = tasks` | nur individuelles Icon | `list` | Seitenleiste, Übersichten, Suche, Angeheftet (Seitenkopf bewusst ausgenommen) |
| SYM-T02 | Notiz | `list_kind = note` | nur individuelles Icon, in einem Pfad `description` | `description` | wie SYM-T01 |
| SYM-T03 | Zeichnung | `list_kind = drawing` | nur individuelles Icon | `drawing` | wie SYM-T01 |
| SYM-T04 | Seite | `list_kind = page` | in einem Pfad `pages` | `pages` | wie SYM-T01 |
| SYM-T05 | Galerie | `list_kind = gallery` | nur individuelles Icon | `gallery` | wie SYM-T01 |
| SYM-T06 | Ordner | `folder_kind = standard` | nur individuelles Icon | `folder` | Seitenleiste, Übersichten, Suche |
| SYM-T07 | Buch (Bibliothek) | `folder_kind = library` | nur individuelles Icon | neues Symbol nötig (kein passender Schlüssel) | wie SYM-T06 |
| SYM-T08 | Notizbuch | `folder_kind = journal` | nur individuelles Icon | neues Symbol nötig | wie SYM-T06 |
| SYM-T09 | Gespeicherter Filter | `SavedFilters` | offen zu klären | zu entscheiden | Seitenleiste, Suche |
| SYM-T10 | Vorlage | Vorlagenkatalog | `templates` als Systemglyphe | zu entscheiden, ob Objekttyp | Vorlagenauswahl |

**Anzeigeortmatrix (umgesetzt, Stand PR #271).** B = Bildsymbol (16 px, DPI-skaliert, `muted`; in gewählter Zeile `selection_text`), T = Textzeichen der Art, A = ausgenommen (nur individuelles Symbol, genehmigt), E = nur individuelles Symbol (Standard fehlt), – = nicht anwendbar.

| Art | Seitenleiste | Angeheftet (Leiste, Schiene) | Schnellauswahl und globale Suche | Übersicht, Kachel | Objektkopf | Filterliste | Vorlagenauswahl |
|---|---|---|---|---|---|---|---|
| Aufgabenliste, Notiz, Zeichnung, Seite, Galerie | B | B | T | T | A | – | – |
| Ordner, Buch, Notizbuch | B | B | T | T | A | – | – |
| Gespeicherter Filter | – (kein Baumeintrag) | T (Kachel „Angeheftete Filter“) | T | T | – | T | – |
| Vorlage | – | – | – | – | – | – | T (bestehendes Zeichen ▤) |

**Genehmigte Ausnahme (Inhaberentscheidung 20.12.2026, D116/D71):** Der Objektkopf zeigt weiterhin ausschließlich individuell zugewiesene Symbole. Ein Standardsymbol dort ist nicht erforderlich, die feste Textachse nach D71 und die Titelausrichtung bleiben unverändert. Der Objektkopf ist damit ein bewusst ausgenommener Anzeigeort (Spalte „Objektkopf“ = A), keine unvollständige Umsetzung. Verbindlich festgehalten in: Anzeigeortmatrix (hier), Standardsymbolmatrix (SYM-T01 bis T10, Anzeigeorte), A-40, Abnahmekriterien SYM-01 (Abschnitt 10) und `docs/20_FUNKTIONEN.md`, `docs/ARBEITSRICHTUNG.md` (D116).

Offene Lücken, nicht verdeckt: die Bibliotheksübersicht zeigt Bilder nur bei individuellem Symbol (zur Entscheidung unten); Filter und Vorlagen haben bewusst kein Bildsymbol und keine persistente Icon-Zuweisung.

**Kontrast (gemessen, `contrast_ratio`, alle Designs und Kontrastdesigns).** Ruhezeile `muted`/`card` 5,1 bis 12,0; überfahren `muted`/`hover` 4,1 bis 8,9 (jeweils ≥ 3:1, WCAG 1.4.11). Gewählte Zeile: `muted` auf `selection` erreichte nur 1,0 bis 2,2 und wurde deshalb durch `selection_text` ersetzt (3,1 bis 9,1). Die Seitenleiste nutzt dafür die Zustandsangabe des Baums (`-image {normal selected gewählt}`), Angeheftet und Schiene wählen die Farbe nach dem aktiven Zustand. Der Test prüft die **produktiven** Farben (nach `legible_text_roles`) in allen 10 Designs mit allen 8 Akzentfarben (80 Kombinationen): Auswahl mindestens 4,51:1, Ruhe mindestens 4,96:1, überfahren mindestens 3,57:1 (`glass_dark`). Die Rohwerte der Themenwörterbücher in der HTML-Übersicht (Dark gewählt 3,07) sind niedriger als die produktive Darstellung, weil die Lesbarkeitsrollen die Auswahlfarbe nachziehen.

Aufgaben (Punkte) und Labels gelten ausdrücklich nicht als „Objekt mit Symbol“, weil sie Zustandsanzeigen (`task_open`, `check`) und Farben tragen. Das ist eine Annahme zur Bestätigung durch den Inhaber, die D116 nicht ausschließt.

**Implementierungs- und Abnahmeplan (Auftrag SYM-01):**

1. Matrix mit dem Inhaber festlegen (Zeilen bestätigen, SYM-T07/T08 mit neuen Symbolen, SYM-T09/T10 entscheiden). Kein Code.
2. Neues Modul `standard_symbols.py` (Host, ohne Tk): Zuordnung Typkennung → Symbolschlüssel im bestehenden Registry-Vertrag der Shell (`symbols.py`, `SymbolRegistry`). Fehlende Ressource führt zum festen Rückfall „kein Symbol“, nie zu einem Fehler. Eine ListApp-Methode kommt nicht hinzu (WA-50-Budget).
3. Ein Auflösungsweg `effective_symbol(holder)`: individuelles `icon` hat Vorrang, sonst Standardsymbol, sonst keines. Alle Anzeigeorte (Seitenleiste, Übersichten, Suche, Angeheftet, Seitenkopf) rufen ihn auf, damit sie nicht auseinanderlaufen.
4. Keine Datenänderung: Das Feld `icon` und das Aufgabenformat 27 bleiben. Das Standardsymbol wird berechnet und nicht gespeichert. Sicherungen und Altdaten bleiben lesbar.
5. Abnahme je Typ und Anzeigeort: Standard, individuelle Übersteuerung, Rückfall nach Entfernen des individuellen Icons, DE/EN, hell/dunkel, Kontrast, DPI 100/150/200 %, linke Textachse nach D115, Tastatur, Screenreader-Name. Rot-Grün-Beleg je Anzeigeort, Pixelvergleich der unveränderten Fälle mit individuellem Icon.
6. Version: eigener Nutzen sichtbar, deshalb Patch 1.4.x oder 1.5.0 nach Entscheidung (Abschnitt 8).

## 6. Framework-Checkpoint und Wiederherstellung

Erzeugt mit `scripts/pflege/framework_checkpoint.py <Ziel> --commit 5fcdf129662565456712dff9ac352691109858cc` und danach mit `--pruefen` verifiziert.

| Prüfpunkt | Ergebnis |
|---|---|
| Commit- und Tree-Bindung | `source_commit = 5fcdf129…`, Tree `086c60b2…`, `source_byte_contract = git-blobs`, `source_has_local_changes = false` (Hash der leeren Abweichung `e3b0c442…`) |
| Versionen | Shell 0.22.1, Bento 0.11.0 (Mindest-Shell 0.19.1), System 1.141.0, App 1.4.0, Shell-Kompatibilität seit 0.6.2 |
| Dateien und Hashes | 75 Dateien mit Pfad, Größe, SHA-256, Manifestordnung `posix-path-codepoint`, Format 2 |
| Snapshot-Kennung | `3508f1c50dd6014b777d5ff1809723101a928115f7bcf00626a3f4c957c7dce9` |
| Ressourcen und Lizenz | Lizenztext und Verträge sind Teil des Manifests; keine Nutzerdaten, Sicherungen, Berichte oder Referenzbilder |
| Reproduzierbarkeit | Gleicher Befehl auf demselben Commit erzeugt dieselbe Kennung (Git-Blob-Bytes, keine Zeitabhängigkeit außer `created`) |
| Rückkehr | Der Checkpoint ist nur Ausgabe. Das Repository bleibt unverändert. Rückkehrpunkte: Main `5fcdf129`; Sicherungsbranch `origin/backup/main-vor-m3-2026-12-19` (`4f7a3793`, Stand vor M3); Branch `claude/glide-m3-design-system-pilot` (`889cbf9a`) |
| Historische Provenienz | Frühere Checkpoints (`bc03bb04…`, `d10a9200…`) bleiben in QA-Bericht und G6-Matrix erhalten, der M2-Pin bleibt `d10a9200…` |
| Consumer-Pins | STEPS und Chess & Chains **unverändert** |

Kopie der Manifestdatei: [Checkpoints/Glide_Framework_Checkpoint_1.4.0.json](Checkpoints/Glide_Framework_Checkpoint_1.4.0.json). Der vollständige Ordner mit den Framework-Quellen liegt außerhalb des Repositories und ist mit dem genannten Befehl jederzeit bytegleich neu erzeugbar.

### 6.1 Reproduzierbarkeit und Wiederherstellung (20.12.2026, isolierte Umgebung)

Der Checkpoint `3508f1c50dd6014b…` bleibt der historische Wiederherstellungspunkt für Glide 1.4.0. Auf Inhaberauftrag vom 25.12.2026 entstand zusätzlich der Zwischen-Checkpoint `c4f322ae` aus v1.4.1 ([G6 Abschnitt 12](Glide_G6_Integrationsmatrix_und_Plan.md#12-restmatrix-g66)). Nachweis in einem Wegwerf-Ordner außerhalb des Repositorys, ohne neue Klone:

- **Erneute Erzeugung** aus dem Commit `5fcdf129…` (`framework_checkpoint.py --commit`): dieselbe Kennung `3508f1c50dd6014b`, alle 75 Dateien byte-gleich zum gespeicherten Checkpoint (`diff -r`). Einziger Unterschied ist der Zeitstempel `created`, der nicht in die Kennung eingeht. `--pruefen`: „unverändert“.
- **Wiederherstellung als Framework-Quelle:** Die Quelldateien des Checkpoints wurden in ein isoliertes Folgeprojekt kopiert. `glide_shell` und `glide_bento` ließen sich importieren (Shell 0.22.1, Bento 0.11.0). 70 Quelldateien stimmen byte-gleich mit den Git-Blobs des Commits überein; drei erzeugte Dateien (Lizenztext und zwei Manifeste) stehen nicht als Blob im Commit und sind durch die Manifestprüfung abgedeckt.
- **Abgrenzung der Artefaktarten:** *Framework-Checkpoint* (nur `glide_shell`, `glide_bento`, Verträge, Werkzeuge, Lizenz; keine Nutzerdaten) · *vollständiger Anwendungsquellstand* (Git-Commit des Repositorys) · *installierbare Pakete* (macOS-App, DMG, Windows-Paket; Abschnitt 8, A-59) · *Nutzerdatensicherung* (Aufgabensicherung und App-Sicherung des Anwenders, Format 27). Ein Framework-Checkpoint ersetzt keines der drei anderen.
- Ein **neuer finaler Foundation-Checkpoint** (`93c5cccf56c69cf0a5bd62692c0d57c1dd23e16766f86de4f9da68c1bfa50503`, Blob `0a1c71215be248d27024b180f40720ab6165bcbf`) liegt aus dem konsolidierten Main-Stand `e0ab6d03654093aa9934b214d33f8500b9125f95` (App `1.4.4`, System `V1.141.43`, Shell `0.24.1`, Bento `0.12.0`, inkl. PR #322 Rollback-Fix) vor ([Checkpoints/Glide_Framework_Checkpoint_1.4.4_foundation_e0ab6d03.json](Checkpoints/Glide_Framework_Checkpoint_1.4.4_foundation_e0ab6d03.json)); beide Etappe-B-PRs sind inzwischen auf `main` integriert (Chess & Chains #110 `5f278e33`, STEPS #346 `85263c8d`), während Consumer-`main`-Nachläufe (`STEPS 52160650516`, `Chess 52161970697`) separat qualifiziert werden. App `1.4.5` (`V1.141.44`) ändert keine Framework- oder Werkzeugbytes gegen `e0ab6d03`.

## 7. Native Qualifizierung

| Nachweis | Stand | Übernahme möglich? |
|---|---|---|
| Linux Grundstufe, Linux Vollprüfung (Xvfb, Tk 9.1) | grün auf Main | direkt |
| Windows Vollprüfung (x64, Tk 9.1), Bootstrap, Windows-Paket | grün auf Main | direkt |
| macOS-Paket arm64 | `success` auf Main | direkt |
| macOS native Vollprüfung | grün auf `6a34c633` | ja: Tree-gleich mit Main, gleiche Runtime (CPython 3.14.11, Tk 9.1.0 Aqua), gleiche Plattform |
| AT-SPI/Orca, NVDA, UI-Diagnose Windows | übersprungen | nein; ersetzt keine persönliche Screenreader-Abnahme |
| Windows-DPI und Screenreader, persönliche macOS-/Windows-Abnahme | offen | Inhaber (A-20) |
| Windows-Installer `.exe`, portables Paket als Release-Artefakt | nur über `release.yml`; für 1.4.0 nicht gebaut | bewusst: keine automatische Veröffentlichung |

## 8. Release-Readiness (ohne Veröffentlichung)

| Bereich | Stand |
|---|---|
| Python-Lieferstand (`07_Python-Versionen`) | byteidentisch, `Glide-Aufgaben-und-Listen_v1.4.0.pyw` |
| macOS-Paket | CI-Paket grün auf Main; lokale Paketprüfung `pruefe_macho.py` Teil der Pflichtmatrix |
| Windows-Installer und portable Pakete | Paketjob grün; Installer entsteht erst im Release-Workflow |
| Agenten-Skill | Manifest mit Prüfsummen aktuell (Grundstufe) |
| Showcase, Vorlagen, Lokalisierungen | Teil der Grundstufe (Schlüsselparität DE/EN, Vorlagenpakete) grün |
| Lizenzen | Lizenzmanifest und Prüfungen grün; G6.5 zurückgestellt |
| Release-Notes | Eintrag 1.4.0 (DE/EN), je höchstens 140 Zeichen |
| Dokumentation | `standpruefung.py` und Dokumentationsworkflow grün |
| Paketmanager-Vorbereitung | `packaging/winget` hat nur ein Manifest für 1.0.2, `packaging/homebrew/Casks/glide.rb` ist vorhanden. Für 1.4.0 kein aktualisiertes Manifest, weil es keine Veröffentlichung gibt. Kein Hinweis auf einen Fehler, aber auch keine Bereitschaft. |
| Veröffentlichungsstatus | **Nicht veröffentlicht.** 1.4.0 ist ein Entwicklungskandidat. Kein Tag, kein GitHub-Release. |

## 9. Roadmap 1.4.x und Grenze zu 1.5

Zuordnung nach tatsächlichem Umfang. Die App-Version wird nicht nach jedem Schnitt erhöht; ein Patch bündelt abgenommene Pakete.

| Version | Inhalt | Begründung |
|---|---|---|
| 1.4.0 (Main) | M0 bis M3.3, VIS-01 bis VIS-05, Checkpoint | Entwicklungskandidat, unveröffentlicht |
| 1.4.1 | M3.4.1 (fünf migrierte Formulardialoge, `form_dialog.py`), M3.4.2 (Verwaltungs-, Austausch-, Informationsdialoge) | Sichtbarer Nutzen: erreichbare Aktionen und umbrechende Titel in kleinen Fenstern. Bündelt zwei Pakete derselben Art. |
| 1.4.2 | M3.4.2b (komplexe Masken), M3.4.3 (gemeinsame Komponenten) | Höchste Reichweite, daher getrennt und erst nach abgenommenem 1.4.1 |
| 1.4.3 / 1.4.4 (Main, #323 `be3512f5`, #322 `e0ab6d03`) | M3.4.4 (Hauptansichten) und M3.4.5 (Abschlussqualifizierung, Bento-Projektion, atomarer Rollback) gebündelt in 1.4.4 | Geschlossener Foundation-Stand; R13–R16 bleiben offen |
| 1.4.x (optional) | SYM-01/D116 (Standardsymbole) | Nutzersichtbare Funktion ohne Formatänderung; nach Matrixfreigabe und Gestaltungsvertrag M3.4.3 |
| 1.5.0 | M4 (Arbeitsabläufe je Arbeitsbereich), M5 (Performance), M6 (Datenintegrität), M7 (Freeze, Freigabe) | Eigene Meilensteine des Inhaberauftrags. Voraussetzung: M3.4.5 abgeschlossen. Grenze: Kein M4 bis M7 in 1.4.x. |

Die Zuordnung ist ein Vorschlag. Ob und wann 1.4.x veröffentlicht wird, entscheidet der Inhaber.

## 10. Abnahmekriterien der noch fehlenden produktiven Pakete

| Paket | Abnahme |
|---|---|
| M3.4.1 (Rest, A-31) | Je Dialog Messung (natürliche Größe, begrenzte Höhe, langer Titel, EN/DE, hell/dunkel) vor Änderung. Nur belegte Defekte oder Rollenabweichungen. Rot-Grün-Beleg, Pixelgleichheit der unveränderten Fälle. |
| M3.4.2 (A-32) | Drei Teilpakete (Verwaltung, Austausch, Information), je ein PR. Import-/Export-Abläufe unverändert grün. Tabellenbreiten (`computed_widths`) ausgenommen. |
| M3.4.2b (A-33) | Einzeln je Maske. `item_form_dialog` mit eigenem Bildlauf nur mit Rückfallweg. Zeichen- und Pixelwerkstatt ausgenommen. |
| M3.4.3 (A-34) | Erst nach abgenommenem A-30/A-32. Standardwerte der Hilfen und Entfernen der Aufruferparameter in einem Paket. Bento `DEFAULT_TOKENS` unverändert. Vorab-Lauf aller Dialogserien. |
| M3.4.4 (A-35) | Messkampagne je Ansicht. Nur belegte Inkonsistenzen. D112/D113-Regression. Zeilenhöhenverträge (`row.task`, `row.compact`) unverändert. |
| M3.4.5 (A-36) | Tote Parameter entfernt, Rollenreferenz „genutzt von“, Entscheidung zur Host-Übernahme der Projektion, vollständige Plattformqualifizierung. Release nur auf Freigabe. |
| SYM-01 (A-40) | Abschnitt 5, Punkt 5. Der Objektkopf ist als Anzeigeort genehmigt ausgenommen (nur individuelle Symbole, D71-Textachse); die Abnahme prüft dort nur, dass individuelle Symbole unverändert erscheinen. Persönliche Abnahme auf dem zusammengeführten Main-Stand, nicht erfolgt. |

Für alle gilt: volle Grundstufe vor jedem Push, WA-50/T322 nur absenken, Lieferparität, DE/EN, hell/dunkel, Tastatur, native Fenstergeometrie, unveränderte Datenintegrität.

### 10.1 M3.4.2 – Vorbereitung der Messkampagne (kein Produktcode)

Reihenfolge nach dem Formularvertrag (`form_dialog.py`, Fokusvertrag nach 4.2a): Erst Messung je Dialog, dann nur belegte Mängel ändern; keine Umstellung auf dem Gerüst, solange der Windows-Neulauf von PR #270 aussteht. Kandidaten aus dem Quellcode (die endgültige Zählung gegen die 26 Dialoge des Plans erfolgt in der Messung):

| Teilpaket | Dialoge (Funktionen) |
|---|---|
| Verwaltung | `show_data_folder_dialog`, `show_storage_status`, `open_label_manager`, `show_usage_locations_dialog`, `show_home_tiles_dialog`, `open_reminders`, `show_backup_catalog`, `show_backup_compare_dialog`, `show_busy_calendar_dialog`, `show_day_relief`, `show_actions_dialog`, `ask_app_backup_sections`, `show_list_under_folder_dialog` |
| Austausch | `show_exchange_export_dialog`, `show_exchange_import_dialog`, `show_exchange_patch_dialog`, `show_csv_import_dialog`, `show_ics_import_dialog`, `show_calendar_export_dialog`, `show_print_dialog`, `open_print_html` |
| Information | `show_manual_dialog`, `show_shortcuts_dialog`, `show_history_dialog`, `show_release_notes_dialog`, `show_about_dialog`, `show_component_gallery` |

Messprotokoll je Dialog (Werkzeug: die Messskripte `dlg_probe*.py` des Pakets M3.4.1, synthetische Daten, isolierter `GLIDE_DATA_DIR`): natürliche Größe, begrenzte Höhe (36 % Bildschirmhöhe), überlanger Titel, DE und EN, hell und dunkel; erreichbare Aktionen, abgeschnittene Beschriftungen, eigener Bildlauf, Tab- und Umschalt+Tab-Reihenfolge samt Sichtbarkeit; Pixelvergleich des Normalfalls vor und nach der Änderung. Ausgenommen bleiben Tabellenbreiten (`computed_widths`); Import- und Exportabläufe der Suiten bleiben unverändert grün. Ein Dialog ohne belegten Mangel bleibt unverändert und wird mit Messwerten dokumentiert. Je Teilpaket ein PR.

## 11. Offene Entscheidungen des Inhabers

1. Review und Merge des Draft-PR für M3.4.1 (Branch `claude/glide-m34-formulardialoge`).
2. Bestätigung der D116-Typ-Matrix (Abschnitt 5), insbesondere SYM-T07 bis SYM-T10.
3. Persönliche Abnahmen A-20 (macOS, Windows, DPI, Screenreader).
4. Native Abnahme der Etappe A (`c4f322ae`) in STEPS und Chess & Chains; beide Übernahmen sind seit dem 25.12.2026 in `main`.
5. Roadmap 1.4.x/1.5 (Abschnitt 9).
