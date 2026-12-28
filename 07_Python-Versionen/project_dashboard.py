# SPDX-License-Identifier: MPL-2.0
"""Projektübersicht aus echten Glide-Daten, ohne Tk (Ecosystem E04).

Ein Projekt ist ein oberster Ordner mit allen Unterordnern; Aufgaben sind die
Punkte der Aufgabenlisten darin (Seiten, Notizen, Zeichnungen zählen nicht).
Berechnet werden nur Werte mit belastbarer Grundlage im Datenmodell:
offen/erledigt (`done`), überfällig und anstehend (`due` gegen das heutige
Datum), Erledigungen je Tag (`done_at`) und Verteilung nach Wichtigkeit
(`importance`). Auslastung und Abhängigkeiten werden bewusst nicht berechnet:
Das Datenmodell hat dafür keine verlässliche Grundlage.

`summary(lists, folders, today, days=56, horizon=30)` liefert ein Wörterbuch
mit `projects` (je Projekt: id, title, open, done, overdue, next_due), `totals`,
`completions` (ISO-Datum → Anzahl, nur Tage mit Erledigungen im Zeitraum),
`due_soon` (Liste von (project id, item id, title, Tage bis Fälligkeit)),
`importance` (Stufe → offene Anzahl) und `week` (erledigt in den letzten 7
Tagen und in den 7 Tagen davor). Je Projekt enthält die Projektion zusätzlich
`status` und `next_action`; beide werden aus den aktuellen Aufgabenfeldern
abgeleitet und führen keine persistierten Zusatzwerte ein.
"""
from __future__ import annotations

import datetime as dt
from heapq import nsmallest

TASK_KINDS = (None, "", "tasks")
KNOWLEDGE_KINDS = {"page": "pages", "note": "notes", "drawing": "drawings", "gallery": "galleries"}
NO_PROJECT = "__none__"
_IMPORTANCE_MAP = {
    3: "high", "3": "high", "high": "high", "hoch": "high",
    2: "medium", "2": "medium", "medium": "medium", "mittel": "medium",
    1: "low", "1": "low", "low": "low", "niedrig": "low",
    0: "none", "0": "none", "none": "none", "keine": "none", "": "none",
}


def _importance_key(value):
    """Normalisiert Glides Ganzzahl- und Text-Wichtigkeit auf high/medium/low/none."""
    if value is None or isinstance(value, bool):
        return "none"
    if isinstance(value, int):
        return _IMPORTANCE_MAP.get(value, "none")
    if isinstance(value, str):
        return _IMPORTANCE_MAP.get(value.strip().casefold(), "none")
    return "none"


def _date(value):
    try:
        return dt.date.fromisoformat(str(value)[:10])
    except (TypeError, ValueError):
        return None


def _root(folder_id, parents):
    gesehen = set()
    while folder_id in parents and parents[folder_id] and folder_id not in gesehen:
        gesehen.add(folder_id)
        folder_id = parents[folder_id]
    return folder_id


def active_preview(projects, limit=3):
    """Anzahl und begrenzte Vorschau aktiver Aufgabenprojekte nach Handlungsbedarf."""
    def priority(project):
        return (-project["overdue"], project["next_due"] or "9999-12-31",
                project["title"].casefold(), project["id"])

    active = [project for project in projects if project["id"] != NO_PROJECT and project["open"]]
    return len(active), nsmallest(limit, active, key=priority)


