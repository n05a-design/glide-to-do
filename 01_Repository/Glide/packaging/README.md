# Paketierung Glide

**Lizenz-/Inventarnachtrag 08.11.2026:** Der gemeinsame Paketbauer erzeugt nach Prüfung aller Lizenzbelege zusätzlich `licenses/Glide.cdx.json` als CycloneDX-1.6-Inventar. Es erfasst Komponenten des tatsächlichen Lizenz-/Baubestands, Originalbelege samt SHA-256, die explizit belegte MPL-ID des Projekts und die Baulaufzeit. `sbom.validate_bom` gleicht die gelesene Ausgabe vollständig gegen den eingefrorenen Eingangsbestand ab; die BOM selbst gehört anschließend zu den gehashten Paket-/Startprüfdateien. Lizenzbeleg-Hashes werden ausdrücklich nicht als Binärhashes ausgegeben. Fremde SPDX-IDs und Abhängigkeiten werden nicht geraten.

**CPython-Erweiterungen (CI-Recovery 03./04.12.2026):** Die nativen Dateien `_posixshmem.cpython-314-darwin.so` und `mmap.cpython-314-darwin.so` stammen aus der verwendeten CPython-3.14-Runtime. `mmap` ist in CPython 3.14.5 als `Modules/mmapmodule.c` enthalten; beide konkreten Erweiterungen sind daher dem bestehenden Python-/PSF-Lizenzbeleg zugeordnet und durch genaue Pfadregressionen abgedeckt. `_posixshmem` unterstützt Pythons Standardmodul `multiprocessing.shared_memory`; Glide selbst verwendet für seine isolierten Worker `multiprocessing.get_context("spawn")` und `freeze_support()`. Das Vorkommen der Erweiterung im Paket belegt keine Glide-Nutzung von Shared Memory. `_multiprocessing` ist im Windows-Vertrag bereits explizit erfasst. Unbekannte Erweiterungen bleiben fail-closed. Quellen: [CPython 3.14.5 mmapmodule.c](https://github.com/python/cpython/blob/v3.14.5/Modules/mmapmodule.c), [CPython-Lizenz](https://github.com/python/cpython/blob/v3.14.5/LICENSE). Diese Paketierungszuordnung ist keine PDF-Produktionsfreigabe; P08 bleibt BLOCKIERT.

Der Umfang ist `pre-build`, einschließlich Bauhilfen, und `compositions.aggregate = incomplete`: kein behaupteter vollständiger transitiver Laufzeitgraph. Eine vollständige offizielle JSON-Schemaprobe mit jsonschema 4.26.0 bestand am 08.11.2026 für eine explizite MPL-Modellfixture und die unveränderte historische Mac-Lizenzbasis (23 Komponenten); Schemaquellen/Hashes und Aussagegrenzen im QA-Nachtrag. Die späteren nativen Entwicklungsbauten 3.55.0 enthalten das Inventar. WA-46 bleibt teilweise umgesetzt. Der vollständige transitive Laufzeitgraph ist weiterhin offen.

Stand 25.12.2026 · Glide 1.4.2 · Aufgabenformat 27

**Windows-Abnahmekandidat 3.50.3, 05.11.2026:** `build/windows/Kandidaten/Glide-3.50.3-abnahme-20261105` enthält den lokal gebauten und isoliert gestarteten 3.50.3-Stand mit eigener Tcl/Tk 9.1.0. 132 Lieferdateien bytegleich zum Bau; Quell-/PE-/Lizenzprüfung grün. [Nachweis und genaue Matrix-/Menschen-/Mac-Grenzen in Git-Fassung vom 05.11.2026](https://github.com/n05a-design/glide-to-do/blob/d55ff46da11f1ffb57cd1a71dbdc828565e3ffff/01_Repository/Glide/tests/qa-3.50.3/abnahmekorrekturen_2026-11-05/README.md). Die regulären 3.50.0-Pakete unten bleiben datierte andere Lieferstände. Kein öffentlicher Release aus dem Kandidaten abgeleitet.

**Lieferabgleich 03.11.2026:** Quelle/Python 3.50.2 mit vier korrigierten Schriftklassen und SemiBold-Schnitten; reguläre lokale Windows-/Mac-Pakete weiterhin 3.50.0 auf Apphash `067e683b…`. Windows-Paket: 104 Dateien bytegleich zu seinem ZIP; Mac-TAR unverändert zum datierten Lieferhash. Auf diesem Windows-Checkout liegt kein aktuelles `build/macos/Glide.app`. [Aktueller Abgleich und Grenzen](https://github.com/n05a-design/glide-to-do/blob/61a2f3ac2f0e1880e7fd8c0f3cfd9da0d0c9f16d/01_Repository/Glide/tests/qa-3.50.2/ablageabgleich_2026-11-03/README.md). Kein nativer Neubau oder Release aus der Versionsnummer abgeleitet.


Der Paketstarter begleitet den Appprozess für lokale technische Diagnose und den tatsächlichen Exitstatus; `--paket-pruefen` bleibt der direkte isolierte Prüfweg. Die vollständige aktuelle Modulzuordnung steht im [Glide-System](../src/glide/README.md). Die unten verlinkten Prüfläufe weisen den tatsächlichen Lieferbestand aus. Frühere Bauwerte bleiben in den datierten [3.45-Paketbelegen](https://github.com/n05a-design/glide-to-do/blob/1ba516a8acfb6ef73b807131f8365bfae8f64816/01_Repository/Glide/tests/qa-3.45.0/paketabschluss_2026-10-26/README.md) und dem [3.49-Abschluss](https://github.com/n05a-design/glide-to-do/blob/f1a5b5b6e0f97f2b5eab1ac552999c33c6416e69/01_Repository/Glide/tests/qa-3.49.0/gesamtabschluss_2026-10-31/README.md) erhalten.

**Historischer Schriftstand D60:** Quelle und Python-Lieferung enthielten Rubik als Vorgabe, Roboto Mono, Playfair Display und Fraunces; DejaVu bleibt interner Symbolbegleiter, Pixelify für das Pixel-Design. Lizenzbestand, beide Lizenzvorbereiter und Paketstartprobe erfassen die neuen Originalschriften. Diese Quelländerung ist noch kein Neubau des vorhandenen Windows-/Mac-Pakets. [Prüfung und Grenzen](https://github.com/n05a-design/glide-to-do/blob/13bcb66a7ba2007c3d8828ba1e0e082cb8918c91/01_Repository/Glide/tests/qa-3.50.0/schriftstile_2026-11-03/README.md).

**Aktuelle Schriften (D77):** Rubik, DM Mono, DM Serif Display und Charis SIL stehen zur Auswahl. DejaVu Sans ist interner Symbolbegleiter, Pixelify Sans gehört zum Pixel-Design. Die Schriften und ihre Lizenzbelege sind in den 3.55.0-Paketen erfasst.

## Aktuelle Lieferartefakte

Für Glide 3.55.1 auf `45ab307` sind Windows x64 sowie macOS arm64 als DMG und TAR gebaut und isoliert gestartet. Der [QA-Bericht](../docs/07_QA_BERICHT.md#plattformprüfung-und-pakete-für-3551-13112026) führt die Entwicklungsartefakte, Prüfsummen, den Signaturstatus und die offenen Abnahmen.

Der lokale Windows-Paketstarter beschränkt den DLL-Suchpfad vor dem App-Import auf Anwendung, Paket und System32. Die Herkunftsprüfung vergleicht aufgelöste Windows-Pfade. Die Gegenproben mit geerbtem Fremdpfad und umgeleitetem Anwendungsdatenordner bestanden auf einer Paketkopie mit korrigiertem Starter. Der reguläre Neubau steht aus. [PC-02-Prüfnachweis](../docs/07_QA_BERICHT.md#gezielte-windows-paketprobe-auf-pc-02-intel).

### Historische Lieferartefakte 3.50.0

Der erste öffentliche Stand heißt auf allen Ausgaben 3.50.0. Tatsächlich geprüfte Dateien, Laufzeiten und SHA-256 stehen im [QA-Bericht](../docs/07_QA_BERICHT.md) und im aktuellen Releaseaudit. `build/windows/Glide-3.50.0`, das reguläre Windows-ZIP und `build/macos/Glide-3.50.0-macos-arm64.tar.gz` enthalten den damals geprüften Code `067e683b…`; sie enthalten die spätere 3.50.2-Pflege nicht; frühere lokale Ausgaben sind im jeweiligen `Archiv` erhalten. Mac-TAR-Dateien bewahren POSIX-Verknüpfungen und Dateimodi. Unter `build/macos/Glide.app` darf ausschließlich ein eigenständiges geprüftes Bundle liegen; eine Vorstufe darf es niemals ersetzen. Auf dem Mac kann der Pfad auf die native geprüfte Installation außerhalb des Syncordners verweisen, etwa `~/Applications/Glide.app`; auf Windows ist diese externe Mac-Verknüpfung kein vorhandenes ausführbares Bundle. OneDrive kann Framework-Bundlemarker verändern und die strenge Signaturprüfung beanstanden. Deshalb das unveränderte aktuelle TAR nativ auf dem Mac entpacken und dort erneut prüfen. Audit-/UI-Kandidaten liegen zusätzlich unter `build/<Plattform>/Kandidaten`; eine gerätespezifische Verknüpfung ersetzt kein plattformübergreifendes Paket.

Wiederholbarer nativer Mac-Bau mit eigener 9.1-Runtime: `PYTHONPATH=/Pfad/runtime91/python-extension sh packaging/paket/baue_und_pruefe_macos.sh --python /Pfad/python3 --basis /Pfad/lizenzen91 --runtime-bau /Pfad/runtime91/runtime-bau.json --ziel /neuer/Bauordner`. Originalquellen und Lizenzbasis gemäß [Runtime-Anleitung](runtime/README.md) vorbereiten. Ohne optionale Runtime-/Basisargumente bleibt der geprüfte Originalruntime-Bau möglich. `.github/workflows/macos-paket.yml` baut auf macOS arm64 die eigene Tk-9.1-Runtime und das eigenständige Paket; der Windows-Bau folgt seiner vollständigen Matrix im Hauptworkflow. Beide installieren Bauabhängigkeiten ausschließlich mit Originalhashes.

## Inhalt eines Pakets

Ein Paket enthält `src/glide/app.pyw`, **sämtliche aktuellen Laufzeitmodule** neben dieser Hauptdatei sowie die dafür benötigten `resources` (Schriften samt Lizenzen, Vorlagen, Logo) und plattformspezifisch nur den nötigen Teil von `vendor/tkinterdnd2` mit Herkunfts-/Lizenznachweis. Der eigenständige Zeichenprototyp `drawing_prototype.pyw` gehört nicht in die Lieferung. Nutzerdaten werden niemals in den Installationsordner geschrieben.

**Projektlizenz:** Neue Pakete enthalten den MPL-2.0-Originaltext, die Lizenzhinweise aus dem gebauten Git-Commit und den Link zu dessen Quellarchiv. Der [Lizenzstatus in der historischen macOS-Basis](paket/lizenzen/macos/Glide-Lizenzstatus.md) dokumentiert den früheren Stand. Maßgeblich für Glide 3.55.0 sind die [aktuellen Lizenzhinweise](../LICENSE.md). Der Paketbauer erwartet die Bauquellen und Lizenzhinweise im Git-Commit.

**Verbindliche, stets vollständige Modul- und Featureliste:** [Glide-System](../src/glide/README.md). Die Paketerzeuger erfassen den Quellbestand programmatisch; hier werden ausschließlich Bau-, Liefer-, Ressourcen- und Lizenzregeln gepflegt, keine manuelle zweite Modulliste.

## Kennungen (26.09.2026, nie ändern)

- macOS: `de.shaye.glide` (`APP_BUNDLE_ID`)
- Windows: `Shaye.Glide` (`APP_USER_MODEL_ID`)

Eingetragen im [Produktregister](../docs/decisions/PRODUCT_IDENTITY.md).

## Werkzeuge

**Programmsymbole – [`baue_symbole.py`](baue_symbole.py):** erzeugt mit Tk 9 aus `src/glide/resources/logo/glide-app-icon.svg` (Kopie von `20_Grafik_Master/01_Logo/svg/Logo_Glide-03.svg`) unter `assets/icons/` die Dateien `glide.ico` (Windows, 16–256 px), `glide_macos_1024.png` (macOS, mit Apples Rand) und `glide_512.png` (Linux, Stores).

**macOS-Vorstufe mit externem Python – [`macos/baue_app.py`](macos/baue_app.py):**

```
python3 -B packaging/baue_symbole.py
python3 -B packaging/macos/baue_app.py --ziel build/macos-vorstufe [--symbol anderes_1024.png]
```

Baut `Glide.app` mit Quellen und Modulen (Start über `glide_start.py`), Ressourcen, dem macOS-Teil von `vendor/tkinterdnd2`, einer Kopie des Python-Starters aus dem installierten python.org-Framework, `Glide.icns` und Ad-hoc-Signatur. macOS führt den Prozess als „Glide“ mit `de.shaye.glide`. Das Bundle braucht das installierte Python mit Tk und ist nicht zur Weitergabe gedacht.

**Installation per Terminal – [`winget/`](winget/manifests/s/Shaye/Glide/1.0.2/Shaye.Glide.installer.yaml) und [`homebrew/`](homebrew/Casks/glide.rb):** Entwürfe für `winget install Shaye.Glide` (Inno-Setup-Installer) und einen Homebrew-Cask aus den Release-Dateien; nicht eingereicht. Ablauf und offene Freigaben in [Veröffentlichung](../docs/10_VEROEFFENTLICHUNG.md#winget-und-homebrew-paketmanager-strategie).

**Windows-Installer & Verknüpfung – [`windows/glide_setup.iss`](windows/glide_setup.iss) und [`windows/verknuepfung_anlegen.ps1`](windows/verknuepfung_anlegen.ps1):** Inno-Setup-6-Skript zur Erzeugung von `Glide-<v>-windows-x64-setup.exe` für unprivilegierte Benutzerinstallation nach `%LOCALAPPDATA%\Programs\Glide` mit Startmenüeintrag (`AppUserModelID: "Shaye.Glide"`) und Deinstallation. Das PowerShell-Skript dient alternativ für Entwickler-Startmenüverknüpfungen am Quellstand.

Die vorhandene Vorstufe bleibt durch `tests/integration/test_paketierung330.py` geprüft. Die eigenständigen Entwicklungsbauten stehen im folgenden Abschnitt; Developer-ID-Signatur, Notarisierung, Windows-Zertifikat und Installer bleiben nach D43 gesondert offen.

## Eigenständige Entwicklungspakete (Paket 7)

Die Bauwerkzeuge unter `packaging/paket` bündeln Python, Tcl/Tk, alle aktuellen
Glide-Module und die Ressourcen der gewählten Plattform. Gebaut wird nativ auf
macOS arm64 beziehungsweise Windows x64. PyInstaller 6.22.3 und die übrigen
Bauabhängigkeiten stehen in `requirements/build-*.txt`; sie sind keine
Laufzeitabhängigkeiten der Python-Fassung. Ein eigenständiges Linux-Paket ist
nicht gewählt.

Für jeden Bau einen neuen Ordner außerhalb von OneDrive verwenden. Folgende
Mac-Aufrufe erfolgen aus `01_Repository/Glide`; `BAU_GLIDE` bezeichnet ausschließlich
den eigenen Bauordner:

```sh
BAU_GLIDE="$TMPDIR/glide-paketbau"
mkdir "$BAU_GLIDE"
python3 -m venv "$BAU_GLIDE/venv"
"$BAU_GLIDE/venv/bin/python3" -m pip install -r requirements/build-macos.txt
"$BAU_GLIDE/venv/bin/python3" -B packaging/paket/lizenzen_vorbereiten_macos.py \
  --quelle src/glide --repo . --ziel "$BAU_GLIDE/lizenzen"
"$BAU_GLIDE/venv/bin/python3" -B packaging/paket/baue_paket.py \
  --quelle src/glide --version "$(cat VERSION)" --ziel "$BAU_GLIDE/bau" \
  --plattform macos-arm64 --lizenzen "$BAU_GLIDE/lizenzen"
PYTHON_GLIDE="$("$BAU_GLIDE/venv/bin/python3" -c 'import sys; print(sys.base_prefix)')"
"$BAU_GLIDE/venv/bin/python3" -B packaging/paket/pruefe_start_macos.py \
  --paket "$BAU_GLIDE/bau/dist/Glide.app" --bericht "$BAU_GLIDE/startprobe.json" \
  --sperren "$PYTHON_GLIDE" --sperren "$BAU_GLIDE/venv" \
  --sperren "$BAU_GLIDE/bau/quelle" --sperren "$PWD"
```

Der eingecheckte Mac-Lizenzbestand belegt Python 3.14.5/Tcl-Tk 9.0.3 und seine
konkreten Bibliotheken. Der Generator prüft Laufzeit, Bauabhängigkeiten und
Originaltexte vor der Übernahme. Eine andere Laufzeit benötigt passende neue
Originalbelege; der Generator verweigert eine bloße Umbenennung. Aktuelle
Projektlizenzhinweise werden aus genau dem anschließend gebauten Quellstand
übernommen.

Der native Windows-Bau steht in `.github/workflows/windows-paket.yml` und läuft im
Workflow `Glide-Prüfung` nach der vollständigen Linux-/Windows-Matrix: eigene Bauumgebung, Lizenzbelege aus der tatsächlich
installierten Laufzeit, `baue_paket.py --plattform windows-x64` und anschließend
`pruefe_start_windows.py`. Dessen ACL-Sperre ist ausschließlich für den
vergänglichen GitHub-Hosted-Runner zugelassen. Originale Zugriffsregeln werden im
`finally`-Zweig wiederhergestellt und vollständig verglichen; nur der AI-Modellmarker
darf im vergänglichen Runner abweichen, der Rohvergleich bleibt separat sichtbar.
Das externe Python wird danach erneut gestartet.
Der Workflow sichert Paket und Belege als getrennte Artefakte.

Der Mac-Workflow (`macos-paket.yml`) erzeugt nach Archiv- und Startprüfung zusätzlich
`Glide-<Version>-macos-arm64.dmg`: Inhalt ausschließlich aus dem geprüften TAR,
`/Applications`-Verknüpfung zum Hineinziehen, nach `hdiutil verify` schreibgeschützt
eingehängt, Datei- und Linkbestand gegen das Archiv verglichen und Ad-hoc-Signatur
erneut geprüft. Ein Tag `v<VERSION>` auf einem `main`-Commit startet `release.yml`:
beide Paketworkflows bauen neu, danach entsteht ein GitHub-Release-**Entwurf** als
Vorabversion mit Windows-ZIP, DMG, TAR und `.sha256`-Dateien. Den Stand der Vollmatrix
für denselben Commit schreibt der Workflow in die Versionshinweise; veröffentlicht wird
nur von Hand ([Veröffentlichung](../docs/10_VEROEFFENTLICHUNG.md#github-auftritt)).

Die native Startprobe legt ausschließlich künstliche Daten an und prüft sechs
Ansichten, Speichern und erneutes Dateilesen, Abhaken und Undo, den App-Sicherungs-
Rundlauf, gebündelte Schriften/Logo/DND, Ressourcen-
und Lizenzhashes sowie geladene Bibliotheken und Python-Suchpfade. Das externe
Python muss in einer Gegenprobe tatsächlich blockiert sein. `test_paket3420.py`
prüft zusätzlich die vollständigen realen Bauquellen beider Zielpakete; ein
nativer Startbericht kann mit `--startnachweis <Datei>` abgeglichen werden.
Bau, GUI-Proben und Vollprüfung nacheinander ausführen. Der genaue Abnahmestand
steht im [QA-Bericht](../docs/07_QA_BERICHT.md).

Mac-Pakete tragen eine geprüfte Ad-hoc-Signatur, Windows-Pakete bleiben ohne
Inhaberzertifikat unsignierte Entwicklungsartefakte. Öffentliche Signaturen,
Installer und Veröffentlichungstore sind weiterhin getrennt offen (D43).
