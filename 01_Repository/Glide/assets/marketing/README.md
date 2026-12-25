# Marketing-Assets

Stand 25.12.2026 · Glide 1.4.1 · Entscheidung D124

Hier liegen ausschließlich die für GitHub-Projektseiten und Social-Preview optimierten Marketingbilder. **Aktive und archivierte Stände sind strikt getrennt**, damit keine veralteten Dateien versehentlich verwendet werden (D124).

| Ordner | Inhalt | Status |
|---|---|---|
| [`1.4/`](1.4/) | Aktuelle Bilder der Projektseiten DE/EN (`glide-1.4-*.webp`) und Social Previews (`github-social-preview-en.png`, `github-social-preview-de.png`) | **Aktiv** (Glide 1.4.1) |
| [`Archiv/`](Archiv/README.md) | Abgelöste Marketingstände, je Versionslinie in `Archiv/<Major.Minor>/` (derzeit [`Archiv/1.0/`](Archiv/1.0/)) | **Historisch – nicht aktiv verwenden** |

## Ablageregeln (automatisch geprüft durch `ablagegroesse.py`)

1. **Keine losen Dateien** direkt in `assets/marketing/` oder `assets/marketing/Archiv/` (Ausnahme: diese `README.md`-Dateien).
2. **Aktive Bilder** liegen ausschließlich in `assets/marketing/<Major.Minor>/`, passend zur aktuellen Versionslinie in `VERSION`.
3. **Alte Stände** werden bei jedem Versionslinien-Wechsel nach `assets/marketing/Archiv/<Major.Minor>/` verschoben (`git mv`), nicht neben die aktive Linie gelegt.
4. **Dateinamen** der Form `glide-<Major.Minor>-*` müssen zur Versionslinie ihres Ordners passen.
5. **Rohdaten, Videos und editierbare Master** bleiben außerhalb des Repositorys (`glide-marketing/`).

Die Motivzuordnung und Freigaben führt die [Marketing-Übersicht](../../../../00_Arbeitsvorbereitung/Marketing/README.md#motive-dateien-und-freigaben).
