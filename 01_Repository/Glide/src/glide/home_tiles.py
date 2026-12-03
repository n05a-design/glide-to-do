# SPDX-License-Identifier: MPL-2.0
"""Startseitenkacheln ohne Tk: Bestand, Standard, Sichtbarkeit und die zusammengeführte Kachel „Heute“."""

# (Schlüssel, Titel, Gewicht im Raster, volle Breite, Teil des Standards)
#
# D12 bleibt als historische Auswahl dokumentiert. Die Standardreihenfolge
# steht explizit unten; die Reihenfolge der Kennungen bleibt für Altprofile stabil.
DEFINITIONS = (
    ("start", "Hier starten – Schnellzugang, Planung und Begleiter", 3, True, True),
    ("clock", "Uhr, Datum und nächster Termin", 1, True, False),
    ("welcome", "Begrüßung, Tagesziel und Schnellzugriff", 3, True, False),
    # „Mein Tag“ und „Heute fällig“ standen bis 3.22
    # als zwei gleich aussehende Kacheln nebeneinander. Fachlich sind es
    # zwei Fragen – woran arbeite ich heute, und was muss heute fertig
    # sein –, aber zwei Kacheln beantworten sie schlechter als eine mit
    # zwei Abschnitten: Erst nebeneinander wird sichtbar, ob das eine zum
    # anderen passt. Seit D12 trägt sie auch Tagesziel und nächste Aufgabe.
    ("mascot", "Gismo – Begleiter", 1, False, False),
    ("today", "Heute – Tagesziel, nächste Aufgabe, eingeplant und fällig", 2, False, True),
    ("focus", "Nächste Aufgabe – der konkrete nächste Schritt", 2, False, False),
    ("week", "Die nächsten sieben Tage", 2, False, True),
    ("labels", "Labels im Bestand", 2, False, False),
    ("recent", "Zuletzt bearbeitet", 2, False, True),
    ("templates", "Mit einer Vorlage starten", 2, False, False),
    ("impulse", "Impuls für den Tag", 1, False, False),
    # Vier weitere Bausteine. Bis 3.23 gab es zehn
    # Kacheln, von denen sich sieben um dieselbe Frage drehten – was ist
    # offen. Die neuen beantworten andere: wann (Kalender), was ist liegen
    # geblieben (Verspätet), wie weit bin ich (Fortschritt) und woran
    # denke ich gerade (Pinnwände).
    ("calendar", "Kalendervorschau", 3, False, False),
    ("overdue", "Verspätet – was liegen geblieben ist", 2, False, False),
    ("progress", "Fortschritt heute und diese Woche", 2, False, False),
    ("boards", "Pinnwände", 2, False, False),
    # Die Pinnwand als Bild statt als
    # Zeile. Als optionale Karte bleibt die Bildvorschau verfügbar.
    ("boardpreview", "Pinnwand-Vorschau", 2, False, False),
    # 3.30: Zeichnungen als Bilder, angeheftete Seiten und Filter.
    ("drawings", "Zeichnungen", 2, False, False),
    ("gallery", "Galeriebilder", 2, False, False),
    ("pinned", "Angeheftet", 2, False, True),
    ("filters", "Angeheftete Filter", 2, False, False),
    ("stats", "Dein aktueller Bestand", 6, False, False),
    ("projects", "Aktive Projekte", 4, False, True),
    ("capture", "Schnellerfassung", 2, False, True),
    ("knowledge", "Wissensbereiche", 2, False, True),
    ("ai", "KI-Arbeitsbereich", 2, False, False),
)
KEYS = tuple(key for key, _titel, _gewicht, _breit, _standard in DEFINITIONS)
STANDARD = ("start", "today", "capture", "projects", "week", "recent", "pinned", "knowledge")
DEFAULT_SPANS = {"start": "double", "today": "double", "projects": "double"}
COMPACT = frozenset(("clock", "mascot", "capture", "impulse", "filters"))
# Kacheln, die nach dem Entstehen eigener Auswahlen hinzukamen – mit einer
# Marke je Generation wie `home_tiles_330` (3.30). Fehlt eine solche Kachel in
# einer gespeicherten Reihenfolge, kannte die Auswahl sie noch nicht: Sie wird
# dort genau einmal ausgeblendet, danach entscheidet die Person.
NEW_TILE_MARKERS = (
    ("home_tiles_gallery", ("gallery",)),
    ("home_tiles_work_dashboard", ("projects", "capture", "knowledge", "ai")),
    ("home_tiles_owner_phase3", ("start",)),
)