def summary(lists, folders, today, days=56, horizon=30, no_project_title="Ohne Projekt",
            *, walk_items=iter, is_task=None):
    parents = {f.get("id"): f.get("parent_id") for f in folders if isinstance(f, dict)}
    titel = {f.get("id"): f.get("title") or "" for f in folders if isinstance(f, dict)}
    projekte = {}
    wissen_je_projekt = {}
    wissen_gesamt = {"pages": 0, "notes": 0, "drawings": 0, "galleries": 0, "total": 0}
    erledigungen = {}
    bald = []
    wichtigkeit = {}
    woche = {"last_7": 0, "previous_7": 0}
    naechste_aktionen = {}
    start = today - dt.timedelta(days=days - 1)
    for liste in lists:
        if not isinstance(liste, dict) or liste.get("archived"):
            continue
        art = liste.get("list_kind")
        ordner = liste.get("folder_id")
        root = _root(ordner, parents)
        pid = root if root in titel else NO_PROJECT
        if art in KNOWLEDGE_KINDS:
            schluessel = KNOWLEDGE_KINDS[art]
            zaehler = wissen_je_projekt.setdefault(
                pid, {"pages": 0, "notes": 0, "drawings": 0, "galleries": 0}
            )
            zaehler[schluessel] += 1
            wissen_gesamt[schluessel] += 1
            wissen_gesamt["total"] += 1
            continue
        if art not in TASK_KINDS:
            continue
        projekt = projekte.setdefault(pid, {"id": pid, "title": titel.get(pid) or no_project_title, "open": 0, "done": 0,
                                           "overdue": 0, "next_due": None})
        for punkt in walk_items(liste.get("items") or []):
            if not isinstance(punkt, dict) or (is_task is not None and not is_task(punkt)):
                continue
            if punkt.get("done"):
                projekt["done"] += 1
                tag = _date(punkt.get("done_at"))
                if tag is not None:
                    if start <= tag <= today:
                        erledigungen[tag.isoformat()] = erledigungen.get(tag.isoformat(), 0) + 1
                    abstand = (today - tag).days
                    if 0 <= abstand < 7:
                        woche["last_7"] += 1
                    elif 7 <= abstand < 14:
                        woche["previous_7"] += 1
                continue
            projekt["open"] += 1
            stufe = _importance_key(punkt.get("importance"))
            wichtigkeit[stufe] = wichtigkeit.get(stufe, 0) + 1
            faellig = _date(punkt.get("due"))
            geplant = _date(punkt.get("planned_date"))
            due_rank = faellig or geplant
            if faellig is not None and faellig < today:
                handlungsrang = 0
            elif faellig is not None:
                handlungsrang = 1
            elif geplant is not None:
                handlungsrang = 2
            else:
                handlungsrang = 3
            wichtigkeitsrang = {"high": 0, "medium": 1, "low": 2, "none": 3}.get(stufe, 3)
            kandidat = ((handlungsrang, wichtigkeitsrang,
                         due_rank.isoformat() if due_rank is not None else "9999-12-31",
                         str(punkt.get("text") or "").casefold(), str(punkt.get("id") or "")),
                        {"id": punkt.get("id"), "title": punkt.get("text") or "",
                         "due": faellig.isoformat() if faellig is not None else None,
                         "planned": geplant.isoformat() if geplant is not None else None,
                         "overdue": faellig is not None and faellig < today})
            bisher = naechste_aktionen.get(projekt["id"])
            if bisher is None or kandidat[0] < bisher[0]:
                naechste_aktionen[projekt["id"]] = kandidat
            if faellig is None:
                continue
            if faellig < today:
                projekt["overdue"] += 1
            elif (faellig - today).days <= horizon:
                bald.append((pid, punkt.get("id"), punkt.get("text") or "", (faellig - today).days))
            if faellig >= today and (projekt["next_due"] is None or faellig.isoformat() < projekt["next_due"]):
                projekt["next_due"] = faellig.isoformat()
    for projekt in projekte.values():
        w = wissen_je_projekt.get(projekt["id"], {})
        for key in ("pages", "notes", "drawings", "galleries"):
            projekt[key] = w.get(key, 0)
        projekt["knowledge_count"] = sum(projekt[key] for key in ("pages", "notes", "drawings", "galleries"))
        gesamt_aufgaben = projekt["open"] + projekt["done"]
        projekt["completion_rate"] = round(projekt["done"] / gesamt_aufgaben * 100, 1) if gesamt_aufgaben > 0 else None
        projekt["status"] = ("completed" if gesamt_aufgaben and projekt["open"] == 0 else
                             "at_risk" if projekt["overdue"] else
                             "active" if projekt["open"] else "empty")
        naechste = naechste_aktionen.get(projekt["id"])
        projekt["next_action"] = naechste[1] if naechste is not None else None
    liste_projekte = sorted(projekte.values(), key=lambda p: (p["id"] == NO_PROJECT, p["title"].casefold()))
    gesamt = {k: sum(p[k] for p in liste_projekte) for k in ("open", "done", "overdue")}
    aufgaben_gesamt = gesamt["open"] + gesamt["done"]
    rate = round(gesamt["done"] / aufgaben_gesamt * 100, 1) if aufgaben_gesamt else None
    return {"projects": liste_projekte, "totals": gesamt, "completion_rate": rate, "knowledge_totals": wissen_gesamt,
            "completions": erledigungen,
            "due_soon": sorted(bald, key=lambda x: x[3])[:60], "importance": wichtigkeit, "week": woche,
            "period": (start.isoformat(), today.isoformat())}


def health_breakdown(projects):
    """Zählt Projektordner nach abgeleitetem Zustand (ohne NO_PROJECT, falls echte Ordner existieren)."""
    named = [p for p in projects if p.get("id") != NO_PROJECT]
    pool = named if named else list(projects)
    counts = {"at_risk": 0, "active": 0, "completed": 0, "empty": 0}
    for project in pool:
        state = project.get("status")
        if state in counts:
            counts[state] += 1
    return counts


def health_points(projects, labels):
    """Liefert (id, Beschriftung, Anzahl) je Projektzustand in fester Reihenfolge."""
    counts = health_breakdown(projects)
    return [(f"health:{key}", labels.get(key, key), counts[key])
            for key in ("at_risk", "active", "completed", "empty")]


def next_actions(projects, limit=4):
    """Priorisierte Projekt-nächste-Schritte aus echten Aufgabenprojekten."""
    candidates = [
        p for p in projects
        if p.get("id") != NO_PROJECT and p.get("open", 0) > 0 and isinstance(p.get("next_action"), dict)
    ]
    ranked = sorted(
        candidates,
        key=lambda p: (-p.get("overdue", 0), p.get("next_due") or "9999-12-31",
                       str(p.get("title") or "").casefold(), str(p.get("id") or "")),
    )
    return ranked[:max(0, int(limit))]


def heatmap_days(period, completions):
    """Vollständige Tagesreihe über den Berichtszeitraum für die Aktivitäts-Heatmap."""
    start, end = dt.date.fromisoformat(period[0]), dt.date.fromisoformat(period[1])
    return {(start + dt.timedelta(days=i)).isoformat(): completions.get((start + dt.timedelta(days=i)).isoformat(), 0)
            for i in range((end - start).days + 1)}


def table_rows(projects, status_labels):
    """Formatiert Projektzeilen für die Bento-Tabelle ohne Tk-Abhängigkeit."""
    return [
        dict(
            project,
            rate_text=("–" if project.get("completion_rate") is None else f"{project['completion_rate']:g} %"),
            status_text=status_labels.get(project.get("status"), project.get("status") or ""),
            next_action_text=(project["next_action"]["title"] if project.get("next_action") else "–"),
        )
        for project in projects
    ]


def week_due_summary(overview):
    """Summiert die Fälligkeiten der 7-Tage-Vorschau samt Spitzenwert und aktiven Tagen."""
    counts = [max(0, int(count)) for _day, count in (overview or ())]
    return {
        "total": sum(counts),
        "peak": max(counts, default=0),
        "active_days": sum(1 for c in counts if c > 0),
    }
