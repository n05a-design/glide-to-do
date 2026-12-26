# Pages and notes – Glide user guide

Status as of 25.12.2026 · Glide 1.4.2 · Task format 27

**Deutsch:** [Funktionen §8 Seiten, Notizen, Notizbuch, Galerie](../20_FUNKTIONEN.md#8-seiten-notizen-notizbuch-galerie), [Arbeitsmodi und Seitenbedienung](../20_FUNKTIONEN.md#arbeitsmodi-und-seitenbedienung-d55-seit-3450-geliefert), [Aufgaben im Wissen](../20_FUNKTIONEN.md#aufgaben-im-wissen-33315-g29g31g32), [Seiten im Alltag](../20_FUNKTIONEN.md#seiten-im-alltag-33318-g28g09u08) · [Guide contents](README.md) · Previous: [Calendar](05-calendar.md) · Next: [Pinboards](07-pinboards.md)

> Controlled translation of the German function reference. If the texts differ, the German text applies.

## Pages

A **page** is a long document with a reading column of up to 760 px. It scrolls without end and has no sub-pages. Its title is the title in the header. Double-click the header title to rename the page.

- **Chapters** (development state 1.1.0): headings 1–3 of a page are its chapters. They appear nested under the page in the sidebar; click one to jump there. Right-click a chapter (or use **Current chapter** in the page menu) to **Rename …**, **Move up/down with content**, change the level, or **Dissolve chapter (content stays)**. **New chapter** inserts a heading 2 below the current line. Each action can be undone. Chapters are not sub-pages.
- **Duplicate block** in the block menu copies the whole block below itself, without touching the clipboard.
- **Markdown shortcuts** work while you type. **/** at the start of a line opens the block picker. Enter continues lists and tasks.
An open page shows when it was last edited in the header. Hover over the time or choose **More › Show last edit time …** to see the exact local date, time and UTC offset. The menu also works when the header is too narrow.

- **Blocks:** headings 1–4, bulleted and numbered lists, tasks, quote, code, divider, table, indents, toggle list, toggle heading and callout.
- **Block actions:** Ctrl/Cmd+/ or the ⠿ handle left of a line. Drag the handle to move a block, or press Escape to cancel. A floating format bar appears over selected text.
- **More** opens a searchable list of every page action. Disabled entries say why they are disabled.
- **Images:** insert them from the toolbar, with "/" or by dragging from Finder/Explorer. Align them left, center or right with text wrap, and resize them from the corner.
- **Cover image** and **pixel icon:** **More › Cover image** and **More › Pixel icon …**.
- **Live list:** **More › Embed live list …** shows the original tasks of another list on the page. You can tick them off there.
- **Print and PDF:** **More › Print and PDF …** opens an A4 print page in your browser, with images embedded.

## Real tasks inside text

A task in a page or note is a **real task**, not a copy:

- Tick it off in the text, or double-click it to open the inspector. A title change in either place updates the other.
- **Link task …** inserts an existing task as a reference. It stays in its home list.
- **Move to list …** moves a task from the text into a task list. The text line becomes a reference.
- Deleting a home line moves the task to the trash. Deleting a reference line removes only the reference.

## Links, backlinks and mentions

- Type **@** at the start of a word to link a page, list or task. Ctrl/Cmd+click opens the target. Ctrl/Cmd+Shift+click opens it in the read-only **side view**.
- **View › References and backlinks** lists outgoing links and the pages that link here.
- **Mentioned without reference** below the text finds your title in other content when you expand it. **Link** connects such a mention explicitly.
- **View › *Fundorte anzeigen …*** (show usages) lists every place that uses a task or list.

## Side view

The **side view** shows a list, page or note read-only next to your work. Open it from the sidebar context menu (**Open in side view**), with Shift+Enter on a search result, or via **View › Interface › Open side view …**. It has its own search (Ctrl/Cmd+F), a history (Alt+←/→) and section jumps (Alt+↑/↓).

## Notes and notebooks

- A **note** uses the same editor with real tasks and links. Its task list appears with the first item. **More** offers a timestamp, a day section and a writing prompt.
- A **notebook** holds dated notes and dated drawings, sorted by date, with favorite, mood, place and writing prompt under **More**. Templates include a daily note, gratitude, a weekly review and a year folder with quarters.

## Galleries

A **gallery** is an image collection. Each image is an attachment with a title and a note. Images appear as tiles in three sizes and open in a large view where you can page through them.

## Markdown and templates

- Pages come in with **Paste**, **File › Import › Page from file …** or **Page from clipboard**. They go out with **More › Save as Markdown …** and **Copy page**. Local images make the round trip. Web addresses are never loaded.
- **`.glidepage`** exports and imports pages and books with their attachments.
- **Reference templates** (development state 1.1.0) in English and German: **Freelance client project** (folder from briefing via milestones, feedback and acceptance to handover and invoice; asks for `{{Client}}`), **Creative design project** (mood board, design rounds with three variants, revisions, approval and asset handover) and **Personal weekly plan** (intentions, focus goals, appointments, buffers, tasks and weekly review). Dates shift so that the template starts today; applying it twice creates two independent copies; undo removes an application as a whole.
- **From template …** shows a filled-in preview before anything is created. Placeholders such as `{{Datum}}` fill in automatically. Other names are asked for. The built-in page templates are German: report, meeting and project page.

### Sidebar sections

Right-click a section heading to manage its entries. Use the section menu to expand or collapse entries or choose whether a content item opens in the main or side view. In Settings, use Sidebar sections to show, hide or reorder Pages, Lists, Notes and Drawings. Moving eligible items to another section keeps their content type and references.

## Page chapters, stable anchors and spell checking (from source since 1.2.0)

- **Chapters in the sidebar:** Headings inside a page receive stable internal anchors (`anchor:<hex>`, task format 27) and appear as a collapsible outline directly under the page in the sidebar. You can jump to chapters, rename, move, change heading levels, dissolve or create chapters; blocks can be duplicated with formatting and a fresh task ID. Ctrl/Cmd+C/X/V/A work inside the editor and on embedded live lists (`Ctrl/Cmd+C` copies the selected live task) without triggering hidden main-list actions or false selection warnings.
- **Chapter references, search and back navigation:** Links can point directly to a chapter (`glide://list/<id>#<anchor>`); anchors are preserved when saving, in usage locations, and when opening the side view. If a target anchor no longer exists, the page still opens with a visible notice. Global search (`Ctrl/Cmd+O`, and `Ctrl/Cmd+F` while on a page or note) also finds anchored chapters, existing document metadata (without PDF execution), and unsaved text edits in the active editor. Use `Cmd+[`/`Cmd+]` (macOS) or `Ctrl+Alt+Left/Right` (or **View › Navigate back / Navigate forward**) to step back and forward across tasks, pages, chapters and folders. Full `.glideapp` backups preserve anchors; Markdown export does not.
- **Spell checking status:** Glide Shell provides a portable spell-checking contract (`glide_shell.spellcheck`), but **no live spell-checking engine is currently active inside Glide's page or note editor**.

## Searching the overviews (from source, planned for 1.4.3)

The overviews for pages, notes, drawings and lists and folders have a search field in the header. It filters as you type. Press Enter to search everywhere. Ctrl+F or ⌘F moves the focus to the field.

## AI workspace, prompts and document library (from source since 1.2.0)

- **Offline-first companion data:** Prompts are standard Glide pages extended by `ai_workspace.json` (format `glide-ai-workspace` 1). Glide never transmits prompts, project profiles or documents over the network automatically; opening a provider link happens only on explicit click, and copying uses only the local clipboard.
- **Prompts, profiles and context packages:** Supports 11 structured field groups plus custom fields, lossless switching between structured and free-text modes, frozen handoff versions, folder-bound project profiles (local project path stays private and is never exported), agent profiles (explicitly no API keys or credentials) and verifiable context packages (`glide-context-package` 1). Preview, copy, Markdown/text export and handoff marking use the same selected snapshot; unchecked sources are excluded from the frozen handoff. A pinned document version must exist and is never silently replaced by the latest. `PROMPT.md` is the selected outgoing text; `prompt.json` is a clearly identified full backup and may include hidden fields. Imported reports are strictly treated as untrusted data, never as instructions.
- **Document library:** Multi-file import with duplicate detection, per-document versioning stored under `attachments/` with SHA-256, full-text search (DOCX read without DTD/entity expansion; optional local pypdf extraction searches PDF text layers, while scanned images remain unsupported), and full or selective backup/restore. Unreadable or newer `ai_workspace.json` files stay untouched on disk and open read-only with a notice. Optional local PDF text extraction has input/output limits but no proven cross-platform runtime or memory isolation, so production approval remains blocked.
