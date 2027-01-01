# Recovery Status — Glide 1.4.6 / Shell 0.27.1 / Bento 0.16.0

Stand 01.01.2027 · Glide 1.4.6 (Entwicklungsstand; veröffentlicht ist die Vorabversion 1.4.5) · Glide-System V1.141.56 · Glide Shell 0.27.2 · Glide Bento 0.16.2 · Aufgabenformat 27

## 1. Revisions- und Herkunftskarte

| Bezugspunkt | Commit / Kennung | Rolle |
| --- | --- | --- |
| Veröffentlichte Vorabversion | Tag `v1.4.5` (`a3cb1fee`) | Aktuelle öffentliche Fassung (Shell `0.25.0`, Bento `0.13.0`), persönliche Abnahme offen |
| Vorherige Vorabversion | Tag `v1.4.1` (`effa859a`, Tree `599f3022`) | Öffentliche Referenz (Shell `0.23.2`, Bento `0.11.0`) |
| Glide `main` | `ef49ed26164dc6041202848429cd7e66904a89e1` | Aktueller `main`-Stand |
| Glide `entwicklung` | `c188fd30a1f13e284f2ec01469ad3bb91e52bd8c` | Einfrorene RC-1.4.5-Basis (`debb56f2`, PR #334) |
| D125-Ausgangsstand | `05af1e82e6ad32e49e02202ed291037e7ef1a60d` (Tree `07eeb3ce…`, Checkpoint `e47d0fe91edceb26…`) | Erster D125-Schnitt (`Shell 0.26.0`, `Bento 0.14.0`, `V1.141.48`) |
| Zurückgestellter Consumer-Stand | `d5694c40` / `4ca397f7` (`codex/freeze-145`, PR #332) | Historische Quelle der Consumer-Erweiterungen; PR #332 bleibt zurückgestellt |
| Konsolidierter Branch | `feat/d125-consumer-consolidation` | Zusammenführung D125 + Consumer-QA (`Shell 0.27.1`, `Bento 0.16.0`, `V1.141.50`, `QA 1.1.0`) |
| Produktiver Consumer-Pin (unverändert) | `93c5cccf56c69cf0a5bd62692c0d57c1dd23e16766f86de4f9da68c1bfa50503` (aus `e0ab6d03`) | Weiterhin gültig auf STEPS `main` und Chess & Chains `main` |

## 2. Wiederherstellungs- und Schutzinvarianten

- **Release 1.4.5 geschützt:** `entwicklung`, `main`, `codex/freeze-145`, PR #332/#334 und OneDrive bleiben unberührt.
- **Historische Checkpoints reproduzierbar:** `framework_checkpoint.py` prüft `scripts/qa/glide_layout_qa.py` revisionsgebunden (`QA_PFLICHT_AB_SHELL = (0, 27, 0)`), sodass `93bd1124`, `e9508757`, `e0ab6d03` und `05af1e82` unverändert reproduzierbar bleiben.
- **Offene Freigabe-Gates:** Vollständige Windows-/Linux-CI-Matrix, persönliche Sicht-/Skalierungsabnahme und ausdrückliche Owner-Freigabe für eine Consumer-Adoption.

Siehe [`CONSUMER_UEBERGABE_SHELL_0_27_0_BENTO_0_15_0.md`](CONSUMER_UEBERGABE_SHELL_0_27_0_BENTO_0_15_0.md) und [`CONSUMER_UEBERGABE_SHELL_0_25_0_BENTO_0_13_0.md`](CONSUMER_UEBERGABE_SHELL_0_25_0_BENTO_0_13_0.md).
