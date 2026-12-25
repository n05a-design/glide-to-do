# Assets

Stand 25.12.2026 · Glide 1.4.1 · Aufgabenformat 27 · Einstellungen 2 · Vorlagen 2

Hier liegen Installer- und Paketierungs-Assets, die reproduzierbar aus den
freigegebenen Mastern in `20_Grafik_Master` entstehen. Laufzeitgrafiken
liegen nicht hier, sondern bei der App unter `src/glide/resources/logo/`.

| Datei | Zweck | Erzeugt von |
|---|---|---|
| `icons/glide.ico` | Windows: Programm- und Verknüpfungssymbol, 16 bis 256 px | `packaging/baue_symbole.py` |
| `icons/glide_macos_1024.png` | macOS: Grundlage für `Glide.icns`, mit Apples Rand (824 von 1024 px) | `packaging/baue_symbole.py` |
| `icons/glide_512.png` | Linux (`.desktop`) und Store-Symbole, randlos | `packaging/baue_symbole.py` |

Quelle aller drei ist `src/glide/resources/logo/glide-app-icon.svg`, eine
unveränderte Kopie von `20_Grafik_Master/01_Logo/svg/Logo_Glide-03.svg`.
Bei einer Änderung am Master die [zentrale Logo-Checkliste](../../../20_Grafik_Master/README.md) und `scripts/pflege/logo_abgleich.py` verwenden. Aktive Marketingbilder für Projektseiten und GitHub-Vorschauen liegen unter [`marketing/1.4/`](marketing/1.4/); abgelöste Stände (`glide-1.0-*` und das frühere `github-social-preview.png`) sind getrennt unter [`marketing/Archiv/1.0/`](marketing/Archiv/1.0/) archiviert (D124, siehe [marketing/README.md](marketing/README.md)). Die Motivzuordnung steht in der [Marketing-Übersicht](../../../00_Arbeitsvorbereitung/Marketing/README.md#motive-dateien-und-freigaben).

Eigene Store-Grafiken gibt es noch nicht; ihre
Anforderungen stehen in der [Veröffentlichung](../docs/10_VEROEFFENTLICHUNG.md).
