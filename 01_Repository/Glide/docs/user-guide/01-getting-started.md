# Getting started – Glide user guide

Status as of 01.01.2027 · Glide 1.4.6 (development state; the published prerelease is 1.4.5) · Task format 27

**Deutsch:** [Funktionen §1 Grundbegriffe](../20_FUNKTIONEN.md#1-grundbegriffe), [§2 Seitenleiste und Navigation](../20_FUNKTIONEN.md#2-seitenleiste-und-navigation), [§7 Startseite](../20_FUNKTIONEN.md#7-startseite) · [Guide contents](README.md) · Next: [Installation](02-installation.md)

> Controlled translation of the German function reference. If the texts differ, the German text applies. The interface is available in English; see [Interface language](README.md#interface-language).

Glide is a local desktop planner. Your tasks, pages, notes, pinboards and drawings live in one data folder on your computer. You need no account, internet connection or cloud service.

In the local Product Excellence build, Settings offers four interface text sizes, from Small to Very large. Medium remains the default.

## Content types

When you create something in Glide, you choose its type. The type cannot be changed later.

| Type | What it is |
|---|---|
| **Task list** | Items shown as a list, table or pinboard. A list created as a pinboard opens as a free canvas. |
| **Page** | A long document with real tasks inside. Pages have no sub-pages. |
| **Note** | Rich text with a task area above it. |
| **Drawing** | A pixel canvas of 16, 32, 64 or 128 cells per side. |
| **Gallery** | A collection of images stored as attachments. |

Folders come in three kinds: a normal **folder**, a **book** (new entries are pages) and a **notebook** (entries are sorted by their date). Subfolders inherit the kind of a book or notebook.

A list contains **items** of four kinds: **task**, **long text** (multi-line), **group** and **subheading**. Groups and subheadings structure a list. They have no planning fields and no checklist.

## Due date and planned day

Glide keeps two dates apart:

- The **due date** says when something must be finished.
- The **planned day** says when you intend to work on it.

A task can also have effort, tracked time, importance, labels, a color, a repeat rule, reminders, attachments and relations (**linked with**, **waiting for**). A checklist holds up to 50 steps of up to 200 characters each. Ticking a step does not complete the task.

New and renamed titles of lists, pages, notes, folders, templates and tasks are limited to 40 characters. A counter in the field shows how many characters are left.

## Undo, redo and trash

- Every action is one undo step, including imports, dragging and bulk changes. **Edit › Undo** or Ctrl/Cmd+Z.
- **Edit › Redo**, Ctrl/Cmd+Shift+Z (on Windows also Ctrl+Y) redoes up to 20 undone steps. Redo is kept only in memory. A new change or a restart clears it.
- Deleted content goes to the **Trash**. You can restore it there. The trash keeps up to 200 entries, newest first.

## Sidebar

The sidebar shows system rows: **Home**, **Today**, **Labels**, **Templates** and **Trash**. The **Inbox** row appears only when it has content. Below them are four sections in this order: **Pages**, **Lists**, **Notes** and **Drawings**. You can hide Pages, Notes and Drawings. Hidden content stays reachable under Lists.

- Drag entries to reorder them, or drop them onto a folder to move them in. Dragging an item onto **Today** plans it for the day shown.
- Alt+↑/↓ moves the selected row among its siblings, Alt+→ moves it into the folder above, Alt+← moves it up one level. Every move can be undone.
- Up to 20 pages can be **pinned** from their context menu.
- **View › Interface › Narrow sidebar** shows a 56 px icon strip instead of the trees; the sidebar button at the far right of the header cycles **expanded → compact → hidden → expanded**, and **Settings** lives in the fixed sidebar footer, **Edit › Settings** (macOS app menu), **Ctrl/Cmd+,**, and the compact mode menu.

## Home

**Home** shows Today, Quick capture, Active projects, the next seven days, recently edited items, pinned items and Knowledge by default. Today and Active projects use two columns when space permits. The grid uses one column below 616 px of content width, two from 616 px and three from 932 px. Your saved tile order, widths and hidden tiles carry over. Extra cards, including Gismo, gallery images, the pinboard preview and the AI workspace, are available in **Customize home**.

- **Today** shows scheduled work, open due items, overdue work and the available planning figures. **Active projects** shows up to three project folders with open tasks and links to the full overview.
- **Quick capture** opens the existing task capture form, with Inbox selected by default. **Knowledge** links to pages, notes and the document library. **Open calendar** in the week card opens the calendar.
- **Two columns** (development state 1.1.0, Glide Bento 0.2.0): in **Customize home**, a tile can span two of three columns at its place in the order (**Two columns**, back with **One column**). With two columns it spans the full width at its place, with one column it is normal. **Full width** still puts a tile above the grid.
- **Empty states** (development state 1.1.0): if all tiles are hidden, a card offers **Set up home …** and **Show default tiles**. Empty lists, Today, the page overview, boards and notebooks name their state and the next step; there is no first-run wizard or tour.
- **Customize home**, below the tiles, lets you drag, hide and resize tiles. **Settings › Appearance & Controls › Configure Home …** offers **Restore default**. Restoring defaults resets tile widths, order and visibility.
- After an update, a "New in Glide" card lists what changed in the last three versions with entries. **Help › About Glide › What's new** (under Settings › About this app) keeps the full history.
- **Gismo** is Glide's drawn companion. His mood mirrors your task collection, not you. Enable his tile in Customize home to see him on Home and in empty states.

## Search and the command palette

Ctrl/Cmd+O or the magnifier in the header opens search. It finds pages, items and actions. From two characters on, it also searches page and note text and descriptions. Case and the German umlaut spellings (ä/ae, ö/oe, ü/ue, ß/ss) are treated as equal. Type `>` to show only actions. Search is a palette of all app actions too.

## Project overview, gallery and ecosystem info (from source since 1.2.0)

- **View › Project overview …** opens a read-only Bento dashboard built from your real data: overall and per-project completion rates, knowledge-document counts (pages, notes, drawings and galleries), task status, open-task importance, a 56-day activity heatmap, upcoming deadlines and a sortable project table with completion and knowledge counts. Projects without tasks have no completion rate. Use **Refresh** after changes; the refreshed figures reflect the current state after Undo or Redo. Supports light/dark themes and keyboard navigation; press Escape to close.
- **Help › Component gallery …** shows 78 live UI examples (16 Shell + 62 Bento, including 55 compositions) with search and category filters. It is read-only and never changes your data.
- **Help › More programs …** opens Settings › More projects: other free ecosystem applications, listed offline from the bundled catalog. External links open only after you click them.
- **Help › About Glide** (or clicking the header logo) opens Settings › About this app with product details, the running app version, the MPL-2.0 licence and the active Glide Shell, Glide Bento, Python, Tk and OS versions. "Change data folder", "Use default folder" and "Open data folder" are in Settings › Data and storage.
- **Sidebar navigation locations:** Lists, pages, notes and drawings can be placed under a chosen navigation parent (`nav_parent_id`) in the sidebar without changing their content type; if a target folder is missing, they fall back visibly to their home folder.

## Where to go next

- [Install and start Glide](02-installation.md).
- [Create tasks and lists](03-tasks-and-lists.md).
- [Plan your day](04-day-planning.md).
