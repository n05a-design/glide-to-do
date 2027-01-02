# SHAYE Ecosystem Build & Release Standard V1

Stand für Glide 1.4.6

## Kandidat und Eingaben

Maßgeblich sind Repository, Produktversion, Commit und Git-Tree. Nur ein sauberer Checkout und explizit verifizierte Eingaben dürfen einen Kandidaten erzeugen. OneDrive dient der Sicherung. Ein Cache ist entbehrlich und muss vor Verwendung wie ein Download gegen den im Commit festgelegten Hash geprüft werden. Keine frei beweglichen Latest-URLs und keine persönlichen Pfade. Fremdcode, Lizenzen, Ressourcenmanifest, Quellen und Ausführungsrechte gehören zur Prüfung. Aktualisierungen erfolgen per Review mit neuer Prüfsumme, Negativtest und Paketlauf.

Glide ist die Referenz für native Startprüfungen, Release-Entwürfe und Framework-Übernahmen. Die Verbraucher bleiben auf dem im Integrationsmanifest deklarierten Checkpoint. Mit framework_checkpoint.py --commit die bezeichnete Revision rekonstruieren, Dateiliste, Dateihashes und Snapshot gegen beide CHECKPOINT.json vergleichen und die produktbezogenen Integrationsprüfungen ausführen. Generierte Host-Manifeste mit den dafür vorgesehenen Werkzeugen prüfen. Keine direkten Anpassungen der verwalteten Komponenten.

## Ablauf und Nachweise

1. Produktprüfungen, Security, Dokumentation und vollständige Testmatrix für denselben Commit ausführen. Übersprungene Varianten einzeln begründen. Änderungen nur an Texten sollen keine unnötigen Paketläufe auslösen.
2. Build All Platforms erzeugt die nativen Entwicklungsartefakte auf Standardrunnern. Windows x64 benötigt Portable-ZIP und Inno-Installer. macOS arm64 benötigt App, portables Archiv und DMG. Ubuntu 24.04 x86_64 benötigt TAR.GZ und Startprobe. AppImage bleibt bis zur Klärung der statischen Laufzeitabhängigkeiten eine technische Probe. Python-Fassungen enthalten Startanleitung, Quellstand und benötigte Ressourcen. Hostabhängige Ressourcen im Namen kennzeichnen.
3. Lieferungen eindeutig nach Produkt, Version, Host, Commit und Run identifizieren. Für jede Datei Größe und SHA-256 erfassen. Quittungen binden den Commit, Buildwerkzeuge, Frameworkversionen, Ressourcen und Testergebnisse. SBOM als CycloneDX oder SPDX erstellen, mit tatsächlichem Paketinhalt, Laufzeitbibliotheken und Lizenzbeilagen abgleichen. Eine Liste der Hauptkomponenten allein genügt nicht für die öffentliche Freigabe.
4. Über Actions → Lauf → Artifacts herunterladen. GitHub-Digest vor dem Entpacken vergleichen, danach die inneren Prüfsummen prüfen. 14 Tage Aufbewahrung für Entwicklungsartefakte. Die geprüfte Originaldatei mit Lauf-ID und Prüfnachweis lokal sichern. Einzelne fehlerhafte Jobs bei unverändertem Commit erneut ausführen. Bei geänderten Eingaben die betroffenen Nachweise neu erstellen.
5. Native Pakete unabhängig vom Checkout testen. Erststart, Neustart, Offline-Betrieb, Datenpersistenz, Wiederherstellung, Installation, Upgrade und Deinstallation mit isoliertem Profil prüfen. Keine echten Nutzerdaten verwenden. Fehlerfälle müssen erkennbar scheitern. Ein erfolgreicher Quelltest allein qualifiziert kein heruntergeladenes Paket.
6. Ein Entwurf benötigt einen freigegebenen Tag auf dem geprüften Commit, bestandene Pflichtprüfungen, alle Pakete, Changelog, Lizenzprüfung und nach dem Upload erneut verglichene Assets. Keine öffentlichen Releases überschreiben. STEPS benötigt alle unabhängigen musikalischen Abnahmen. Chess & Chains benötigt Stockfish, NNUE, korrespondierende Quellen und 20.000 geprüfte Rätsel. Diagnosepakete getrennt halten. Signierung, Notarisierung, persönliche Abnahme und Veröffentlichung bleiben eigene Entscheidungen.
7. Übergabe mit lokalen und entfernten Hashes, Run- und Artefakt-IDs, Downloadlinks, Fehlern, offenen Abnahmen und Wiederherstellungshinweisen. PASS, FAIL, PARTIAL, BLOCKED, NOT_EXECUTED und NOT_APPLICABLE getrennt dokumentieren. Lokale Integrität und Cloud-Abruf separat bewerten.

## Wiederverwendung

Die bestehenden Repositories behalten ihre eigenen Runner, Tests und GitHub-Berechtigungen. STEPS und Chess & Chains verwenden denselben Quelltext für scripts/seal_delivery.py. Bei Änderungen beide Kopien vergleichen und auf beiden Hostsätzen qualifizieren. Der Schreibzugriff auf Releases gehört ausschließlich in den abschließenden Draft-Job. Die Referenzworkflows von Glide behalten ihre produktbezogenen Laufzeit- und Installationsprüfungen. Diese Vorgaben sind Abnahmekriterien. Der konkrete Erfüllungsstand ergibt sich aus den Prüfnachweisen zum jeweiligen Build.
