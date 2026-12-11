# Glide – Phase III, Integrationsregister

**Framework-Konsolidierung vom 07.12.2026:** PR #219 ist über Merge-Commit `0510be52` in Main. Die Übernahme der neuen Framework-Korrekturen aus #220, die verifizierten Originale und der Produktionskandidat stehen im [Konsolidierungsbericht](../01_Repository/Glide/tests/qa-1.3.0/phase-iii-framework-konsolidierung-2026-12-07/stand.md).

### Produktionsrunde vom 6. Dezember 2026

Die neue [Arbeitsübergabe mit Commits, Prüfungen und offenen Punkten](../01_Repository/Glide/tests/qa-1.3.0/phase-iii-produktionsrunde-2026-12-06/uebergabe.md) enthält die neun lokalen Kandidaten, die Rot-/Grün-Proben für PR #219 und die vorbereitete GitHub-Ruleset-Konfiguration.


Stand 06.12.2026 · technischer Arbeits- und Sicherungsstand. Die Aufgabenführung bleibt im [Entwicklungsplan](Glide_Entwicklungsplan.md), der Paketstatus im [Phase-III-Register](Glide_Phase3_Register.md), der Einstieg in der [Übergabe](Glide_Uebergabe.md). Prüfstände und offene menschliche Abnahmen stehen im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md) und in der [manuellen Prüfliste](Glide_Manuelle_Pruefung.md). Der Master-Auftrag vom 27.11.2026 ist historisch.

Statusfolge: Analyse abgeschlossen → Prototyp vorhanden → lokal implementiert → lokal geprüft → auf GitHub veröffentlicht → CI-verifiziert → in Main integriert → nativ geprüft → menschlich abgenommen → freigegeben und veröffentlicht. CI-Job, Prüfung am physischen Gerät und menschliche Abnahme werden separat ausgewiesen. „Gemeldet“ kennzeichnet Ergebnisse aus einem Auftrag oder Agentenbericht ohne eigenen Nachweis.

## Aktualisierung nach dem Merge von #216

**Aktiver Main** ist `2d848ba93ea83e411a70f0ff94cf898b522dcb1e`. #216 ist integriert. Der Merge-Commit hat denselben Git-Baum wie der geprüfte PR-Head. Grundstufe, Bootstrap, Linux- und Windows-Vollprüfung, Windows-Paket, macOS-Paket, Dokumentation und CodeQL bestanden auf dem tatsächlichen Main. [Main-Matrix](https://github.com/n05a-design/glide-to-do/actions/runs/47590383012) · [macOS-Paket](https://github.com/n05a-design/glide-to-do/actions/runs/47590383021)

**#217 bleibt Draft.** Der selektive KI-Prüfpatch wurde als `967e80239976e1b5ccd1242518a462e5d7e604cc` auf den neuen Main übertragen und als `pr217-lokal/ki-anzeige-auf-main.bundle` verifiziert. Der resultierende Git-Baum entspricht dem lokal geprüften Vorbereitungscommit. Die strenge lokale Grundstufe bestand beim zweiten Lauf mit kürzerer Prüfablage. Der Fremdcode-Abruf war lokal wegen eines TLS-Zertifikatfehlers nur ein Hinweis. Auf GitHub steht die neue Vollmatrix für den Prüfpatch aus.

**#218 ist neu als Draft auf GitHub**, Head `2595d736c5f97682a53e8609982e56a7ad51f291`. Der ursprüngliche Prototyp `a1918c48` ist einer der zwei PR-Commits. Die zwei Windows-Vollprüfungen endeten einmal grün und einmal rot. Die Ursache des roten Laufs und der Abgleich der Originalmessungen sind offen. [pull_request: success](https://github.com/n05a-design/glide-to-do/actions/runs/47603416087) · [push: failure](https://github.com/n05a-design/glide-to-do/actions/runs/47603411934). [PR #218](https://github.com/n05a-design/glide-to-do/pull/218)

