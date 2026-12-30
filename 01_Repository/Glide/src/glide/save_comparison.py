# SPDX-License-Identifier: MPL-2.0
"""Gemeinsamer Vergleichsstand für Verlauf und erfolgreich gespeicherte Aktivität.

Ein Durchlauf je Aufgabenbaum. Teilbaum-Prüfsummen entstehen von unten nach
oben; ein Elternpunkt kodiert seine Kinder nicht noch einmal. Die Prüfsummen
leben nur im Arbeitsspeicher und gehören zu keinem Dateiformat.
"""
from dataclasses import dataclass, field
from collections import Counter
import hashlib
import json


@dataclass
class ListComparison:
    items: dict
    lists: dict
    list_signatures: dict
    item_signatures: dict
    parts: dict = field(default_factory=dict, compare=False)


def comparison_parts(entries, previous_parts, changed_ids):
    """Aktuelle Listen mit wiederverwendbarem Teilstand; doppelte IDs nie cachen."""
    entries = list(entries or ())
    previous_parts = previous_parts or {}
    ids = [entry.get("id") for entry in entries if isinstance(entry, dict)]
    duplicate_ids = {value for value, count in Counter(ids).items() if count > 1}
    for entry in entries:
        if isinstance(entry, dict):
            list_id = entry.get("id")
            part = (previous_parts.get(list_id)
                    if changed_ids is not None and list_id not in changed_ids
                    and list_id not in duplicate_ids else None)
            yield entry, part


def stamp_completion_times(entries, *, baseline, completed_at, schedulable):
    """Explizite Mutation vor dem Vergleich, einschließlich verborgener Kinder."""
    before = baseline.get("items", {}) if isinstance(baseline, dict) else {}

    def walk(points):
        for item in points or ():
            if isinstance(item, dict):
                stamp_done_time(item, before, completed_at, schedulable)
                walk(item.get("children"))

    for entry in entries or ():
        if isinstance(entry, dict):
            walk(entry.get("items"))


def prepare_save_comparison(entries, *, baseline, completed_at,
                            previous_parts=None, changed_ids=None, **options):
    """Speichervorbereitung: erst Abschlussdaten übernehmen, dann rein vergleichen.

    Nur neu zu lesende Listen ändern; derselbe Scope wie beim Teilvergleich.
    Der lesende compare_lists-/prepare_comparison-Vertrag hat keine Mutationsoption.
    """
    entries = list(entries or ())
    for entry, part in comparison_parts(entries, previous_parts, changed_ids):
        if part is None:
            stamp_completion_times([entry], baseline=baseline, completed_at=completed_at,
                                   schedulable=options["schedulable"])
    return prepare_comparison(entries, previous_parts=previous_parts,
                              changed_ids=changed_ids, **options)


def prepare_comparison(entries, *, previous_parts=None, changed_ids=None, **options):
    """P08b: deklarierte Listen neu lesen, sonst vollständig vergleichen.

    Der Aufrufer übernimmt parts erst nach erfolgreichem Schreiben. None als
    Änderungsmenge bedeutet Vollvergleich; neue Listen werden immer gelesen.
    Die Reihenfolge bleibt die aktuelle Modellreihenfolge, auch bei Löschen
    oder Verschieben. Die Daten und Vergleichswerte werden nicht verändert.
    """
    result = ListComparison({}, {}, {}, {})
    for entry, part in comparison_parts(entries, previous_parts, changed_ids):
        list_id = entry.get("id")
        if part is None:
            part = compare_lists([entry], **options)
        for name in ("items", "lists", "list_signatures", "item_signatures"):
            getattr(result, name).update(getattr(part, name))
        result.parts[list_id] = part
    return result


def history_value(item, field):
    """Der bestehende Verlaufsvertrag, ohne Tk oder Zugriff auf Nutzerdaten."""
    value = item.get(field)
    if field == "labels":
        return tuple(sorted(entry for entry in value or () if isinstance(entry, str)))
    if field == "attachments":
        return len(value) if isinstance(value, list) else 0
    if field == "description":
        text = str(value or "")
        return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16] if text else ""
    if isinstance(value, (dict, list)):
        if not value:
            return "{}" if isinstance(value, dict) else "[]"
        return json.dumps(value, sort_keys=True, ensure_ascii=False)
    return value