# B03 (15.10.2026, D50): Der Begleiter heißt fest Gismo und behält seine
# Spielereien. Wer ihn nicht möchte, blendet seine Kachel aus; damit steht er
# auch nicht neben Leerzuständen. Umbenennen und „Spielereien aus“ entfallen.
MASCOT_KEY = "mascot"
MASCOT_NAME = "Gismo"
RETIRED_MASCOT_SETTINGS = ("mascot_name", "mascot_playful")


def _known(values):
    result = []
    for key in values if isinstance(values, list) else ():
        if key in KEYS and key not in result:
            result.append(key)
    return result


def normalize(order, hidden, show_stats=True):
    """Bereinigt Reihenfolge und ausgeblendete Kacheln; liefert ``(order, hidden)``.

    Eine leere Reihenfolge heißt: Niemand hat die Startseite eingerichtet.
    Dann gilt der Standard – jede Kachel außerhalb davon ist aus. Eine
    gespeicherte Reihenfolge ist eine eigene Auswahl und bleibt unverändert.
    Ausdrücklich ausgeblendete Kacheln bleiben in jedem Fall aus.
    """
    order = _known(order)
    hidden = _known(hidden)
    if not order:
        hidden += [key for key in KEYS if key not in STANDARD and key not in hidden]
    if not show_stats and "stats" not in hidden:
        hidden.append("stats")
    return order, hidden


def ordered(order):
    """Alle Kacheln in gespeicherter Reihenfolge; unbekannte Namen fallen still heraus."""
    result = _known(order)
    if not result:
        result = list(STANDARD)
    return result + [key for key in KEYS if key not in result]


def effective_spans(order, spans):
    """Ergänzt Standardbreiten nur für die unpersonalisierte Ansicht."""
    effective = dict(DEFAULT_SPANS) if not _known(order) else {}
    effective.update(spans or {})
    return effective


def own_selection(order, hidden, key=None, hide=None):
    """Hält eine Änderung als eigene Auswahl fest; liefert ``(order, hidden)``.

    Bis 3.33.1 speicherte das Ein- und Ausblenden direkt auf der Startseite
    nur die ausgeblendeten Kacheln. Ohne gespeicherte Reihenfolge setzte der
    nächste Start den Standard wieder ein – eine eingeblendete Uhr war weg.
    """
    hidden = [value for value in _known(hidden) if value != key]
    if key in KEYS and hide:
        hidden.append(key)
    return ordered(order), hidden


def standard_selection():
    """Die Standardauswahl nach einem Zurücksetzen: ``(order, hidden)``."""
    return [], [key for key in KEYS if key not in STANDARD]


def today_sections(visible):
    """Was die Kachel „Heute“ zusätzlich zeigt, ohne andere sichtbare Kacheln zu doppeln."""
    visible = set(visible)
    return {"goal": "welcome" not in visible, "next": "focus" not in visible}


def hide_new_tiles_once(settings):
    """Blendet neue Kacheln in einer gespeicherten eigenen Auswahl genau einmal aus (B04).

    Ohne eigene Reihenfolge gilt der Standard, der die neue Kachel bereits
    enthält. Die Marke verhindert ein erneutes Ausblenden, nachdem die Person
    die Kachel eingeblendet hat. Liefert ein neues Wörterbuch.
    """
    result = dict(settings or {})
    for marke, schluessel in NEW_TILE_MARKERS:
        if result.get(marke) is True:
            continue
        ordnung = result.get("home_tile_order")
        if isinstance(ordnung, list) and ordnung:
            versteckt = list(result.get("home_tiles_hidden") or []) if isinstance(
                result.get("home_tiles_hidden"), list) else []
            for key in schluessel:
                if key not in versteckt and key not in ordnung:
                    versteckt.append(key)
            result["home_tiles_hidden"] = versteckt
        result[marke] = True
    return result


def retire_mascot_settings(settings):
    """Entfernt frühere Namens- und Abschaltwerte des Begleiters (B03).

    Ein gespeicherter Name oder „Spielereien aus“ aus 3.42.0 und früher wirkt
    nicht mehr; Sichtbarkeit steuert allein die Kachel. Liefert ein neues
    Wörterbuch, das Original bleibt unverändert.
    """
    result = dict(settings or {})
    for key in RETIRED_MASCOT_SETTINGS:
        result.pop(key, None)
    return result


def mascot_visible(hidden):
    """Gismo erscheint – auf der Startseite und neben Leerzuständen –, solange seine Kachel nicht ausgeblendet ist."""
    return MASCOT_KEY not in (hidden if isinstance(hidden, list) else [])