**Weiterer Auftrag:** Originalexporte einsammeln, #217 auf dem neuen Main zur Owner-Entscheidung vorlegen und #218 unabhängig abgleichen. Die nachfolgenden Tabellen dokumentieren den vorherigen Stand und die Vorbereitung vor dem Merge von #216. P08 bleibt blockiert.

## GitHub und Empfehlung für #216

| Referenz | Exakter SHA | Verifizierter Stand |
| --- | --- | --- |
| `main` | `287a3a14afa7597015346e918cfd1b59cb761f92` | Grundstufe, Bootstrap, Linux und Dokumentation grün. Windows-Vollprüfung rot in `test_ki_arbeitsablauf` beim fehlenden Kontext-ZIP, Windows-Paket übersprungen. [Main-Lauf](https://github.com/n05a-design/glide-to-do/actions/runs/47504758416) |
| [#216](https://github.com/n05a-design/glide-to-do/pull/216) | `e5a363f691be52e996eb8798acd8e6aacce4a117` | Draft, sieben Commits, konfliktfrei, 0 Commits hinter Main. Grundstufe, Windows-Bootstrap, Linux- und Windows-Vollprüfung sowie Windows-Paket grün in [PR-Lauf](https://github.com/n05a-design/glide-to-do/actions/runs/47519653755) und [Push-Lauf](https://github.com/n05a-design/glide-to-do/actions/runs/47519650687). [Dokumentation](https://github.com/n05a-design/glide-to-do/actions/runs/47519653819), [CodeQL](https://github.com/n05a-design/glide-to-do/actions/runs/47519651077) und [nativer macOS-Paketlauf](https://github.com/n05a-design/glide-to-do/actions/runs/47586826089) grün. Optionale UI-/Screenreader-Diagnosen planmäßig übersprungen. |
| [#217](https://github.com/n05a-design/glide-to-do/pull/217) | `8992bbbfa401d92fb158dd923901a083505fd19d` | Draft, ein Commit, konfliktfrei. Grundstufe, Linux, Bootstrap, Dokumentation und CodeQL grün. Windows rot, Paket übersprungen. Das Jobprotokoll belegt die Fehlermeldung „Datei während des Paketexports verändert“ im bestehenden KI-Arbeitsablauf. [PR-Lauf](https://github.com/n05a-design/glide-to-do/actions/runs/47508331902) |
| [#214](https://github.com/n05a-design/glide-to-do/pull/214) | Head `2e83b10a75c7c481b8e1cb3c4bfa7d37fbfe5577`, Merge `b310520a9be5c6bd8a77f6af72e4678eeb317488` | In Main integriert. Nativer D112-Sicht- und Bediennachlauf gemäß manueller Prüfliste offen. |

**Technische Empfehlung:** #216 mit dem genannten Head zur Owner-Mergeentscheidung vorlegen. Vor dem Merge den Head und die Basis erneut vergleichen. Danach Vollprüfung und Paketprovenienz am tatsächlichen Main-Mergecommit prüfen. Der Paketnachweis schließt die technische Lücke für #216. Menschliche Abnahme, P08-Vollabnahme und Produktfreigabe sind eigene Schritte. P08 bleibt **BLOCKIERT**, PDF bleibt fail-close und M15 deaktiviert.

### macOS-Paketnachweis

Workflow-Dispatch im Paketmodus auf dem exakten #216-Head. Nativer ARM64-Bau mit eigener Tcl/Tk-9.1-Laufzeit, isolierter Start, Lizenzvertrag und DMG-/TAR-Inhaltsparität grün. 312 Quellpfade stimmen nach SHA-256 mit der Git-Revision überein, einschließlich durch `.gitattributes` definierter CRLF-Checkout-Dateien. Die Lizenzstufe stellt 25 Komponenten passend zur Baulaufzeit bereit. Die gezielten UI-Diagnosen und die native Vollabnahme waren im Paketmodus nicht ausgewählt. [Workflow und Rohartefakte](https://github.com/n05a-design/glide-to-do/actions/runs/47586826089)

| Artefakt | SHA-256 |
| --- | --- |
| `Glide-1.3.0-macos-arm64.dmg` | `8a16385a92f5549f18efe8654402bba8de4593803378671a97fdaf9433c495ae` |
| `Glide-1.3.0-macos-arm64.tar.gz` | `73c7a3ffa2a965403636cb8e3d2898ba848560edcdaadae1cb03a29ff2f88561` |

### Geltungsbereich der Anhangsintegrität

Der Dialog erfasst beim Ankreuzen den Inhalts-Hash und übergibt die Auswahl samt Hash an `build_package`. Der Export vergleicht den Hash mit den tatsächlich gestreamten Bytes und erhält bei Ablehnung eine vorhandene Zieldatei. Die öffentliche Funktion akzeptiert weiterhin Aufrufe mit reiner Dateikennung. Unter Windows genügt die Kennung bei in-place geänderten Bytes und zurückgesetzter mtime allein nicht für einen Integritätsnachweis. Die Quell- und Lieferkopien enthalten denselben produktiven Aufrufer im Exportdialog. Reine Dateikennungen wurden im Repository als direkte Testaufrufe gefunden. Eine Vertragsverschärfung für externe Aufrufer wäre ein separater Schnitt mit Kompatibilitätsprüfung.

## Integrationsinventar und Fehlbestandsregister

Die genannten Claude-Ordner sind in [Glide To Do → Kontext → Alle Dateien](https://claude.ai/epitaxy/project/chan_01Sp7DvnobyEqXyKhSvmsLwP?overviewTab=library) sichtbar. Der Pfad `/mnt/project-files` gehört zur Claude-Umgebung und ist auf dem macOS-Host nicht eingehängt. Fehlend bedeutet hier „Originaldatei für die OneDrive-Sicherung fehlt“. Wo keine Dateiliste vorliegt, sind die erforderlichen Dateitypen aufgeführt. Für jeden Export Ordnernamen beibehalten, vorhandene Originalprüfsummen abgleichen, Commit/Basis auflösen, Patch-ID und betroffene Dateien erfassen.

| Paket und Auftrag | Bericht / Patch / Bundle | Git-Bezug und betroffene Bereiche | Nachweise, Risiko und tatsächlicher Status |
| --- | --- | --- | --- |
| Windows-Kontextpaket | Originale in `windows-kontextpaket-fix-2026-12-05` exportieren. PR-Diff und Bundle separat unter `quellen/pr-216.*`, historisches P08-Protokoll in QA. | `287a3a14 → e5a363f6`. KI-Workspace, UI, DE/EN, Tests, Lieferkopie und Doku. | GitHub veröffentlicht, CI-verifiziert, nativ paketgeprüft, Owner-Merge offen. |
| D112/E07-Doku | `nachlauf-d112-e07-2026-12-05` auf Bericht, Patch und Bundle exportieren. D112-QA-Bestand vorhanden. | `5221e97` gemeldet. `26b1da69` aus #216 enthält den Doku-Nachlauf und verweist im Committext auf die zutreffenden K1-/P1/P2-Inhalte. | E07-/Q-Doku-Überschneidungen zuerst einzeln vergleichen. Original-Patch-ID von `5221e97` offen. |
| KI-Prüfnachlauf und QA-Nachtrag | `quellen/pr-217.*`, `pr217-lokal/ki-anzeige.{patch,bundle}`. `nachlauf-2026-12-05` auf Originale und QA-Nachtrag `a7c75e5` prüfen. | `287a3a14 → 8992bbbf`. Lokaler Teil `e5a363f6 → 8e8f28f12d463ac652b2a8439a822d5beacfb64c` betrifft zwei Dateien der T323-/T325-Anzeigeprüfung. | Lokaler Vorbereitungscommit geprüft. Nach #216-Merge auf neuen Main übertragen und Vollregression. |
| Merge-Tor | `quellen/merge-tor-2026-12-05/{BERICHT.md,merge-tor.patch,merge-tor.bundle,SHA256SUMS}` | `287a3a14 → b3343967f8c57beefcbe57c16a140d0f39774702`. Zwei Workflow-Dateien, Evaluator, Test. | Bundle, Patch-ID und drei Originalprüfsummen bestätigt. 10 lokale Tests grün. Push, echte P1–P4 sowie Ruleset-Freigaben offen. |
| Checkpoint-Werkzeug B | `quellen/checkpoint-plattformgleich.bundle` verifiziert. `checkpoint-werkzeug-2026-12-05` auf Bericht, Patch und Prüfsummen exportieren. | `287a3a14 → 699ca518639c95c04961f265e0cf766591c5668b`. Checkpoint-Werkzeug, drei Testdateien, Architektur, CHANGELOG. | Prototyp vorhanden. Python-Auswahl und Formatprüfung vor Freigabe überarbeiten. Konkurrenz zu Patch 0002. |
| Codebasis, WA-39, WA-50 | `codebasis-optimierung-2026-12-05/BERICHT.md`, Patches 0001–0003, WA-39-Pilot als Patch oder Bundle samt Protokollen exportieren. | Zielcommit offen. `prototyp/wa39-home-info-tiles` gemeldet. Cache, Checkpoint A, Methodenbudget, Startseiten-Presenter. | 11 Suiten für den Pilot und 56/56 Mutationsfälle für den Cache gemeldet. Keine lokale Übernahme. |
| Performance/Unit und Sharding | `performance-2026-12-05` vollständig exportieren. Benötigt Unit-Patch/Bundle, Messprotokoll und Shard-Inventar. | `a1918c4892230d0be72c0aee81aa49c62255dc98` gemeldet. AST, Bereitschaftssignal, Plattformjobs. | Lokales Prototyp-Ergebnis gemeldet. Cache-Gültigkeit, Race-Vertrag und Plattformkosten offen. |
| Zwischenauftrag, Heute-Zählung | `zwischenauftrag-2026-12-05` und [Zwischenbericht](https://claude.ai/code/artifact/de7c8196-ea97-4816-ad65-84f6ba58a99b) exportieren. Patches oder Bundles für `29d91030`, `0430b55b` suchen. | K1 und P1/P2; Überschneidung mit `26b1da69`. Produktoptimierung getrennt bewerten. | Doku-Teil in #216 belegt, Umsetzungs- und Messreste offen. |
| Codequalität | `codequalitaet-2026-12-05`: Bericht, Originalpatch/Bundle und Analyseartefakte exportieren. | `3d80123` gemeldet. Tests und Pflege, Shell-Fontprovider, Bento-Aktionsknopf. | Analyse gemeldet. Produktkorrekturen benötigen Produktionsfreigabe. |
| Testabdeckung | `testabdeckung-2026-12-05`: Bericht, 65 Tests als Originalpatch/Bundle und Rohprotokolle exportieren. | Basis `287a3a14`, Zielcommit offen. Persistenz, Sperren, Restore, Undo/Redo, Austausch, Import, Export. | 1.593 bestanden und zwei erwartete Fehlschläge gemeldet. Windows-Fälle mit #216 abgleichen, Datenfehler in H01 separat beheben. |
| Handbuch | `handbuch-2026-12-05`: Bericht, Doku-Patch/Bundle und Sitzungsnachweis exportieren. | `4fcc1dc` gemeldet, 15 Dateien DE/EN. Kontaktfläche zu `5221e97`, #216 und D112. | Nur fehlende Inhalte nach Dateivergleich übernehmen. |
| Barrierefreiheit und DPI | `barrierefreiheit-2026-12-05`: Originalbericht, Fälle A3/A6, Belegbilder und ggf. Patch exportieren. | Kein verifizierter Commit. Shell-Steuerelemente, Tokens, DPI, Dokumentation. | 15 Befunde, fünf P1 gemeldet. Fokusvertrag, Kontrast, D32 und Sichtprüfung brauchen Owner-Entscheidungen. |
| Ecosystem-Transfer | `uebernahme-folgeprojekte-2026-12-05`: Bericht, Probe-Checkpoint/Manifeste, Prüfsummen, Rohprotokolle exportieren. | Historische Revision `e9508757` für tatsächlich adoptierten Stand; Probe-Commit noch zu klären. `glide-phase3` auf weitere Originale sichten. | Proben 40/40 STEPS sowie 33/33 und 139/139 Chess & Chains gemeldet. Erst nach geprüfter Glide-Basis, danach je Folgeprojekt eigener Auftrag. |
| Geschützte lokale Stände | `quellen/owner-arbeitsstand-c170a4c3.patch`, `quellen/onedrive-arbeitsstand-4398529c.patch`, `quellen/alte-arbeitsstaende/`, Stash-/Worktree-Inventar, bestehende QA-SHA-Listen. | Owner `c170a4c3`, 13 Dateidiffs. OneDrive `4398529c` auf Basis `8359e44a`, zusätzlich geänderte Übergabe. Alte Windows-Worktree-Einträge auf diesem Host nicht erreichbar. | Arbeitsstände gesichert, aus älteren Änderungen nur fachlich fehlende Inhalte nach Drei-Wege-Abgleich übernehmen. |

## Konflikte, Prüfvorbereitung und Owner-Entscheidungen

| Schnitt | Entscheidung und Voraussetzungen |
| --- | --- |
| #216 und #217 | Sieben gemeinsame Pfade. Die Fehlerdiagnose im KI-Arbeitsablauf ist in #216 bereits vorhanden. #216 besitzt eine positive Hash-Exportprobe und die deterministische Negativprobe bei gleicher Kennung. Den überholten ctime-Gleichheitstest auslassen. Nur Umbruchfrist und Auslassungsregel samt Gegenproben lokal vorbereitet. Auf `8e8f28f1` 42 KI-Workspace-Units, T324 6/6, T325 und KI-Arbeitsablauf unter Darwin/Tk 9.0 mit synthetischen Daten grün. Windows/Linux und Vollregression auf tatsächlichem Main nach #216 offen. |
| Merge-Tor | Sechs Pflichtjobs auf demselben PR-Testmerge, `always()`, dedizierter Paketmodus für wiederverwendbaren macOS-Workflow. PR-Trigger ohne Pfadfilter. Bei Push ist das separate macOS-Paket im Aggregat ausdrücklich ausgenommen, die bestehenden Release-Aufrufe bleiben. Der Prototyp verbindet sich konfliktfrei mit #216. Lokale P1–P4-Logik grün. Für echte GitHub-Proben nach Push-Freigabe isolierte Branches verwenden, alle Prüfläufe am exakten Testcommit protokollieren und P2–P4 niemals mergen. |
| Ruleset | Aktives Ruleset `basic` #27260514 meldet auf Main nur Copilot-Review, klassische Branch-Protection meldet keinen Schutz. Nach echten P1–P4: exakt `Merge-Tor (Vollmatrix)`, `Dokumentation, YAML und Stand` und `CodeQL` als Pflichtchecks festlegen. Aktualitätsanforderung und Ausnahmen explizit prüfen. Merge-Queue erst bei nachgewiesenen `merge_group`-Triggern für alle Checks. Bypass auf die genehmigten Rollen beschränken. Aktivierung ist eigener Owner-Schritt. |
| Cache, Tests, Plattformjobs | Gemeldete Baselines: `app.pyw` 1,3 → 0,05 s, Mutationen 129 → 61 s mit 56/56, serielle Units 33,8 → 26,3 s, vier Prozesse ca. 34 → 11 s. Kein belegter GitHub-Minuten-Vorteil. Linux und Windows würden bei erfolgreicher Grundstufe gleichzeitig arbeiten. Bei Linux-Fehler kann Windows zusätzliche Runnerzeit verbrauchen. Grundstufe, Units, Linux, Windows, Runner-Minuten, Wandzeit, RSS, ausgeführte und übersprungene Tests pro Plattform vor/nach jeweils am gleichen Stand messen. Druck-Tempoquotient 1,10 unverändert. |
| Checkpoint A/B | A bewahrt laut Auftrag Format 1 und historische Kennungen über kanonische Windows-Pfadordnung. B definiert POSIX-Codepunktreihenfolge und `manifest_order` in Format 2. Lokal bestätigt: 3 vorhandene Sortiertests grün. Ein synthetischer Checkpoint wird mit `version=999`, mit `version=1` samt Format-2-Reihenfolge und mit Format 2 ohne `manifest_order` fälschlich akzeptiert. Beide bestehenden Importproben bestehen im Pflichtmodus ausschließlich mit Python 3.13 als ausgewähltem Kandidaten. Unbekannte Formate und unzulässige Kombinationen rot absichern, bei Pflichtmodus nur 3.11 akzeptieren, historische Rotprobe beibehalten. Vor der Auswahl A/B mit Unicode, Case, alten Manifesten, Fehlerfällen und Folgeprojektkompatibilität abgleichen. |
| Produktionsrunde und Testabdeckung | Zuerst Sicherungsquellen-Deskriptor und ungültiges KI-Fälligkeitsdatum abgrenzen. Anschließend Shell-Fontprovider, Bento-Theme-Aktion und MPL-2.0-Anzeige. Die statische Qualitätssperre benötigt Baseline und Mutationsgegenproben. Tests gegen #216 und die aktuelle Testinventur abgleichen, erwartete Fehler nach der zugehörigen Korrektur in reguläre Regressionen überführen. |
| WA-39/WA-50 und Heute-Zählung | Dateikennung, Handle-Identität und Inhalts-Hash bewusst auseinanderhalten. 28 direkte `os.replace`-Stellen im Produktquellbaum von Main und #216 bestätigt. Die Main-Fundstellen liegen in `wa39-os-replace-main.txt`. Atomare Schreibwege einzeln nach Vertrag migrieren. Presenter-Pilot mit Build- und Kopierverträgen und nativer Sichtprüfung freigeben. Für Heute-Zählung D14-Parität mit Archiv, Wiederholung, Zeitzone, Filtern, Import, Restore und Undo/Redo vor Python-3.14-Vergleichsmessung. |
| Accessibility/D32 | Tagespfeile, Tooltips und A3/A6 aus Originalbericht sichern. Fokus- und Nichttext-Kontrast im Shell-Vertrag als eigener Gestaltungsschnitt. D32-Messwerte Tk 1,387/120 px, Tk 1,501/122 px sind Ausgangsbefunde. Vor Umsetzung Referenzfenster, Skalierung, Rundung, Pixelart und Obergrenze festlegen. DPI-Awareness am echten Windows-Paketprozess verifizieren. |
| Handbuch und Skill | DE/EN im gleichen Schnitt pflegen. Offene Handbuchthemen: Projektstatus, nächste Aktion, Mehrwortsuche, Dokumentbibliothek, KI-Kontextpakete und Zeilenreihenfolge. Skill-README nennt fälschlich 1.1. Korrektur nur mit vollständigem Neuabgleich des gehashten Manifests und Skill-Tests. Skill 1.6 benötigt einen eigenen freigegebenen Funktionsschnitt. |
| Framework und Consumer | Historischer E07 bleibt `75ec9e4f27811ea0…`. Tatsächlich adoptierter E07-Folgeprojektstand `8a63d166a5f9ce85…`, Quelle `e9508757`, Shell 0.12.0, Bento 0.5.1, System V1.105. Probe-IDs nicht kanonisieren. Vor neuem Checkpoint Quellcommit, verknüpfte Prüfbelege, Bento-Link und Sortierung klären. Verhaltensänderungen wie `spellcheck.misspelled()` neben Signaturen inventarisieren. STEPS-Scan auf BOM/Archivdateien begrenzen, keinen erzwungenen Ersatz als Standard. |

## Erhobene Laufzeitbasis

Vergleichspunkt ist der [Push-Lauf auf exakt e5a363f6](https://github.com/n05a-design/glide-to-do/actions/runs/47519650687). Dauer aus Job-Zeitstempeln. Linux- und Windows-Prüfberichte zählen Schritte, die Unit-Logs einzelne Tests.

| Prüfung | Python | Dauer | Prüfumfang und Skips |
| --- | --- | --- | --- |
| Grundstufe | 3.14.10 | 2:34 | 19 Schritte, 0 übersprungen |
| Fachlogik-Units | 3.14.10 | 28,894 s | 1.523 Fälle, 12 übersprungen |
| Fachlogik-Units ohne Systemzeitzonen | 3.14.10 | 26,486 s | 1.523 Fälle, 12 übersprungen |
| Linux-Vollprüfung | 3.14.8 | 40:42 | 154 Schritte ausgeführt, 1 menschliche Sichtprüfung ausgenommen |
| Windows-Vollprüfung | 3.14.7 | 99:13 | 154 Schritte ausgeführt, 1 menschliche Sichtprüfung ausgenommen |
| Gesamtlauf ab erstem Jobstart | gemischt | 147:23 Wandzeit, 148:49 summierte Jobzeit | Mit PowerShell-Bootstrap und Windows-Paket, ohne den separaten macOS-Lauf |

Maximaler RSS und abgerechnete Runner-Minuten sind in diesen Belegen nicht erfasst. Eine Nachher-Messung mit den Originalprototypen steht aus. Die gemeldeten lokalen Beschleunigungen bleiben getrennte Beobachtungen.

## Version und Lieferung

| Achse | Belegter Wert |
| --- | --- |
| Quellkandidat auf Main | Glide 1.3.0, System V1.116, Shell 0.13.0, Bento 0.5.2 |
| Persistente Verträge | Aufgabenformat 27, Austauschformat 2. Checkpoint-Werkzeug auf Main in Format 1, Format 2 liegt als Prototyp vor. |
| Agenten-Skill | 1.5, `glide-version` 1.0.2, `min_glide_version` 1.0.0 |
| Python-Lieferstand | #216 diff enthält passende Kopien der beiden KI-Workspace-Dateien und der DE/EN-Lokalisierung unter `07_Python-Versionen`. Übersicht zu vollständiger Lieferparität im QA-Bericht. |
| Pakete | Windows x64 CI und nativer macOS-ARM64-Paketlauf auf `e5a363f6`. Windows-Artefakt-ZIP gegen den GitHub-Digest `43013814ae24503f4ae79166137c77b575fbb11ba04de1b0f9ec71a9a38dc059` geprüft. Der Windows-Paketstart bestätigt isolierte Daten, 43 geprüfte Lizenzen und 52 geprüfte Ressourcen. Paketartefakte sind Entwicklungsbelege. |
| Letzte Veröffentlichung | [v1.2.1 als Prerelease](https://github.com/n05a-design/glide-to-do/releases/tag/v1.2.1). V1.117 nach tatsächlich integriertem Katalogumfang gemäß D104 bewerten. |

## 22-Punkte-Prüfung der vorbereiteten Schnitte

„Offen“ bezeichnet Arbeit vor dem jeweiligen Abschluss. Ein freigegebener Gesamt- oder Release-Schnitt liegt nicht vor.

| Nr. | Prüfaspekt | #216 bis zur technischen Merge-Empfehlung | #217 lokaler Prüfpatch | Merge-Tor lokaler Prototyp |
| --- | --- | --- | --- | --- |
| 1 | Anforderungen | Kontextpaket und exakter Head erfüllt | T323/T325 eingegrenzt | Sechs Jobs, P1–P4 CI offen |
| 2 | Implementierung | Sieben PR-Commits geprüft | Zwei Testdateien übernommen | Originalcommit vorhanden |
| 3 | Architektur | Host/Workspace-Aufrufe, keine Framework-Änderung | Prüfwerkzeug | CI außerhalb Produkt |
| 4 | Designsystem | DE/EN-Meldung, Sichtabnahme offen | Entfällt, reine Diagnose | Entfällt, kein UI |
| 5 | Tests | Linux/Windows voll, Mac-Paket | Units, T324/T325, Ablauf lokal | 10 Selbsttests |
| 6 | Regression | Main rot, Kandidat grün | Vollmatrix nach Main offen | P1–P4 auf GitHub offen |
| 7 | Datenintegrität | Auswahlhash/Zielerhalt geprüft | Synthetischer Ablauf | Entfällt, keine Nutzerdaten |
| 8 | Versionierung | V1.116, D104-Nachtrag separat bewerten | Keine Produktversion | Keine Produktversion |
| 9 | Systemregister | Nachtrag mit tatsächlichem Mergeumfang prüfen | Testnachtrag prüfen | Entfällt, CI-Infrastruktur |
| 10 | Dokumentation | PR-Doku grün; dieses Register extern zum Head | Nach Merge gezielt ergänzen | Originalbericht gesichert |
| 11 | Handbücher DE/EN | Eigenen Handbuch-Schnitt abgleichen | Entfällt, keine Nutzerfunktionen | Entfällt, keine Nutzerfunktionen |
| 12 | Skills | Bestehender Limitations-/Versionsbefund separat | T323/T325 berühren Prüfung, Skill-Dateien gleich | Entfällt |
| 13 | Manifeste | Paket-, Lizenz- und Quellnachweis vorhanden | Entfällt, keine Paketänderung | Jobvertrag geprüft, Runner-Nachweis offen |
| 14 | Ressourcen | DE/EN und Pakete geprüft | Entfällt | Entfällt |
| 15 | Projektablage | OneDrive-Rohbelege und SHA-Inventar | Logs, Patch, Bundle | Originale mit SHA |
| 16 | Entwicklungsplanung | Verknüpfung im Folgeschnitt vorbereitet | Entscheidung nach #216 | Freigabe Push/Draft separat |
| 17 | Entscheidungen | Bestehende Grenzen bestätigt | Keine neue Produktentscheidung | Ruleset-Vorlage, Owner offen |
| 18 | CHANGELOG | PR-Einträge vorhanden | Nachlauf erst im Integrationsschnitt | CI-Bericht vorhanden |
| 19 | QA | Exakte Checks und Paketmodus belegt | macOS lokal, Plattformgrenzen angegeben | Lokale Auswertung, keine Actions-Prüfung |
| 20 | Übergabe | Nächster Schritt dokumentiert | Transfer auf tatsächlichen Main offen | Validierungsplan und Freigabe getrennt |
| 21 | Sicherung | PR-Bundle und Nachweise | Patch und Bundle | Originalbundle und Patch |
| 22 | Git/Lieferstatus | Draft, nativ paketgeprüft, Owner-Merge offen | Lokaler Commit | Lokaler Prototyp, Ruleset unverändert |

## Nächster ausführbarer Schnitt

1. Originaldateien der Claude-Ordner in die OneDrive-Belegablage übernehmen und veröffentlichte oder vorhandene SHA-256-Vorgaben prüfen. Das Fehlbestandsregister pro Datei schließen.
2. #216 durch den Owner entscheiden lassen. Nach Merge den tatsächlichen Main-SHA und seine Windows-/Linux-/macOS-Prüf- und Paketnachweise erfassen.
3. Den kleinen #217-Prüfpatch auf den geprüften Main übertragen. Danach QA-Nachtrag, E07-/Handbuchdopplungen und Tests sichten, volle Regression ausführen und dem Owner den weiteren Umgang mit #217 vorlegen.
4. Freigabe für Merge-Tor-Draft und isolierte GitHub-Prüfbranches einholen. Danach Testinfrastruktur, Checkpoint/Python 3.11, Datenintegrität und Testabdeckung in getrennten Schnitten. Architektur/Performance, Accessibility/DPI und Handbuch/Skill/Ecosystem folgen nach ihrer jeweiligen Entscheidung.

**Belegablage:** `01_Repository/Glide/tests/qa-1.3.0/phase-iii-konsolidierung-2026-12-06/` in der OneDrive-Arbeitskopie. Der Hash-Abgleich belegt die zugängliche lokale OneDrive-Kopie. Synchronisation auf anderen Geräten ist separat zu verifizieren.
