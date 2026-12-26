# SPDX-License-Identifier: MPL-2.0
"""Anzeige- und Bedienregeln für Palette, Hinweise, Termine und Tastenwege, ohne Tk oder Mutation."""
import re
import i18n as glide_i18n

LINK_PATTERN = re.compile(r'^(https?://|mailto:)[^\s]+$')
LINK_MAX_CHARS = 2048


class FieldMessage(str):
    """Fehlertext einer Eingabeprüfung, der weiß, zu welchem Feld er gehört.

    `field` ist das Eingabeelement selbst oder in Tk-freier Logik ein
    Schlüssel, den die Maske ihrem Feld zuordnet. Sonst ein gewöhnlicher Text.
    """

    def __new__(cls, text, field=None):
        message = super().__new__(cls, text)
        message.field = field
        return message


def problem_of(check, *values):
    """Der Grund, aus dem `check(*values)` die Eingabe ablehnt, sonst None."""
    try:
        check(*values)
    except (ValueError, OverflowError, OSError) as exc:
        return str(exc)
    return None


def link_problem(text):
    """Fehlertext für eine Adresse, die kein Link werden kann, sonst None."""
    text = text.strip()
    if LINK_PATTERN.match(text) and len(text) <= LINK_MAX_CHARS:
        return None
    return glide_i18n.t("ui.insert_link.please_enter_a_valid", 'Bitte eine gültige Web- oder E-Mail-Adresse eingeben.')


def palette_query(query):
    value = str(query or '').strip()
    return (value[1:].lstrip(), True) if value.startswith('>') else (value, False)


# B06 (15.10.2026): Ergänzende Bedienhinweise folgen einem gespeicherten
# Schalter in den Einstellungen statt einem „?“ je Ansicht. Vorgabe aus, wie
# bisher die eingeklappten Hinweise. Status- und Fehlermeldungen,
# Feldbeschriftungen und Hinweisblöcke in Seiten (D06) hängen nicht daran.
HINTS_SETTING = 'show_hints'
HINTS_DEFAULT = False
LEGACY_HINTS_SETTING = 'view_hints'

TRASH_EMPTY = 'Der Papierkorb ist leer.'
TRASH_EMPTY_HINT = 'Gelöschte Punkte, Listen und Ordner landen hier und bleiben wiederherstellbar.'


def hints_visible(settings, view=None, *, narrow=False, compact=False):
    """Ob ergänzende Hinweise erscheinen; `view` bleibt nur für ältere Aufrufer.

    Seit dem 02.11.2026 (Inhaberauftrag) weichen sie unabhängig vom Schalter
    ganz, sobald das Fenster so schmal ist, dass das Logo im Kopf weicht
    (`narrow`), und im Kompaktmodus (`compact`). Der Platz gehört dann dem
    Inhalt; der gespeicherte Schalter bleibt unverändert.
    """
    if narrow or compact:
        return False
    return (settings or {}).get(HINTS_SETTING) is True


def migrate_hint_setting(settings):
    """Übernimmt die frühere Wahl je Ansicht in den gemeinsamen Schalter.

    War vorher in mindestens einer Ansicht „?“ aufgeklappt, bleiben Hinweise
    sichtbar – jetzt in allen Ansichten. Sonst gilt die Vorgabe aus. Ein
    bereits gespeicherter Schalter hat Vorrang. Liefert ein neues Wörterbuch.
    """
    result = dict(settings or {})
    legacy = normalize_hints(result.pop(LEGACY_HINTS_SETTING, None))
    value = result.get(HINTS_SETTING)
    result[HINTS_SETTING] = value if type(value) is bool else (any(legacy.values()) or HINTS_DEFAULT)
    return result


def trash_empty_text(hints):
    """Leertext des Papierkorbs (B15): kurz, Ergänzung nur mit Hinweisen."""
    return f'{TRASH_EMPTY} {TRASH_EMPTY_HINT}' if hints else TRASH_EMPTY


def date_text(due, planned, due_symbol, plan_symbol):
    """Beide Felder bleiben auch am gleichen Tag eindeutig sichtbar."""
    return ' · '.join(value for value in
                    (f'{due_symbol} {due}' if due else '',
                     f'{plan_symbol} {planned}' if planned else '') if value)


