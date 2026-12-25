# Marketing-Assets

<!-- D124: 1.4 -->

Stand 25.12.2026 · Glide 1.4.1 · Entscheidung D124

Hier liegen ausschließlich die für GitHub-Projektseiten und Social-Preview optimierten Marketingbilder. **Aktive und archivierte Stände sind strikt getrennt**, damit keine veralteten Dateien versehentlich verwendet werden (D124).

| Ordner | Inhalt | Status |
|---|---|---|
| [`1.4/`](1.4/) | Aktuelle Bilder der Projektseiten DE/EN (`glide-1.4-*.webp`) und Social Previews (`github-social-preview-en.png`, `github-social-preview-de.png`) | **Aktiv** (Glide 1.4.1) |
| [`Archiv/`](Archiv/README.md) | Abgelöste Marketingstände, je Versionslinie in `Archiv/<Major.Minor>/` (derzeit [`Archiv/1.0/`](Archiv/1.0/)) | **Historisch – nicht aktiv verwenden** |

## Ablageregeln (automatisch geprüft durch `ablagegroesse.py`)

1. **Keine losen Dateien** direkt in `assets/marketing/` oder `assets/marketing/Archiv/` (Ausnahme: diese `README.md`-Dateien).
2. **Aktive Bilder** liegen ausschließlich in `assets/marketing/<Major.Minor>/`, gemäß der D124-Markierung am Seitenanfang und dem aktiven Ordnerlink.
3. **Alte Stände** werden bei der Freigabe einer neuen Bildlinie nach `assets/marketing/Archiv/<Major.Minor>/` verschoben (`git mv`), nicht neben die aktive Linie gelegt.
4. **Dateinamen** der Form `glide-<Major.Minor>-*` müssen zur Versionslinie ihres Ordners passen. Im aktiven Ordner sind nur diese Namen und `github-social-preview-<de|en>.png` zulässig.
5. **Rohdaten, Videos und editierbare Master** bleiben außerhalb des Repositorys (`glide-marketing/`).

## Übergang zwischen Produktlinien

Die D124-Markierung führt die freigegebene Bildlinie. Ein Patch ändert sie nicht. Bei einer neuen Produktlinie bleibt die bisherige Bildlinie bis zur Freigabe aktiv. `versionswechsel.py` ändert die Markierung nicht. Neue Aufnahmen mit der Produktversion zunächst außerhalb des Repositorys erzeugen. Das Werkzeug erlaubt direkte Aufnahmen nur bei übereinstimmenden Linien.

Vor dem Wechsel die Motivliste für DE/EN, hell/dunkel und beide Social Previews prüfen. Unveränderte Motive dürfen mit dokumentierter Herkunft weiterverwendet werden. Geänderte Ansichten neu aufnehmen. Historische Bilder behalten ihren Namen und ihren tatsächlichen Aufnahmestand.

Die neue Linie in einem Commit aktivieren. Bisherige Linie mit `git mv` unter `Archiv/` ablegen, Archivübersicht, Markierung und aktiven Link aktualisieren. Beide Projektseiten einschließlich `srcset`, Marketingübersicht, Assets-Übersicht und Veröffentlichungshinweise abgleichen. Öffentliche Versionsangaben folgen der tatsächlichen Veröffentlichung, Vorschauen sind zu kennzeichnen. Vor dem Push Ablage, Links und Bildinhalte prüfen.

Die Motivzuordnung und Freigaben führt die [Marketing-Übersicht](../../../../00_Arbeitsvorbereitung/Marketing/README.md#motive-dateien-und-freigaben).
