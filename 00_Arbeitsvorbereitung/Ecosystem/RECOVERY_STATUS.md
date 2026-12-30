# Recovery Status — Glide 1.4.5 / Shell 0.25.0 / Bento 0.13.0

Stand 30.12.2026 · Glide 1.4.5 (Entwicklungsstand; veröffentlicht ist die Vorabversion 1.4.1) · Glide-System V1.141.47 · Glide Shell 0.25.0 · Glide Bento 0.13.0 · Aufgabenformat 27

## 1. Revisions- und Herkunftskarte

| Bezugspunkt | Commit / Kennung | Rolle |
| --- | --- | --- |
| Veröffentlichte Vorabversion | Tag `v1.4.1` (`effa859a`, Tree `599f3022`) | Öffentliche Referenz (Shell `0.23.2`, Bento `0.11.0`) |
| Glide `main` | `ef49ed26164dc6041202848429cd7e66904a89e1` | Aktueller `main`-Stand (M4 + M5) |
| Glide `entwicklung` | `6c4b2c3acb9d7d1bcfa34633cbf176640c0e372b` | Zielbranch von PR #332 (Shell `0.24.2`, Bento `0.12.1`) |
| PR #332 vor Consumer-Qualifikation | `debb56f25868173c8359b7e397e33d682c2a6256` | Vorheriger Kopf von `codex/freeze-145` |
| Qualifizierter Code-Checkpoint (`C1`) | `d5694c4088221363c9cce4797fe24eb50e9b84c9` (Tree `7cf8771535bfe04d8ba1d45aa8262356823344e2`) | Exakte Quelle für Git-Blob-Checkpoint `64fd8fe2c2d73ee5` |
| Framework-Checkpoint (Format 2) | `64fd8fe2c2d73ee5230e69a4f2e9a1de76acdff4ff6a4b8aeff5b7a63ee41681` | 76 Dateien, `git-blobs`, `source_has_local_changes = false` |
| Produktiver Consumer-Pin (unverändert) | `93c5cccf56c69cf0a5bd62692c0d57c1dd23e16766f86de4f9da68c1bfa50503` (aus `e0ab6d03`) | Weiterhin gültig auf STEPS `main` und Chess & Chains `main` |
| OneDrive-Übergabeordner | `OneDrive-Persönlich/Dokumente/Glide-Pruefnachweise/2026-12-30-Consumer-Uebergabe-Shell-0.25.0-Bento-0.13.0/` | `LOCAL_VERIFIED` · `CLOUD_NOT_VERIFIED` |

## 2. Wiederherstellungs- und Rollback-Invarianten

- **Keine Kraftaktion / keine Historienänderung:** PR #332 wird ausschließlich per regulärem Fast-Forward-Push fortgeschrieben. Kein Force-Push, kein Merge nach `entwicklung`/`main`, kein Tag, kein Release.
- **Unveränderter Code-Checkpoint:** Commit `C2` enthält ausschließlich Übergabedokumente, QA-/Freigabeeinträge und den Manifestverweis; `src/glide/` und `scripts/` sind byteidentisch zu `C1`.
- **Getesteter Rückweg:** `checkpoint/tools/shell_uebernehmen.py --zurueck <sicherung> <ziel>` stellte im isolierten `/tmp`-Durchlauf eine `0.24.2`/`0.12.1`-Ausgangskopie (`73` Dateien) bytegenau wieder her; anschließende Neuübernahme war erfolgreich.
- **Fremde Worktrees geschützt:** Die lokale OneDrive-Arbeitskopie (`5de0f0c8`) sowie ältere Codex-Worktrees blieben unberührt. Die Arbeit erfolgte vollständig in einem separaten Worktree außerhalb OneDrive.
- **Lokale vs. Cloud-Verifikation:** Prüfsummen (`SHA256SUMS.txt` und `FILE_INVENTORY.json` im Übergabeordner) sind lokal verifiziert (`LOCAL_VERIFIED`); die OneDrive-Cloud-Synchronisation bleibt als `CLOUD_NOT_VERIFIED` ausgewiesen.

## 3. Offene Freigabe-Gates (blockieren produktive Consumer-Adoption)

1. Frische plattformübergreifende CI-Vollmatrix auf dem neuen PR-#332-Kopf (Windows x64, Linux/Xvfb, macOS arm64 inkl. Paketen).
2. Persönliche Sicht-, Skalierungs- und Bedienabnahme (macOS Retina, Windows DPI A10, Screenreader) sowie M5-Mac-Leistungsreferenz.
3. Ausdrückliche Owner-Freigabe für den neuen Framework-Pin `64fd8fe2c2d73ee5` (bzw. einen finalen Release-Tag nach Merge von PR #332).
4. Getrennte Bearbeitung von STEPS `OA-0043` (`R18`/`R19`) und Chess-&-Chains-Host-Nachläufen.

Siehe vollständige Details in [`CONSUMER_UEBERGABE_SHELL_0_25_0_BENTO_0_13_0.md`](CONSUMER_UEBERGABE_SHELL_0_25_0_BENTO_0_13_0.md).