def tree_signature(value, child_key, children):
    """JSON-Inhalt vergleichen, mit bereits berechneten Kind-Prüfsummen.

    Schlüsselreihenfolge ist wie bisher bedeutungslos, Feld-/Arrayreihenfolge
    und JSON-Typen bleiben unterscheidbar. Fehlendes children/items und eine
    leere Liste unterscheiden sich ebenfalls. Andere Felder werden vollständig
    kodiert, auch solche, die der Verlauf nicht beobachtet.
    """
    raw_children = value.get(child_key)
    if isinstance(raw_children, (list, tuple)):
        own = value.copy()
        own.pop(child_key, None)
        digest = hashlib.sha256(json.dumps(own, sort_keys=True, ensure_ascii=False,
                                         separators=(",", ":")).encode("utf-8"))
        # Eigene JSON-Daten enden vor einem separaten, längenkodierten Teil.
        # Jeder Kind-Digest ist genau 32 Bytes lang.
        digest.update(b"\x00children\x00" + len(children).to_bytes(8, "big"))
        for child in children:
            digest.update(child)
        return digest.digest()
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")).encode("utf-8")).digest()


def stamp_done_time(item, before, completed_at, schedulable):
    """Beim ersten Erledigen datieren; alte Abschlüsse nicht nachdatieren."""
    if item.get("done"):
        if not item.get("done_at") and schedulable(item):
            previous = before.get(item.get("id"))
            if not (previous and previous.get("werte", {}).get("done")):
                item["done_at"] = completed_at
    elif item.get("done_at"):
        item["done_at"] = None


def compare_lists(entries, *, item_fields, schedulable, drawing_hash, include_edits=True):
    """Neue Vergleichswerte ohne Cache nach Objektidentität aufbauen.

    Der Vergleich verändert keine Aufgaben. include_edits=False spart sämtliche
    Aktivitäts-Prüfsummen. Der Aufrufer übernimmt sie erst nach erfolgreichem
    Dateischreiben; nach Undo/Import wird jeder ersetzte Baum neu gelesen.
    """
    result = ListComparison({}, {}, {}, {})
    plain_fields = tuple(f for f in item_fields if f not in ("labels", "attachments", "description"))
    has_labels = "labels" in item_fields
    has_attachments = "attachments" in item_fields
    has_description = "description" in item_fields
    scalar_types = (str, int, float, bool)

    def walk(points, list_id, title, parent_id, visible=True):
        signatures = []
        for item in points or ():
            if not isinstance(item, dict):
                if include_edits:
                    signatures.append(hashlib.sha256(json.dumps(
                        item, sort_keys=True, ensure_ascii=False,
                        separators=(",", ":")).encode("utf-8")).digest())
                continue
            item_id = item.get("id")
            valid = visible and isinstance(item_id, str) and bool(item_id)
            if valid:
                item_get = item.get
                werte = {}
                for field in plain_fields:
                    val = item_get(field)
                    if val is None or type(val) in scalar_types:
                        werte[field] = val
                    elif isinstance(val, dict):
                        werte[field] = json.dumps(val, sort_keys=True, ensure_ascii=False) if val else "{}"
                    elif isinstance(val, list):
                        werte[field] = json.dumps(val, sort_keys=True, ensure_ascii=False) if val else "[]"
                    else:
                        werte[field] = val
                if has_labels:
                    lbls = item_get("labels")
                    werte["labels"] = tuple(sorted(e for e in lbls if isinstance(e, str))) if lbls else ()
                if has_attachments:
                    att = item_get("attachments")
                    werte["attachments"] = len(att) if isinstance(att, list) else 0
                if has_description:
                    desc = item_get("description")
                    if desc:
                        text = str(desc)
                        werte["description"] = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16] if text else ""
                    else:
                        werte["description"] = ""
                result.items[item_id] = {
                    "list": list_id, "list_title": title, "parent": parent_id,
                    "text": str(item_get("text") or ""),
                    "werte": werte,
                }
            children = walk(item.get("children"), list_id, title, item_id, valid)
            if include_edits:
                signature = tree_signature(item, "children", children)
                signatures.append(signature)
                if schedulable(item):
                    result.item_signatures[item["id"]] = signature
        return signatures

    for entry in entries or ():
        if not isinstance(entry, dict):
            continue
        list_id = entry.get("id")
        valid = isinstance(list_id, str) and bool(list_id)
        title = str(entry.get("title") or "")
        if valid:
            result.lists[list_id] = {
                "title": title, "folder": entry.get("folder_id"),
                "note": history_value(entry, "rich_note"), "kind": entry.get("list_kind"),
                "drawing": drawing_hash(entry), "references": history_value(entry, "references"),
                "page_features": (history_value(entry, "live_lists"), history_value(entry, "cover")),
            }
        children = walk(entry.get("items"), list_id, title, None, valid)
        if include_edits:
            result.list_signatures[entry["id"]] = tree_signature(entry, "items", children)
    return result
