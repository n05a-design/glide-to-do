# SPDX-License-Identifier: MPL-2.0
"""Feldweises Zusammenführen einer Inspektoreingabe, ohne Tk oder Mutation.

Eine gehaltene Eingabefläche darf während einer Änderung nicht neu gebaut
werden. Unberührte Felder bewahren deshalb den frischen Bestandswert.
"""
import copy
from datetime import date, datetime
from dataclasses import dataclass
import i18n as glide_i18n


class ChangeRecord:
    """Gemeinsamer Ergebniszustand vorhandener Punkt-/Seitenleistenmutationen."""

    __slots__ = ('changed', 'focus_id', 'selection', 'saved', 'save_result', 'changed_ids', 'changed_lists', 'rolled_back')

    def __init__(self, selection):
        self.changed = False
        self.saved = None
        self.save_result = None
        self.focus_id = None
        self.selection = list(selection)
        self.changed_ids = set()
        self.changed_lists = set()
        self.rolled_back = None

    def mark(self, focus_id=None):
        self.changed = True
        if focus_id is not None:
            self.focus_id = focus_id
            self.changed_ids.add(focus_id)
        else:
            self.changed_ids.update(self.selection)

FIELDS = frozenset(("text", "kind", "importance", "color", "due", "due_time", "repeat", "labels",
                    "description", "attachments", "reminder", "planned_date", "estimated_minutes",
                    "checklist", "links", "blocked_by", "planned_time", "time_spent_minutes"))


FIELD_NAMES = {
    "text": "Titel", "kind": "Art", "importance": "Wichtigkeit", "color": "Farbe",
    "due": "Fälligkeit", "due_time": "Uhrzeit zur Fälligkeit", "repeat": "Wiederholung",
    "labels": "Labels", "description": "Beschreibung", "attachments": "Anhänge",
    "reminder": "Benachrichtigung", "planned_date": "Bearbeitungstag", "estimated_minutes": "Aufwand",
    "checklist": "Checkliste", "links": "Verknüpfungen", "blocked_by": "Voraussetzungen",
    "planned_time": "Geplante Uhrzeit", "time_spent_minutes": "Erfasste Zeit",
}


def creation_target(lists, identity, allowed_kinds):
    """Nach einer Dialog-/Snapshotgrenze genau die weiterhin gültige Zielliste."""
    matches = [entry for entry in lists if isinstance(entry, dict) and entry.get('id') == identity]
    if not isinstance(identity, str) or not identity or len(matches) != 1:
        return None
    entry = matches[0]
    if entry.get('archived') or entry.get('list_kind', 'tasks') not in allowed_kinds:
        return None
    return entry


def capture_targets(entries, inbox_id, *, active_list, active_folder, title, color):
    """Eindeutige Beschriftungen, Zielliste im aktiven Kontext, sonst Eingang."""
    choices, colors, project_lists = {}, {}, []
    for index, entry in enumerate(entries, 1):
        identity, name = entry["id"], title(entry)
        while name in choices:
            name += f" ({index})"
        choices[name], colors[name] = identity, color(entry) or "text"
        if active_folder is not None and entry.get("folder_id") == active_folder:
            project_lists.append(identity)
    preferred = project_lists[0] if len(project_lists) == 1 else active_list
    return choices, colors, preferred if preferred in choices.values() else inbox_id


def new_label_name(labels, name, *, max_labels, max_length):
    """Nach jeder Dialoggrenze am aktuellen Bestand prüfen, ohne Mutation."""
    if len(labels) >= max_labels:
        raise ValueError(glide_i18n.t("ui.create_label_interactively.at_most_labels_are", 'Es sind höchstens {max_labels} Labels möglich.', max_labels=max_labels))
    if not isinstance(name, str) or not name.strip():
        raise ValueError(glide_i18n.t("ui.rename_label.please_enter_a_name", "Bitte einen Namen eingeben."))
    name = name.strip()
    if len(name) > max_length:
        raise ValueError(glide_i18n.t("mod.task_editing.new_label_name.label_names_may_be", 'Labelnamen dürfen höchstens {max_length} Zeichen lang sein – so viel zeigt die Labelspalte einer Liste.', max_length=max_length))
    if any(str(label.get('name') or '').strip().casefold() == name.casefold() for label in labels):
        raise ValueError(glide_i18n.t("ui.rename_label.a_label_with_this", "Es gibt bereits ein Label mit diesem Namen."))
    return name


def label_name_problem(labels, name, *, max_labels, max_length):
    """Fehlertext für einen Labelnamen, sonst None; `labels` sind die übrigen Labels."""
    try:
        new_label_name(labels, name, max_labels=max_labels, max_length=max_length)
    except ValueError as exc:
        return str(exc)
    return None