def normalize_hints(value):
    if not isinstance(value, dict):
        return {}
    return {key: flag for key, flag in value.items()
            if isinstance(key, str) and len(key) <= 64 and type(flag) is bool}


# Zuletzt benutzte Ziele (KO06 seit 3.33.20): nur lokal, keine Einstellung in
# der Oberfläche. Höchstens fünf stehen vorn, der Rest in gewohnter Reihenfolge.
RECENT_LIMIT = 5


def remember_recent(recent, key, limit=RECENT_LIMIT):
    """`key` an den Anfang; Dubletten und ungültige Einträge entfallen."""
    vorher = list(dict.fromkeys(value for value in (recent if isinstance(recent, list) else [])
                                if isinstance(value, str) and value and value != key))
    return ([key] + vorher)[:limit] if isinstance(key, str) and key else vorher[:limit]


def recent_first(keys, recent, limit=RECENT_LIMIT):
    """Ziele in Anzeigereihenfolge: zuletzt benutzte (noch vorhandene) zuerst.

    Liefert (vorn, rest); beide zusammen enthalten jede Kennung aus `keys`
    genau einmal, `rest` in der ursprünglichen Reihenfolge.
    """
    vorhanden = list(keys)
    menge = set(vorhanden)
    vorn = []
    for value in recent if isinstance(recent, list) else []:
        if value in menge and value not in vorn:
            vorn.append(value)
        if len(vorn) >= limit:
            break
    return vorn, [value for value in vorhanden if value not in vorn]


# X11-Emacs-Kürzel in Listen (3.43.1): Tk legt unter X11 Strg+A/B/E/F/N/P,
# mit Umschalt erweiternd, auf dieselben virtuellen Ereignisse wie Pfeiltasten,
# Pos1 und Ende (tk.tcl, ::tk::EventMotifBindings). Die Treeview reagiert erst
# seit Tk 9.1 darauf; Strg+Umschalt+P setzte so die Auswahl eine Zeile höher,
# bevor Glides „Einplanen“ lief. Text- und Eingabefelder behalten die Kürzel.
NAVIGATION_EVENTS = frozenset(f'<<{name}>>' for name in (
    'PrevChar', 'NextChar', 'SelectPrevChar', 'SelectNextChar',
    'PrevLine', 'NextLine', 'SelectPrevLine', 'SelectNextLine',
    'LineStart', 'LineEnd', 'SelectLineStart', 'SelectLineEnd'))
EMACS_GUARD_MARK = '# Glide: Strg+Buchstabe bleibt Glide-Kürzel (X11/macOS)'
# Fenstersysteme, deren Navigationsereignisse Tk auch auf Strg+Buchstabe legt.
EMACS_GUARD_SYSTEMS = ('x11', 'aqua')


def emacs_guard_applies(windowing_system):
    """Ob Glide die Klassennavigation vor Strg+Buchstabe schützt.

    X11 und macOS (`aqua`) legen etwa <<SelectPrevLine>> auch auf Strg+Umschalt+P;
    seit Tk 9.1 bindet die Treeview daran. Unter Windows bleibt es bei Pfeiltasten.
    """
    return str(windowing_system or '') in EMACS_GUARD_SYSTEMS


def is_emacs_trigger(sequence):
    """Ob eine Tk-Sequenz Strg mit einem einzelnen Buchstaben ist, etwa <Control-P>.

    Umschalt und Feststelltaste dürfen dazukommen; Pfeil-, Pos1- und
    Endetasten (<Control-Left>, <Shift-Home>) zählen nicht.
    """
    text = str(sequence or '').strip()
    if not (text.startswith('<') and text.endswith('>')) or text.startswith('<<'):
        return False
    *modifiers, detail = text[1:-1].split('-')
    modifiers = {value for value in modifiers if value not in ('Key', 'KeyPress')}
    return ('Control' in modifiers and modifiers <= {'Control', 'Shift', 'Lock'}
            and len(detail) == 1 and detail.isalpha())


def emacs_guarded_events(class_events, event_sequences):
    """Navigationsereignisse einer Tk-Klasse, die auch ein Strg-Buchstabe auslöst.

    `class_events` sind die Ereignisse der Klassenbindung, `event_sequences`
    ordnet jedem virtuellen Ereignis seine Sequenzen zu (`event info`).
    """
    return sorted(event for event in set(class_events) if event in NAVIGATION_EVENTS
                  and any(is_emacs_trigger(sequence) for sequence in event_sequences.get(event, ())))


