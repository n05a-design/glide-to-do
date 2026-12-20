# SPDX-License-Identifier: MPL-2.0
"""Inhaltssuche ohne Tk, Datei-I/O oder dauerhaften Index (G14, erste Stufe)."""
import unicodedata


def _fold(value):
    """Gemeinsame Gleichheit: NFC, Groß/Klein, ä/ae, ö/oe, ü/ue, ß/ss.

    NFC zuerst, damit zerlegte Umlaute (``u`` + U+0308, etwa aus macOS-
    Dateinamen oder kopiertem Text) wie zusammengesetzte gefunden werden.
    """
    value = unicodedata.normalize('NFC', value).casefold()
    for original, replacement in (('ä', 'ae'), ('ö', 'oe'), ('ü', 'ue'), ('ß', 'ss')):
        value = value.replace(original, replacement)
    return value


def search_key(text):
    """Bestehende Suchsemantik: zusammenhängender Text, ae/oe/ue/ss, NFC."""
    return _fold(' '.join(str(text or '').split()))


def title_rank(text, key):
    value = search_key(text)
    if not key or value.startswith(key):
        return 0
    if any(word.startswith(key) for word in value.split()):
        return 1
    return 2 if key in value else None


def matching_templates(templates, query):
    """Titel, Beschreibung und enthaltene Titel durchsuchen; Bestandsreihenfolge bewahren."""
    words = search_key(query).split()
    def texts(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key in ("title", "text", "note", "description") and isinstance(child, str):
                    yield child
                elif isinstance(child, (dict, list)):
                    yield from texts(child)
        elif isinstance(value, list):
            for child in value:
                if isinstance(child, str):
                    yield child
                else:
                    yield from texts(child)
    return [template for template in templates
            if all(word in search_key(" ".join(texts(template))) for word in words)]


def list_content(entry):
    """Nur sichtbarer Text; keine IDs, Formatmarken, URLs oder Bildbytes."""
    document = entry.get('rich_note')
    return tuple(text for text in (
        entry.get('note'), document.get('text') if isinstance(document, dict) else None
    ) if isinstance(text, str) and text.strip())


def _normal(text):
    """Wie `search_key`, aber ohne Leerraum zu verändern."""
    return _fold(text)


def _original_index(plain, position):
    """Index des Originalzeichens, aus dem die normalisierte Position `position` stammt.

    Die Länge normalisierter Anfangsstücke wächst nie, wenn ein Zeichen
    hinzukommt (ä → ae, ß → ss, Ligaturen verlängern; ein Kombinationszeichen
    verschmilzt höchstens mit seinem Grundzeichen); deshalb genügt eine
    Halbierungssuche – in C statt Zeichen für Zeichen (P07, 3.34.0).
    """
    lo, hi = 0, len(plain)
    while lo < hi:
        mid = (lo + hi) // 2
        if len(_normal(plain[:mid + 1])) > position:
            hi = mid
        else:
            lo = mid + 1
    return lo


def content_excerpt(text, key, limit=100):
    """Kurzer Originaltext um den Treffer, auch bei Umlaut-Umschreibungen."""
    if not key or limit < 4:
        return ''
    plain = ' '.join(str(text or '').split())
    normal = _normal(plain)
    position = normal.find(key)
    match_len = len(key)
    if position < 0:
        words = key.split()
        if len(words) <= 1 or not all(word in normal for word in words):
            return ''
        candidates = [(normal.find(word), len(word)) for word in words]
        starts = [item[0] for item in candidates]
        ends = [item[0] + item[1] for item in candidates]
        position, match_len = min(starts), max(ends) - min(starts)
    if len(normal) == len(plain):
        first, last = position, position + match_len
    else:
        first = _original_index(plain, position)
        last = _original_index(plain, position + match_len - 1) + 1
    start = max(0, first - 24)
    end = min(len(plain), max(last, start + limit - 2))
    if end - start > limit - 2:
        start = first
        end = min(len(plain), start + limit - 2)
    return ('…' if start else '') + plain[start:end] + ('…' if end < len(plain) else '')


def match_content(title, texts, key):
    """Titel vor Inhalt; bei Inhaltstreffern ab zwei Zeichen mit Ausschnitt."""
    score = title_rank(title, key)
    if score is not None:
        return score, ''
    if len(key) >= 2:
        for text in texts:
            excerpt = content_excerpt(text, key)
            if excerpt:
                return 3, excerpt
    return None, ''


def match_spans(text, key, limit=500):
    """(Start, Ende) aller Vorkommen von `key` im Originaltext, als Zeichenpositionen.

    Dieselbe Gleichheit wie die Suche (NFC, Groß/Klein, ä/ae, ö/oe, ü/ue,
    ß/ss, Leerraum zusammengezogen), damit ein Treffer im Dokument genau dort
    markiert wird, wo die Suche ihn gefunden hat (G14h seit 3.34.0). Ein
    Grundzeichen und seine folgenden Kombinationszeichen gelten als eine
    Gruppe; ein Treffer schließt die Kombinationszeichen mit ein.
    """
    if not key:
        return []
    key = search_key(key)
    if not key:
        return []
    original = str(text or '')
    normal, starts, ends = [], [], []
    leer = False
    index, length = 0, len(original)
    while index < length:
        character = original[index]
        if character.isspace():
            if not leer:
                normal.append(' ')
                starts.append(index)
                ends.append(index + 1)
            leer = True
            index += 1
            continue
        leer = False
        end = index + 1
        while end < length and unicodedata.combining(original[end]):
            end += 1
        for teil in _fold(original[index:end]):
            normal.append(teil)
            starts.append(index)
            ends.append(end)
        index = end
    flach = ''.join(normal)
    spans = []
    position = flach.find(key)
    while position != -1 and len(spans) < limit:
        span = (starts[position], ends[position + len(key) - 1])
        if not spans or span != spans[-1]:
            spans.append(span)
        position = flach.find(key, position + max(1, len(key)))

    if spans:
        return spans

    words = key.split()
    if len(words) <= 1 or not all(word in flach for word in words):
        return []
    candidates = []
    seen_words = set()
    for word in words:
        if word in seen_words:
            continue
        seen_words.add(word)
        position = flach.find(word)
        while position != -1 and len(candidates) < limit:
            candidates.append((starts[position], ends[position + len(word) - 1]))
            position = flach.find(word, position + max(1, len(word)))
    candidates.sort()
    merged = []
    for start, end in candidates:
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged[:limit]


def format_quick_page_result(kind, holder, group, *, symbol, folder_titles,
                             archived, archived_template, icon=None):
    """Projiziert ein Seiten-, Listen- oder Ordnerobjekt in einen Schnellsuche-Eintrag."""
    path = " › ".join(folder_titles) if folder_titles else ""
    if archived:
        path = archived_template.format(wert=path + " · " if path else "")
    return {
        "group": group,
        "symbol": symbol,
        "title": str(holder.get("title") or ""),
        "path": path,
        "target": (kind, holder.get("id")),
        "icon": icon,
    }


def next_quick_row(rows, selection, step):
    """Bestimmt die nächste wählbare Zeile in der Schnellsuche."""
    if not rows:
        return None
    current = selection[0] if selection else rows[0]
    position = rows.index(current) if current in rows else 0
    return rows[max(0, min(len(rows) - 1, position + step))]


def chapter_hits(entry, key, group, path_title, outline_fn, symbol, path_template):
    """Kapitelüberschriften mit stabilem Anker als direkte Suchtreffer (P06)."""
    if len(key) < 2 or entry.get("archived"):
        return []
    if entry.get("list_kind") not in ("page", "note"):
        return []
    hits = []
    for chapter in outline_fn(entry) or ():
        if not getattr(chapter, "anchor", None):
            continue
        score, _excerpt = match_content(chapter.title, (chapter.title,), key)
        if score is None:
            continue
        hits.append((score, {
            "group": group,
            "symbol": symbol,
            "title": chapter.title,
            "path": path_template.format(path=path_title),
            "target": ("chapter", entry["id"], chapter.anchor),
        }))
    return hits


def document_metadata_hits(documents, key, group, folder_path_fn, symbol, path_template):
    """Sucht ausschließlich in gespeicherten Dokumentmetadaten (ohne PDF-/Datei-I/O)."""
    if len(key) < 2 or not isinstance(documents, dict):
        return []
    hits = []
    for doc_id, doc in documents.items():
        if not isinstance(doc, dict):
            continue
        title = str(doc.get("title") or "").strip()
        versions = doc.get("versions") or []
        latest = versions[-1] if versions and isinstance(versions[-1], dict) else {}
        filename = str(latest.get("filename") or "").strip()
        proj_path = folder_path_fn(doc.get("project")) if doc.get("project") else ""
        parts = [v.strip() for v in (doc.get("description"), doc.get("category"), filename, proj_path)
                 if isinstance(v, str) and v.strip()]
        combined = " ".join(p for p in (title, *parts) if p)
        texts = tuple(parts) + ((combined,) if combined else ())
        score, excerpt = match_content(title, texts, key)
        if score is None:
            continue
        ctx_parts = [p for p in (proj_path, filename, excerpt) if p]
        ctx = " · ".join(ctx_parts) if ctx_parts else title
        hits.append((score, {
            "group": group,
            "symbol": symbol,
            "title": title or filename or doc_id,
            "path": path_template.format(path=ctx),
            "target": ("document", doc_id),
        }))
    return hits


def merge_quick_results(pages, chapters, items, documents, actions, *, limit=60, key_fn=search_key):
    """Sortiert und begrenzt Schnellsuche-Ergebnisse deterministisch nach Gruppe."""
    pages_sorted = sorted(pages, key=lambda v: (v[0], key_fn(v[1]["title"])))
    chapters_sorted = sorted(chapters, key=lambda v: (v[0], key_fn(v[1]["title"])))[:6]
    page_cap = max(0, 30 - len(chapters_sorted))
    merged = [r for _s, r in pages_sorted[:page_cap] + chapters_sorted]
    if items:
        items_sorted = sorted(items, key=lambda v: v[0])
        merged.extend(r for _s, r in items_sorted[:15])
    if documents:
        docs_sorted = sorted(documents, key=lambda v: (v[0], key_fn(v[1]["title"])))
        merged.extend(r for _s, r in docs_sorted[:8])
    if actions:
        actions_sorted = sorted(actions, key=lambda v: v[0])
        merged.extend(r for _s, r in actions_sorted[:15])
    return merged[:limit]


def action_matches(action, key):
    """Aktion passt zur Anfrage: Bezeichnung, Pfad, Gruppe und lokalisierte Suchbegriffe (`keywords`).

    Mehrere Wörter müssen alle vorkommen, in beliebiger Reihenfolge und auch verteilt auf
    Bezeichnung und Suchbegriffe („Backup importieren“).
    """
    haystack = search_key(" ".join(str(action.get(name) or "") for name in ("label", "path", "group", "keywords")))
    if key in haystack:
        return True
    words = key.split()
    return len(words) > 1 and all(word in haystack for word in words)


def action_hits(entries, key, symbol, *, global_group, actions_only=False):
    """Filtert und bewertet Aktionen für die Schnellsuche."""
    if actions_only:
        return [
            {"group": action["group"], "symbol": symbol, "title": action["label"],
             "path": action["path"], "shortcut": action.get("shortcut", ""),
             "target": ("action", action)}
            for action in entries
            if not key or action_matches(action, key)
        ]
    scored = []
    for action in entries:
        score = title_rank(action["label"], key)
        if score is None and key in search_key(action["path"] + " " + action["group"]):
            score = 3
        if score is None and action_matches(action, key):
            score = 4
        if score is not None:
            scored.append((score, {
                "group": global_group, "symbol": symbol, "title": action["label"],
                "path": action["path"], "shortcut": action.get("shortcut", ""),
                "target": ("action", action),
            }))
    return scored


def item_hits(lists, key, *, is_archived_fn, walk_fn, normalize_fn, path_fn,
              group, symbol_done, symbol_open):
    """Sucht Aufgaben in aktiven Listen für die Schnellsuche."""
    if len(key) < 2:
        return []
    hits = []
    for entry in lists:
        if is_archived_fn(entry):
            continue
        for item in walk_fn(entry.get("items", [])):
            score, excerpt = match_content(item.get("text", ""), (item.get("description", ""),), key)
            if score is None:
                continue
            hits.append((score, {
                "group": group,
                "symbol": symbol_done if item.get("done") else symbol_open,
                "title": normalize_fn(item.get("text", "")),
                "path": path_fn(entry) + (" · " + excerpt if excerpt else ""),
                "target": ("item", entry.get("id"), item.get("id")),
            }))
    return hits


def quick_open_list_hits(lists, key, *, live_entry_id, live_doc, page_row_fn,
                         include_chapters, path_fn, outline_fn, page_group,
                         chapter_symbol, chapter_tpl):
    """Durchsucht Listen, Seiten, Notizen und deren Kapitel ohne Mutation."""
    pages, chapters = [], []
    for entry in lists:
        view_entry = ({**entry, "rich_note": live_doc}
                      if live_doc is not None and live_entry_id == entry.get("id") else entry)
        score, excerpt = match_content(view_entry.get("title", ""), list_content(view_entry), key)
        if score is not None:
            res = page_row_fn("list", view_entry, page_group)
            if excerpt:
                res["path"] = (res["path"] + " · " if res["path"] else "") + excerpt
                res["highlight"] = key
            pages.append((score, res))
        if include_chapters:
            chapters.extend(chapter_hits(
                view_entry, key, page_group, path_fn(view_entry),
                outline_fn, chapter_symbol, chapter_tpl,
            ))
    return pages, chapters


def quick_open_extra_pages(folders, views, saved_filters, key, *, page_row_fn,
                           page_group, view_path, filter_symbol, filter_path):
    """Ergänzt Ordner, Ansichten und gespeicherte Filter in der Schnellsuche."""
    pages = [(s, page_row_fn("folder", f, page_group))
             for f in folders if (s := title_rank(f.get("title", ""), key)) is not None]
    pages.extend((s, {"group": page_group, "symbol": sym, "title": t,
                      "path": view_path, "target": ("view", cmd)})
                 for t, sym, cmd in views if (s := title_rank(t, key)) is not None)
    pages.extend((s, {"group": page_group, "symbol": filter_symbol, "title": sv["name"],
                      "path": filter_path, "target": ("filter", sv["id"])})
                 for sv in saved_filters if (s := title_rank(sv.get("name", ""), key)) is not None)
    return pages