def completed_ids(items, schedulable):
    """Erledigte Blätter zuerst; Gruppen und Eltern mit offenen Kindern bleiben."""
    removed = []

    def visit(values):
        kept = 0
        for item in values:
            children_kept = visit(item.get('children', []))
            if schedulable(item) and item.get('done') and not children_kept:
                removed.append(item['id'])
            else:
                kept += 1
        return kept

    visit(items)
    return tuple(removed)


def remove_planned(items, identities):
    """Eine tiefe Kopie; jeder entfernte Punkt genau einmal samt Herkunft.

    Kinder werden vor Eltern entnommen. Ein entfernter Elternpunkt darf seine
    bereits einzeln entnommenen Kinder nicht noch einmal im Payload enthalten.
    """
    selected, removed = set(identities), []

    def visit(values, parent_id=None):
        kept = []
        for index, item in enumerate(values):
            item['children'] = visit(item.get('children', []), item['id'])
            if item['id'] in selected:
                removed.append((item, parent_id, index))
            else:
                kept.append(item)
        return kept

    return visit(copy.deepcopy(items)), removed


def displaced_payloads(existing, incoming, limit):
    """Vom bestehenden Neueste-zuerst-Papierkorblimit verdrängte Payloads.

    `incoming` steht in Einfügereihenfolge, `existing` bereits neueste zuerst.
    Nur lesen; der Aufrufer ermittelt daraus erlaubte ID-Verluste des Wächters.
    """
    if type(limit) is not int or limit < 1:
        raise ValueError(glide_i18n.t("mod.task_editing.displaced_payloads.invalid_trash_limit", 'Ungültige Papierkorbgrenze.'))
    return list(incoming[:max(0, len(incoming)-limit)]) + list(existing[max(0, limit-len(incoming)):])


def batch_plan(items, operation, value=None, *, max_labels=50, max_estimated=60000):
    """Explizite Mehrfachänderung ohne Mutation; ein ungültiges Ziel stoppt alles.

    Hinzufügen/Entfernen sind idempotent. Unterschiedliche vorhandene Labels
    bleiben erhalten; der Aufrufer liefert ausschließlich reguläre Label-IDs.
    """
    if operation not in ('importance', 'label_add', 'label_remove', 'due', 'estimated_minutes'):
        raise ValueError(glide_i18n.t("mod.task_editing.batch_plan.unknown_bulk_action", 'Unbekannte Mehrfachaktion.'))
    if operation == 'importance' and (type(value) is not int or not 0 <= value <= 3):
        raise ValueError(glide_i18n.t("mod.task_editing.batch_plan.importance_must_be_between", 'Die Wichtigkeit muss zwischen 0 und 3 liegen.'))
    if operation.startswith('label_') and (not isinstance(value, str) or not value):
        raise ValueError(glide_i18n.t("mod.task_editing.batch_plan.no_valid_label_selected", 'Kein gültiges Label ausgewählt.'))
    if operation == 'due' and value is not None:
        try:
            valid = isinstance(value, str) and date.fromisoformat(value).isoformat() == value
        except ValueError:
            valid = False
        if not valid:
            raise ValueError(glide_i18n.t("mod.task_editing.batch_plan.the_due_date_must", 'Die Fälligkeit muss ein gültiges Datum im Format JJJJ-MM-TT sein.'))
    if operation == 'estimated_minutes' and value is not None:
        if type(value) is not int or not 1 <= value <= max_estimated:
            raise ValueError(glide_i18n.t("mod.task_editing.batch_plan.the_effort_must_be", 'Der Aufwand muss zwischen 1 und {max_estimated} ganzen Minuten liegen.', max_estimated=max_estimated))
    result = {}
    for item in items:
        identity = item.get('id')
        if not isinstance(identity, str) or not identity or item.get('done'):
            raise ValueError(glide_i18n.t("mod.task_editing.batch_plan.the_selection_no_longer", 'Die Auswahl enthält keine offene Aufgabe mehr.'))
        if operation == 'importance':
            if item.get('importance', 0) != value:
                result[identity] = {'importance': value}
            continue
        if operation in ('due', 'estimated_minutes'):
            changes = {}
            if item.get(operation) != value:
                if operation == 'due' and item.get('repeat'):
                    raise ValueError(glide_i18n.t("mod.task_editing.batch_plan.please_edit_the_due", 'Die Fälligkeit von Serien bitte einzeln bearbeiten; die Auswahl bleibt unverändert.'))
                changes[operation] = value
            if operation == 'due' and value is None and item.get('due_time'):
                changes['due_time'] = None
            if changes:
                result[identity] = changes
            continue
        labels = list(item.get('labels') or [])
        updated = [label for label in labels if label != value] if operation == 'label_remove' else labels[:]
        if operation == 'label_add' and value not in updated:
            if len(updated) >= max_labels:
                raise ValueError(glide_i18n.t("mod.task_editing.batch_plan.at_least_one_task", 'Mindestens eine Aufgabe hat bereits die maximale Anzahl Labels.'))
            updated.append(value)
        if labels != updated:
            result[identity] = {'labels': updated}
    return result


