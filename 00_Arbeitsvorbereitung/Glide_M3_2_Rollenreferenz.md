# Glide M3.2 – Rollenreferenz des Gestaltungsvertrags (D115 / D125)

Stand: 01.01.2027 · Glide 1.4.5, System V1.141.55 · Quelle: `glide_shell/design_contract.py` (Shell 0.27.2, `DESIGN_CONTRACT_VERSION = 2`), erzeugt aus dem Code; bei Abweichung gilt der Code. Diese Übersicht beschreibt **alle 55 definierten Rollen**. Bento projiziert sie auf 31 Tokennamen (`glide_bento/design_projection.py`), Werte identisch mit `DEFAULT_TOKENS`.

Skalierungsarten: `geometry` = Pixelwert, skaliert mit der Fenster-/Anzeigeskalierung des Hosts; `font` = Grundwert, Schriftstufe über `scaled_font_size`; `fixed` = skaliert nicht (Haarlinie, Fokusring).

| Rolle | Wert | Bedeutung | Skalierung | Ebene | Anwendung | Bento-Token | Beispiele |
|---|---|---|---|---|---|---|---|
| `space.hair` | 2 | Minimal vertical row breathing gap | geometry | shell | dense list row separation, tight inner trim | — | overview row pady, compact row breathing room |
| `space.inline` | 4 | Smallest gap between related elements on one line | geometry | shell | icon and text, chip and chip, counter beside a field | — | icon and label, title counter beside the input field |
| `space.tight` | 6 | Tight gap inside one group | geometry | shell | label and field, rows of one group | `header_icon_gap` | field label above its field, hint line below a field |
| `space.control` | 8 | Gap between controls of one bar | geometry | shell | action bars, field groups | `gap_compact`, `header_gap`, `footer_gap` | button next to button, header to body (gap_compact) |
| `space.group` | 12 | Gap between functional groups | geometry | shell | dialog and form groups, card to card (gap_default) | `gap_default` | input against list choice, cards of the start page |
| `space.section` | 16 | Gap between sections | geometry | shell | section to section, grid margin (gap_relaxed, grid_margin) | `gap_relaxed`, `grid_margin` | sections of a page, outer margin of the grid |
| `inset.workspace` | 22 / 10 | Outer margin of regular workspace (horizontal, vertical) | geometry | host | main workspace frame | — | ListApp WINDOW_PAD_X / WINDOW_PAD_Y |
| `inset.workspace_compact` | 10 / 10 | Outer margin of compact workspace (horizontal, vertical) | geometry | host | narrow/compact main workspace | — | ListApp COMPACT_WINDOW_PAD_X |
| `inset.dialog` | 24 / 18 | Outer margin of dialog content (horizontal, vertical) | geometry | shell | modal dialogs of the Glide surface; Ausnahme: dialogs with their own domain geometry | — | quick capture, settings dialog |
| `inset.card` | 18 / 15 | Card inner margin (D112) | geometry | bento | cards of the Bento start page; Ausnahme: compact cards use inset.card_compact | `card_padding_x`, `card_padding_y` | home card |
| `inset.card_compact` | 12 / 10 | Inner margin of compact cards (D112) | geometry | bento | compact cards | `card_compact_padding_x`, `card_compact_padding_y` | compact figure card |
| `inset.card_relaxed` | 24 / 18 | Relaxed inner margin of spacious cards | geometry | bento | spacious feature/about cards | — | relaxed card |
| `inset.field` | 12 / 6 | Inner text padding of single-line input fields | geometry | shell | standard entry and search fields | — | SearchField, padded_entry |
| `type.caption` | 9 | Additional note, source line | font | shell | counters, sources | `font_size_caption` | remaining-characters counter |
| `type.small` | 10 | Small helper text | font | shell | hints, messages | `font_size_small` | hint line |
| `type.body` | 12 | Running text and field content | font | shell | fields, lists, descriptions | `font_size_body` | input field |
| `type.subtitle` | 13 | Subtitle | font | shell | card subtitles | `font_size_subtitle` | card subtitle |
| `type.section` | 16 | Section and dialog title | font | shell | dialog titles, section heads | `font_size_title` | title of the quick capture |
| `type.title` | 22 | Page title | font | shell | page heads | `font_size_headline` | page title |
| `row.compact` | 28 | Minimum height of a compact list or system row | geometry | shell | compact overview lists (e.g. pages list), system navigation rows | `row_height_compact` | pages list row, system sidebar row |
| `row.navigation` | 30 | Minimum height of a regular navigation tree row | geometry | shell | sidebar navigation lists and folders | — | sidebar tree row |
| `row.standard` | 34 | Minimum height of a standard overview/list row | geometry | shell | notes, drawings and standard overview rows | — | notes list row, drawings list row |
| `row.task` | 36 | Minimum height of a task row | geometry | shell | task lists | `row_height_task` | task row |
| `row.table` | 38 | Minimum height of a dialog table row | geometry | shell | dialog tables | — | Dialog.Treeview row |
| `row.expanded` | 48 | Minimum height of a multi-line or expanded row | geometry | shell | two-line cards/rows with subtitle or secondary controls | — | two-line list row |
| `control.min_target` | 28 | Minimum interactive hit target height | geometry | shell | compact icon buttons, checkboxes, clickable rows | — | small ShellButton, compact favorite star |
| `control.action` | 32 | Height of an action surface on cards | geometry | bento | card actions | `action_button_height` | card button |
| `control.button` | 34 | Standard height of a secondary/medium button | geometry | shell | medium ShellButton, overview action buttons | — | ShellButton medium |
| `control.toolbar_button` | 38 | Height of an outer toolbar button | geometry | host | main window toolbar controls | — | content_toolbar button |
| `control.dialog` | 40 | Height of a dialog button | geometry | shell | dialog buttons; Ausnahme: the D32 control edge stays the upper limit | `dialog_button_height` | capture button |
| `control.field` | 42 | Minimum height of a single-line input field | geometry | shell | form entries, comboboxes, search fields | — | padded_entry, large ShellButton |
| `chrome.toolbar` | 38 | Standard height of a toolbar row | geometry | shell | main toolbar / action bar | — | WorkspaceHost actionbar |
| `chrome.header_max` | 128 | Maximum D32 header control edge at reference scaling | geometry | host | HeaderCard vertical limit (capped at 1/5 of window height) | — | D32_REFERENCE_EDGE |
| `chrome.footer` | 32 | Minimum height of footer status/settings bar | geometry | shell | window footer and sidebar settings footer | — | footer bar |
| `surface.card_min_height` | 80 | Minimum height of a content/board card | geometry | bento | pinboard and bento content cards | — | minimum card height |
| `width.control_min` | 28 | Minimum width of an interactive square control | geometry | shell | square icon buttons, hit targets | — | square icon button |
| `width.button_min` | 88 | Minimum width of a labelled button | geometry | shell | standard labelled action buttons | — | dialog button min width |
| `width.field_standard` | 240 | Standard width of a regular input field | geometry | shell | form fields and search inputs | — | standard form entry |
| `width.nav_compact` | 56 | Width of compact icon-only sidebar | geometry | shell | compact navigation rail | — | WorkspaceHost compact_width |
| `width.nav_regular` | 200 | Default width of regular expanded sidebar | geometry | shell | expanded navigation sidebar | — | WorkspaceHost sidebar_width |
| `width.card_min` | 300 | Minimum width of a Bento grid card | geometry | bento | responsive BentoGrid cards | `card_min_width` | BentoTokens.card_min_width |
| `width.dialog_min` | 360 | Minimum width/side of modal dialogs | geometry | shell | modal form dialogs | — | MIN_DIALOG_SIDE |
| `width.content_min` | 420 | Minimum width of primary list/overview content | geometry | host | overview sections and main content column | — | overview row button |
| `width.scrollbar_gutter` | 14 | Outer margin lane reserved for overlay scrollbar | geometry | shell | ThemedAutoScrollbar margin lane | — | scrollbar margin gutter |
| `width.scrollbar_min` | 8 | Minimum visible scrollbar thumb/lane width | geometry | shell | margin_scrollbar_geometry minimum width | — | scrollbar min width |
| `breakpoint.two_column` | 616 | Minimum grid width for two Bento columns | geometry | bento | 300 * 2 + 16 | `two_column_min_width` | BentoTokens.two_column_min_width |
| `breakpoint.three_column` | 932 | Minimum grid width for three Bento columns | geometry | bento | 300 * 3 + 16 * 2 | `three_column_min_width` | BentoTokens.three_column_min_width |
| `icon.default` | 16 | Default icon size | geometry | shell | icons beside text | `icon_size` | card icon |
| `radius.card` | 18 | Corner radius of cards | geometry | shell | cards | `card_radius` | home card |
| `radius.field` | 16 | Corner radius of input fields | geometry | shell | fields | `field_radius` | input field |
| `radius.button` | 10 | Corner radius of buttons | geometry | shell | buttons | `button_radius` | dialog button |
| `radius.badge` | 8 | Corner radius of small badges | geometry | shell | chips, badges | `badge_radius` | chip |
| `border.none` | 0 | No border | fixed | shell | surfaces without outline | — | flat field |
| `border.hairline` | 1 | Hairline | fixed | shell | outlines | `border_width` | card outline |
| `border.focus` | 2 | Focus ring | fixed | shell | keyboard focus | `focus_width` | focused button |

## Bewusst ausgeschlossen (`EXCLUDED`)

| Schlüssel | Grund |
|---|---|
| `null_spacing` | zero spacings are technical geometry, not a design value |
| `canvas_coordinates` | drawing, board and calendar coordinates are domain data |
| `scroll_regions` | scroll regions are computed at run time |
| `native_geometry` | menus, file dialogs and DPI metrics belong to the platform |
| `computed_widths` | dynamic column widths (today_columns, metadata widths) |
| `one_off_domain` | one-off domain metrics (image preview, pixel workshop) |
| `sidebar_geometry` | the sidebar follows D113 in glide_shell.workspaces |
| `home_grid_limits` | column thresholds of the start page stay in Bento |
