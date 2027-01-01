# Installation – Glide user guide

Status as of 01.01.2027 · Glide 1.4.6 · Task format 27

**Deutsch:** [Funktionen – Eigenständiger Start](../20_FUNKTIONEN.md#eigenständiger-start-3450), [§13 Bekannte Grenzen](../20_FUNKTIONEN.md#13-bekannte-grenzen), [technischer Schnellstart](../../README.md#schnellstart-aus-dem-quellstand) · [Guide contents](README.md) · Previous: [Getting started](01-getting-started.md) · Next: [Tasks and lists](03-tasks-and-lists.md)

> Controlled translation of the German function reference. If the texts differ, the German text applies.

## Public prerelease downloads

Glide 1.4.5 is available as a **public, unsigned prerelease** on [GitHub Releases (v1.4.5)](https://github.com/n05a-design/glide-to-do/releases/tag/v1.4.5). Every package is attached to that page together with its SHA-256 checksum. Personal acceptance testing is still pending, so back up your data before you install or update. Choose the file that matches your system:

| Platform | Package on the release page | What it does |
|---|---|---|
| **Windows 10/11 (x64)** | Installer (`.exe`) | Setup wizard: installs to `%LOCALAPPDATA%\Programs\Glide` and offers a Start menu entry |
| **Windows 10/11 (x64)** | Portable archive (`.zip`) | Unzip and run `Glide.exe` directly |
| **macOS (Apple Silicon, arm64)** | Disk image (`.dmg`) | Drag `Glide.app` into `/Applications` |
| **macOS (Apple Silicon, arm64)** | Archive (`.tar.gz`) | The same app as a plain archive |
| **Agent Skill** | Skill archive (`.zip`) | Document exchange skill for AI agents |
| **Linux and Intel Macs** | No ready-made package | [Run from source](#run-from-source-macos-windows-linux) |

The Windows and macOS packages bundle Python, Tk, fonts and all required libraries. You only need your own Python installation if you run Glide from source.

### macOS Gatekeeper notes

The macOS app is not signed with an Apple Developer ID and not notarized by Apple. It only carries an ad-hoc signature. macOS Gatekeeper therefore blocks the first launch until you allow it. Compare the [checksum](#checksum-verification-sha-256) first.

1. **Recommended System Settings path (Standard macOS flow):**
   - Attempt to open `Glide.app`. When the warning appears, click **Cancel**.
   - Open **System Settings › Privacy & Security** (*Systemeinstellungen › Datenschutz & Sicherheit*).
   - Scroll down to the **Security** section where a notification states: *"Glide.app was blocked from use because it is not from an identified developer."*
   - Click **Open Anyway** (*Dennoch öffnen*) and confirm with your password or Touch ID.
2. **Targeted Terminal command (Advanced users):**
   - If preferred, you can explicitly remove only the quarantine flag from the application bundle after moving it to `/Applications`:
     ```bash
     xattr -d com.apple.quarantine /Applications/Glide.app
     ```
   - *Note:* Do not run broad recursive commands like `xattr -cr`, which strip all extended attributes; `xattr -d com.apple.quarantine` targets solely the downloaded quarantine attribute.

### Windows SmartScreen notes

The Windows packages are not signed. Windows Defender SmartScreen may therefore display an "Unknown publisher" (*Der Computer wurde durch Windows geschützt*) prompt. Compare the [checksum](#checksum-verification-sha-256) first.
1. In the SmartScreen dialog, click **More info** (*Weitere Informationen*).
2. The publisher is listed as unknown. Check that the file name matches the package you downloaded.
3. Click **Run anyway** (*Trotzdem ausführen*).

### Checksum verification (SHA-256)

Each package on the release page has a companion file with the same name plus `.sha256`. It contains the expected SHA-256 value. Download both files into the same folder. Replace `PACKAGE` below with the name of the file you downloaded.

**Windows (PowerShell):**
```powershell
Get-FileHash -LiteralPath ".\PACKAGE" -Algorithm SHA256
Get-Content -LiteralPath ".\PACKAGE.sha256"
```

**macOS (Terminal):**
```bash
shasum -a 256 -c "PACKAGE.sha256"
```

**Linux (Terminal):**
```bash
sha256sum -c "PACKAGE.sha256"
```

On Windows, compare the two values; upper and lower case do not matter. On macOS and Linux, the command reports `OK`. A matching value shows that your download is complete and identical to the file on the release page. It does not replace a code signature. If the values differ, do not open the file. Delete it and download it again from the [v1.4.5 release page](https://github.com/n05a-design/glide-to-do/releases/tag/v1.4.5).

## Detailed installation paths

### 1. Windows setup wizard (`.exe`)
- **Architecture:** 64-bit Windows (x64 / AMD64 / Intel 64). Windows 10 (version 1809+) or Windows 11.
- **Prerequisites:** None. Bundles Python 3.14, Tk, typography, and libraries. No administrator privileges required.
- **Installation:** Run the setup executable. By default, it installs into `%LOCALAPPDATA%\Programs\Glide` (per-user, non-admin). It adds an entry to the Windows Start menu and creates an uninstaller.
- **First Launch:** Launch from Start menu or desktop shortcut. Handle the SmartScreen prompt as described above.
- **Updating:** Download the new setup version and run it. It replaces the program files. Your content is stored separately, but make a [backup](10-backups.md) first.
- **Uninstallation:** Use **Windows Settings › Apps › Installed apps** and choose **Uninstall**. All program binaries are removed; your user workspace in `%APPDATA%\Glide` remains untouched.
- **Limitations:** 32-bit Windows and Windows on ARM (native arm64) are not supported by the x64 binary.

### 2. Windows portable archive (`.zip`)
- **Architecture:** 64-bit Windows (x64).
- **Prerequisites:** None.
- **Installation:** Unzip the archive to any desired location (e.g. `C:\Tools\Glide` or an external drive).
- **First Launch:** Double-click `Glide.exe`.
- **Updating:** Overwrite the application directory with the files from the newer `.zip` archive.
- **Uninstallation:** Delete the extracted directory.
- **Limitations:** Does not register Start menu entries or file type associations automatically.

### 3. macOS disk image (`.dmg`)
- **Architecture:** Apple Silicon (arm64, M1/M2/M3/M4). macOS 13 (Ventura), macOS 14 (Sonoma), or macOS 15 (Sequoia).
- **Prerequisites:** Apple Silicon Mac.
- **Installation:** Double-click the downloaded `.dmg` file to mount the disk image. Drag `Glide.app` into `/Applications`.
- **First Launch:** Open `/Applications/Glide.app`. On the Gatekeeper prompt, follow the System Settings flow or run `xattr -d com.apple.quarantine /Applications/Glide.app`.
- **Updating:** Mount the new `.dmg`, drag `Glide.app` into `/Applications`, and select **Replace**.
- **Uninstallation:** Drag `/Applications/Glide.app` to the Trash. User data in `~/Library/Application Support/Glide` is preserved.
- **Limitations:** Intel Macs (x86_64) require running from source with Python.

### 4. macOS archive (`.tar.gz`)
- **Architecture:** Apple Silicon (arm64).
- **Installation:** Double-click the archive in Finder, or extract it with `tar -xzf` followed by the file name.
- **First Launch:** Run `open Glide.app` or `./Glide.app/Contents/MacOS/Glide`. Gatekeeper notes apply as above.
- **Uninstallation:** Delete the extracted bundle.

### 5. AI agent skill (`.zip`)
- **Purpose:** Document-based AI agent exchange skill conforming to the open Agent Skills standard.
- **Compatible Agents:** Google Antigravity, OpenAI Codex / ChatGPT, Claude Code, Gemini CLI.
- **Installation:** Unzip the skill package into your agent skill directory (e.g. `.agents/skills/glide-to-do/` or `.claude/skills/glide-to-do/`).
- **Capabilities:** Enables agents to create structured project plans, task collections, notes, and pixel stamps directly formatted as `.glideexchange` and Markdown files matching task format 27.
- **Validation:** Test agent output files locally using `python3 -B tests/tools/ki_ausgabe.py <FILE>`.

## Run from source (macOS, Windows, Linux)

Requirements:

- Python **3.14 with Tk 9** is recommended. Python 3.12/3.13 and Tk 8.6 start with known limitations.
- Standard library only; no extra pip dependencies required for core usage.
- Optional: `tkinterdnd2` for native drag and drop.

From the repository root:

```bash
cd 01_Repository/Glide
python3 src/glide/app.pyw
```

On Windows: `python src\glide\app.pyw`. Keep the resources in `src/glide/resources` next to the application.

## Window size

The main window needs at least **860 × 700 px**. On smaller screens it shrinks to fit the available space. Compact mode (**View › Compact mode**, Ctrl/Cmd+Shift+K) works down to **480 × 560 px**. In small windows, controls that do not fit move into the "⋯" button, the context menu, the menu bar or a shortcut. They are never squeezed or cut off.

## Your data folder

Glide stores your content outside the program folder:

| Platform | Default data folder |
|---|---|
| Windows | `%APPDATA%/Glide` |
| macOS | `~/Library/Application Support/Glide` |
| Linux | `$XDG_DATA_HOME/Glide`, otherwise `~/.local/share/Glide` |

**Settings › Data & Storage** (also **File › *Datenablage* › *Datenordner wechseln …***) moves to another folder. **File › *Datenablage* › *Wo liegen meine Daten?*** shows the current folder. The new folder must be empty, or it must already contain a Glide collection. If a folder you chose is not reachable when Glide starts, for example because an external drive is not mounted, Glide shows the path and quits safely without creating or deleting anything. Details: [backups](10-backups.md) and [data and migration (German)](../06_DATA_BACKUP_MIGRATION.md#ablage).

Updating or uninstalling Glide does not remove your content. Make a [backup](10-backups.md) before every update. Going back to an older version is not guaranteed to work.

## Trying Glide safely

To explore Glide with synthetic data without touching your personal workspace, use the [showcase (German)](../../../../05_Probelisten_Testdaten/Showcase/README.md). It uses its own separate data folder.
