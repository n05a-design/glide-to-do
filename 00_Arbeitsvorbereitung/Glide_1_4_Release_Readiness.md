# Glide 1.4.x – Release-Readiness und Release-Gate-Register

Stand 26.12.2026 · Glide 1.4.2 · Glide-System V1.141.29 · Shell 0.24.0 · Bento 0.12.0 · Formate 27/2/2/2

Dieses Register führt den **aktuellen** Status. Das [Vollständigkeitsaudit](Glide_1_4_Vollstaendigkeitsaudit.md) und die Prüfberichte bleiben als historische Nachweise unverändert. Die Inhaberfreigabe für 1.4.0 als unsignierte Vorabversion liegt seit 24.12.2026 vor.

**Fortschreibung 24.12.2026:** Der Inhaber plant das Release als 1.4.1. 1.4.0 wird nicht einzeln veröffentlicht, ein Tag `v1.4.0` entsteht nicht. Die Nachweise unten gelten für die genannten Commits und Pakete von 1.4.0. Die Pakete von 1.4.1 sind neu zu prüfen.

## Ergebnis

**Veröffentlicht am 25.12.2026** als unsignierte Vorabversion [v1.4.1](https://github.com/n05a-design/glide-to-do/releases/tag/v1.4.1) mit zehn Dateien aus `effa859a`. Dieses Register gehört zu 1.4.1 und wird für spätere Versionen nicht weitergeführt. Für 1.4.2 ist keine Veröffentlichung freigegeben, der Prüfstand steht im [QA-Bericht](../01_Repository/Glide/docs/07_QA_BERICHT.md); der Text des Release und seine Dateien bleiben unverändert.

## Konsolidierung (23.12.2026, nach der Erstprüfung)

[PR #282](https://github.com/n05a-design/glide-to-do/pull/282) hat den Ablageabgleich und die Arbeiten aus #279 bis #281 in Main `25738392` zusammengeführt. Die PR-Vollmatrix einschließlich beider Paketbauten und das Merge-Tor sind bestanden. Damit ändert sich der Release-Kandidat gegenüber `22a38de1`: Der Export des Agenten-Skills benennt die Datei nach der Version im Manifest (`app.pyw` und Python-Lieferung), System V1.141.19, Skill 1.6, Dokumentabgleich. Für diese Änderung gelten Grundstufe und CI-Vollmatrix; die persönliche Abnahme und die lokale macOS-Vollprüfung wurden auf `893d7036` durchgeführt und nicht wiederholt. Die Angaben unten zu Paketen, Prüfsummen und Checkpoint beschreiben `22a38de1`.

## Referenzstand der Erstprüfung auf `22a38de1`

| Merkmal | Wert |
|---|---|
| Release-Kandidat (Quellstand) | Main `22a38de1e81546ec02c81612dda6cdd898b1d19c`, Tree `2cd0d9ac0eff091707817133c36f29d94dfbf343` |
| Persönlich abgenommener Stand | `893d7036`; Verzeichnis `01_Repository/Glide/src` (Git-Tree `9ce17e41`) und `app.pyw` (SHA-256 `ad4818a5…`) sind identisch mit dem Kandidaten |
| Framework-Checkpoint (Release-Bezug) | `f5083096706aee4e`, Format 2, 75 Dateien, ohne lokale Abweichungen; [Manifestkopie](Checkpoints/Glide_Framework_Checkpoint_1.4.0_release_22a38de1.json). Kein Abschluss der Unified Foundation, kein Consumer-Pin geändert. Der Punkt `3508f1c5…` bleibt historisch unverändert. Nachfolger aus v1.4.1: `c4f322ae` |
| Runtime der Pakete | macOS: CPython 3.14.5, Tcl/Tk 9.1.0, arm64 · Windows: CPython 3.14.7, Tcl/Tk 9.1.0, x64 |
| Runtime der lokalen Prüfung | CPython 3.14.11, macOS 27.3.1, Apple M2 |
| Abhängigkeiten | `requirements/` mit Hash-Pins (pypdf 7.4.2); Lizenzmanifest durch `pruefe_bauabhaengigkeiten.py` gedeckt |
| Datenformate | Aufgaben 27, Einstellungen 2, Vorlagen 2, Austausch 2 – gleich wie in 1.2.1 |
| Lieferparität | `07_Python-Versionen` bytegleich zu `src/glide` (strenge Grundstufe) |

## Nachweise nach Art

| Art | Nachweis |
|---|---|
| Persönlich | macOS-Abnahmerunde des Inhabers, HQA-002 bis HQA-013 ([Register](Glide_HQA_Verbesserungsregister.md)) |
| Automatisiert, lokal | Strenge Grundstufe 19/19 auf `893d7036` |
| Nativ, lokal | macOS-Vollprüfung auf `893d7036`: Exitcode 0, 158 Schritte ausgeführt, 2 übersprungen (automatische Screenshots, menschliche Sichtprüfung) |
| Distribution | Siehe unten |

## Merge-Governance

PR 278 wurde ohne abgeschlossenes macOS-Paket integriert. Push- und PR-Lauf meldeten am selben Head den Pflichtcheck „Merge-Tor (Vollmatrix)“; der Push-Lauf baut das macOS-Paket nicht. Beim Neustart des roten PR-Laufs blieb das grüne Push-Ergebnis stehen und der Auto-Merge griff sechs Sekunden später. Korrektur: PR 279 (Pflichtname nur noch im PR-Lauf, Regressionstest). Ruleset unverändert.

## Main-Qualifizierung `22a38de1` (Endergebnis)

| Lauf | Ergebnis |
|---|---|
| Glide-Prüfung 51419126996 (Push) | grün inklusive Linux- und Windows-Vollprüfung |
| CodeQL 51419127000 | grün |
| Dokumentation 51419127139 | grün |
| macOS-Paket 51419127071 | grün |

## Distribution

| Artefakt | Stand |
|---|---|
| macOS `Glide.app`, DMG, TAR.GZ (arm64) | Aus Main-Lauf 51419127071. Prüfsummen geprüft; Start aus dem DMG-Inhalt ohne Entwicklungsumgebung bestanden (Anlegen/Abhaken/Undo, Dateilesen, App-Sicherungs-Rundlauf, 40 Lizenzdateien, 52 Ressourcen) |
| DMG SHA-256 | `c9961b18a1a65b97f500b1ea2ccd3b51bee854b5a20000e58709d697493a5422` (Prüfbau, nicht die spätere Release-Datei) |
| TAR.GZ SHA-256 | `a13a0a5e2322ad6ff71d72ed997c23db49429da1102a4abcaa3a27cb51123014` (Prüfbau) |
| Signierung macOS | **Nur Ad-hoc.** Keine Developer ID, keine Notarisierung; Gatekeeper lehnt ab (`spctl`: rejected) |
| Windows Installer, portabler Ordner (x64) | Gebaut aus demselben Quellbaum (Lauf 51387551513); eigenständig mit Python 3.14 und Tcl/Tk 9.1, Lizenzordner und SBOM enthalten |
| Signierung Windows | **Keine.** SmartScreen wird warnen |
| Installations-/Updateprobe Windows | **Bestanden** (Lauf 51424675982, PR 280): 1.2.1 installiert, auf 1.4.0 aktualisiert, installierte Dateien gleich dem Paket, Startmenü und Versionseintrag, Selbsttest ohne Python im Suchpfad, Deinstallation; künstliche Benutzerdaten bytegleich |
| Portable ZIP, Skill-ZIP, `.sha256`, Release Notes | Entstehen erst im Release-Entwurf (`release.yml`, Auslöser Tag `v1.4.1`; legt nur einen Entwurf an) |
| Python-Lieferung, Showcase DE/EN, Vorlagen, Dokumentation | Im Repository; Teil des Quellstands, nicht als eigene Release-Datei angehängt |
| Homebrew, winget | Vorlagen noch auf 1.0.2. Prüfsummen und URLs können erst aus den Dateien des Release-Entwurfs erzeugt werden |

## Installation und Update (synthetische Daten)

Vorgänger von 1.4.1 ist v1.2.1. Probe vom 23.12.2026 mit dem Code dieses Tags und dem Kandidaten 1.4.0:

- 1.2.1-Bestand (25 Listen, 46 Punkte, 26 Anhänge) mit 1.4.0 geöffnet und neu gestartet: Aufgabendatei ohne Änderung, Einstellungen nur ergänzt (vier neue Schlüssel, fünf neue Kacheln ausgeblendet), Anhänge bytegleich.
- App-Sicherung aus 1.2.1 in leeren Ordner mit 1.4.0 wiederhergestellt: inhaltlich wie die Wiederherstellung mit 1.2.1 selbst (Unterschied nur Verlaufskennungen und Zeitstempel).
- Rückweg: 1.2.1 öffnet den von 1.4.0 gespeicherten Bestand, Listen und Punkte unverändert. Das ist eine Probe mit diesem Datensatz, keine zugesagte Rückwärtskompatibilität.

## Release-Gate-Register

### Release-blockierend bis zum Tag (erledigt mit der Veröffentlichung am 25.12.2026)
Vollmatrix und macOS-Paketbau müssen auf dem Main-Commit, der den Tag `v1.4.1` erhält, erfolgreich abschließen. Der [macOS-Paketbau auf `25738392`](https://github.com/n05a-design/glide-to-do/actions/runs/51460849831) wurde abgebrochen, weil GitHub keinen macOS-Runner zuteilte; ein Fehler in Glide ist darin nicht belegt.

Seit 24.12.2026 zusätzlich: Die Einstellungen müssen sich in beiden fertigen Paketen öffnen lassen ([HQA-016](Glide_HQA_Verbesserungsregister.md#hqa-016--einstellungen-im-fertigen-paket-nicht-erreichbar)). Im Windows-Paket aus PR 284 (`9dec8339`, Lauf 51595269963) ist das geprüft; die endgültigen Release-Dateien beider Systeme sind noch zu prüfen.

### Noch erforderliche Plattformabnahme (A-20, A-40, A-56)
Blockiert die gekennzeichnete Vorabversion nicht, bleibt aber offen und darf nicht als erfolgt gelten.

Ergebnisse trägt der Inhaber in der [Windows-Abnahme 1.4.1](Glide_Manuelle_Pruefung.md#windows-abnahme-141) ein.

Windows-Sichtabnahme (auch A-05, A-07, A-15), Windows-DPI 100/125/150/200 %, Monitorwechsel, VoiceOver, NVDA, Orca, Tastatur- und Fokusprüfung von Hand. A-30, A-31, A-40 und A-56 sind integriert und automatisiert geprüft, die Windows-Abnahme steht aus. Die automatischen NVDA-/Orca-Jobs sind in der Vollmatrix übersprungen.

### Distribution und Paketierung (A-57, A-59)
Release, Prüfsummen und Projektseiten sind veröffentlicht. Offen sind Homebrew- und winget-Metadaten; sie brauchen eine eigene Freigabe. A-60 ist erfüllt (Stand integriert).

### Geplante Unified-Foundation-Weiterentwicklung
A-09/A-61 (G6.6 Glide-Anteil), A-17, A-32 bis A-36 (M3.4.2 bis M3.4.5), A-58 (abschließender Checkpoint der Foundation).

### Eigenständiger Host-Auftrag
A-10 (E07A STEPS), A-11 (E07B Chess & Chains).

### Bewusst zurückgestellt
A-08, A-54, Developer-ID-Signierung und Notarisierung (D43), Screenreader-Gesamtabnahme nach D58.

### Nicht anwendbar
A-37.

Abgeschlossen bleiben A-01 bis A-07, A-12 bis A-16, A-21 bis A-23, A-41 bis A-43, A-50 bis A-53, A-55 laut Audit, sowie HQA-001 bis HQA-013 (integriert; persönliche macOS-Abnahme laut HQA-Register). D104, D112, D113 und D115 (Vertrag) gelten fort; D116 ist integriert, native Windows-Abnahme offen.

## Branches und Wiederherstellung

- Die Arbeitsbranches der Konsolidierung sind nach der Integration remote aufgeräumt. Bei der Kontrolle nach PR #282 war nur `main` vorhanden.
- Der frühere Stand vor M3 (`4f7a3793`) ist Vorfahr von Main; den Branch `backup/main-vor-m3-2026-12-19` gibt es remote nicht mehr.
- Wiederherstellungspunkte: Tag `v1.4.1` (die Tags `v1.0.2`, `v1.0.3` und `v1.2.1` sind am 24. und 25.12.2026 entfernt worden); Main `22a38de1`; die beiden Framework-Checkpoints.
- Lokale Arbeitsordner, Abnahmebestand, qualifizierte Runtime und Prüflogs bleiben unangetastet.

## Bekannte Einschränkungen

- Unsignierte beziehungsweise nur ad-hoc signierte Pakete.
- Ziehen aus dem Finder setzt macOS 14 voraus (`tkdnd`-Bibliothek); darunter fällt die Funktion weg. Dokumentiert ist macOS ab 12; geprüft wurde nur auf macOS 15 (CI) und 27.
- Keine Dateizuordnungen in beiden Paketen.
- Der Deinstallationsschlüssel unter Windows heißt `{0A756FC5-5DDB-4B0F-9EC8-B4AA85753597}}_is1` (doppelte schließende Klammer aus `AppId` in `glide_setup.iss`, seit 1.2.1). Er bleibt unverändert, damit Updates greifen. Die winget-Vorlage nennt ihn mit nur einer Klammer; beim Erzeugen der 1.4.1-Metadaten ist der tatsächliche Schlüssel einzusetzen.
- Ein sporadischer Linux-Zeitüberlauf beim Beenden per SIGTERM ist ungeklärt (zweimal beobachtet). Die Diagnose im Test bleibt aktiv; Speichern und Datensperre waren in den grünen Läufen korrekt.
- GitHub vergibt macOS-Runner zeitweise nicht („capacity constraints“).

## Getroffene Inhaberentscheidungen

- **Signierung (23.12.2026):** vorerst weiter unsigniert beziehungsweise ad-hoc signiert. Zertifikate oder Abonnements bestehen nicht. Die SmartScreen- und Gatekeeper-Hinweise bleiben als bekannte Einschränkung in den Release Notes und Installationshinweisen.

- **Veröffentlichung (24.12.2026):** 1.4.1 (ersetzt das nicht einzeln veröffentlichte 1.4.0) erscheint als unsignierte Vorabversion. Die Freigabe umfasst den Merge der Release-Angaben bei grünen Prüfungen, den Tag `v1.4.1` auf grünem Main und die Veröffentlichung des geprüften Entwurfs. Paketmanager-Einreichungen und ein reguläres Release sind nicht enthalten.

## Offene Inhaberentscheidungen

1. Automatischer Neustart abgebrochener macOS-Jobs (eigener Workflow mit `actions: write`).

## Nach 1.4.0

M3.4.2 ist für 1.4.1 umgesetzt, die native Abnahme steht aus. Danach M3.4.2b → M3.4.3 → M3.4.4 → M3.4.5, dann G6.6 und die Framework-Übernahme (E07A, E07B), danach Glide 1.5 mit M4 bis M7.