# Ein Datum und seine Uhrzeit sind eine gemeinsame Eingabe. Wiederholungen
# hängen an der Fälligkeit; getrennte zeitgleiche Änderungen nicht kombinieren.
GROUPS = (frozenset(("due", "due_time", "repeat")),
          frozenset(("planned_date", "planned_time")))


class Conflict(ValueError):
    def __init__(self, fields):
        self.fields = tuple(sorted(fields))
        super().__init__(glide_i18n.t("mod.task_editing.init.fields_changed_in_the", 'Zwischenzeitlich geänderte Felder: {join}', join=", ".join(FIELD_NAMES[key] for key in self.fields)))


@dataclass(frozen=True)
class Edit:
    details: dict
    changed: tuple
    baseline: dict


def merge(baseline, entered, current):
    """Drei vollständige Details-Snapshots, identischer Feldvertrag.

    Rückgabe baseline ist der tatsächlich in der UI stehende Eingabestand;
    sie darf nicht durch unsichtbare fremde Änderungen ersetzt werden.
    Geänderte gemeinsame Werte sind bereits aufgelöst und kein Konflikt.
    """
    for values in (baseline, entered, current):
        if not isinstance(values, dict) or set(values) != FIELDS:
            raise ValueError(glide_i18n.t("mod.task_editing.merge.incomplete_field_contract_of", "Unvollständiger Feldvertrag des Aufgabeneditors."))
    changed = tuple(sorted(key for key in FIELDS if baseline[key] != entered[key]))
    conflicts = {key for key in changed if current[key] != baseline[key] and current[key] != entered[key]}
    for group in GROUPS:
        edits = group.intersection(changed)
        concurrent = {key for key in group if current[key] != baseline[key] and current[key] != entered[key]}
        pending = {key for key in edits if current[key] != entered[key]}
        if concurrent and pending:
            conflicts.update(concurrent | pending)
    if conflicts:
        raise Conflict(conflicts)
    details = copy.deepcopy(current)
    details.update({key:copy.deepcopy(entered[key]) for key in changed})
    return Edit(details, changed, copy.deepcopy(entered))


def toggle_labels(assigned, identity, limit):
    """Labelzuweisung planen; None bei erreichtem Limit, ohne Seiteneffekte."""
    values = list(assigned or ())
    if identity in values:
        return [value for value in values if value != identity]
    if len(values) >= limit:
        return None
    return values + [identity]


def overview_change(item, field, value, *, normalize_date, normalize_importance, colors, schedulable):
    """Direkte Übersichtsfelder planen; Datumsarten bleiben unabhängig."""
    if field in ('due', 'planned_date'):
        normalized = normalize_date(value) if value else None
        if value and normalized is None:
            raise ValueError(glide_i18n.t("calendar.invalid_due", 'Das Fälligkeitsdatum ist ungültig.') if field == 'due' else glide_i18n.t("mod.task_editing.overview_change.the_planned_date_is", 'Das Bearbeitungsdatum ist ungültig.'))
        if field == 'planned_date' and not schedulable:
            return {}
    elif field == 'importance':
        normalized = normalize_importance(value)
    elif field == 'color':
        normalized = value if value in colors else None
    else:
        return {}
    return {field:normalized} if item.get(field) != normalized else {}


def sort_items(items, key, *, normalize_time, normalize_importance):
    """Stabile rekursive Sortierung erhält die ursprünglichen Punktobjekte."""
    if key not in ('due', 'importance', 'alpha'):
        return False
    before = tuple(map(id, items))
    if key == 'due':
        def order(item):
            try:
                parsed = datetime.strptime(item.get('due'), '%Y-%m-%d').date() if item.get('due') else None
            except ValueError:
                parsed = None
            time = normalize_time(item.get('due_time')) or ''
            return bool(item.get('done')), parsed is None, parsed or datetime.max.date(), time or '00:00'
    elif key == 'importance':
        def order(item):
            return bool(item.get('done')), -normalize_importance(item.get('importance', 0))
    else:
        def order(item):
            return str(item.get('text', '')).lower()
    items.sort(key=order)
    changed = before != tuple(map(id, items))
    for item in items:
        changed |= sort_items(item.get('children', []), key,
                              normalize_time=normalize_time, normalize_importance=normalize_importance)
    return changed