def guard_emacs_script(script):
    """Klassenbindung, die bei Strg+Buchstabe nichts tut und sonst unverändert wirkt.

    `%K` ist bei einem Tastendruck das Tastensymbol, beim unmittelbar erzeugten
    virtuellen Ereignis „??“. Kein `break`: Glides Kürzel an Fenster und
    Anwendung laufen danach wie unter Tk 9.0. Mehrfaches Anwenden ändert nichts.
    """
    text = str(script or '')
    if not text.strip() or text.startswith(EMACS_GUARD_MARK):
        return text
    return f'{EMACS_GUARD_MARK}\nif {{[string length %K] != 1}} {{\n{text}\n}}'


MODIFIER_KEYSYM_PREFIXES = ("Shift", "Control", "Alt", "Meta", "Super", "Hyper", "Command", "Option",
                            "Caps_Lock", "Num_Lock", "Scroll_Lock", "Mode_switch", "ISO_Level3_Shift")


def is_modifier_keysym(keysym):
    """Reine Modifikator- oder Feststelltaste: Sie bearbeitet nichts und löst keinen Bildlauf aus."""
    return str(keysym or "").startswith(MODIFIER_KEYSYM_PREFIXES)


def scroll_target(top, bottom, current, view, total, step, margin=8):
    """Zielposition (Bruchteil von `total`) eines Bildlaufbereichs, der `top`..`bottom` zeigen soll, oder `None`.

    Alle Angaben in Pixeln im Inhalt; `step` ist das Raster (`yscrollincrement`), auf das Tk jede
    Position rundet. Passt der Bereich nicht in die Ansicht, gewinnt die Unterkante.

    Die Zielposition liegt selbst auf dem Raster (oben abgerundet, unten aufgerundet), damit Tk sie
    nicht auf die falsche Seite rundet und die Unterkante teilweise verdeckt bleibt. Passt der Bereich
    nicht, entscheidet allein die Unterkante: Die Oberkante liegt dann zwischen zwei Rasterschritten,
    und die Oberkantenregel würde die Ansicht bei jedem weiteren Fokusereignis (unter Windows auch durch
    `focus_force`) um einen Schritt zurücksetzen.

    Auch das Ende des Inhalts ist auf das Raster aufgerundet (Tk lässt den Überstand zu): `total - view`
    selbst rundete Tk um bis zu einen halben Schritt nach oben, und die letzte Zeile blieb angeschnitten (HQA-028).
    """
    clipped = bottom - top > view - 2 * margin
    if clipped:
        top = bottom - (view - 2 * margin)
    if not clipped and top - margin < current:
        wanted = (int(top - margin) // step) * step
    elif bottom + margin > current + view:
        wanted = -(-int(bottom + margin - view) // step) * step
    else:
        return None
    total = max(1.0, float(total))
    last = max(0, -int((view - total) // step) * step)
    return max(0, min(wanted, last)) / total


def whole_steps(pixels, step):
    """(ganze Schritte, Rest in Pixeln) einer feinen Bildlaufgeste; der Rest zählt zur nächsten Meldung."""
    steps = int(pixels / step)
    return steps, pixels - steps * step


def rows_that_fit(count, step, available):
    """Zeilen einer Spalte aus `count` gleich hohen Teilen, mindestens eine; der Rest steht in weiteren Spalten."""
    return max(1, min(count, available // step))


def inner_scroll_consumes(widget, stops, own, step, scroll_types):
    """Ob ein verschachteltes Bildlaufelement das Mausrad selbst verbraucht.

    Läuft vom Ereignisziel aufwärts bis zu einem Element aus `stops`. Ein Element aus `scroll_types`
    außer `own` verbraucht das Rad, solange es sich in `step` (-1 aufwärts, 1 abwärts) noch bewegen lässt.
    """
    while all(widget is not stop for stop in stops):
        if isinstance(widget, scroll_types) and widget is not own:
            first, last = widget.yview()
            if (step < 0 and first > 0) or (step > 0 and last < 1):
                return True
        parent = widget.winfo_parent()
        if not parent:
            break
        widget = widget.nametowidget(parent)
    return False

