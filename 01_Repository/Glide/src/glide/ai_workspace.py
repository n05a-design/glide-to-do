# SPDX-License-Identifier: MPL-2.0
"""KI-Arbeitsbereich: Prompts, Projekt- und Agentenprofile, Kontexte, Berichte, Dokumente (Teil 06).

Tk-frei. Ein Prompt ist eine gewöhnliche Glide-Seite (Titel, Freitext, Labels,
Ordner als Projekt, Archiv, Verweise und Suche kommen aus dem Aufgabenformat).
Diese Datei hält nur, was das Aufgabenformat nicht kennt, in der eigenen
Begleitdatei `ai_workspace.json` (Format `glide-ai-workspace` 1):

- `prompts[<Seiten-ID>]`: Modus, strukturierte Felder, eigene Felder,
  Gruppenreihenfolge, ausgeblendete Gruppen, Status, Agent, Vorlage,
  Kontextauswahl, Platzhalterwerte, Versionen (eingefrorene Fassungen),
  Beziehungen (Folge-, Korrektur-, Prüfauftrag, Bericht, Dokument).
- `projects[<Ordner-ID>]`: KI-Projektprofil mit versionierten Projektanweisungen.
- `agents`, `blocks` (Kontextbausteine), `packs` (Kontextpakete), `reports`.
- `documents`: Dokumentobjekte mit Versionen; jede Version zeigt auf eine
  verwaltete Datei unter `attachments/` (SHA-256, Größe, Originalname).

Grundsätze: keine Netzwerkzugriffe, keine Geheimnisse (Agentenprofile haben
kein Feld für Schlüssel), importierte Berichte sind Daten und werden nie als
Anweisung ausgeführt, eine Statusangabe behauptet keine externe Bearbeitung.
"""
from __future__ import annotations

import copy
import datetime as _dt
import difflib
import hashlib
import html
import io
import json
import math
import multiprocessing
import os
import re
import shutil
import stat
import sys
import tempfile
import time
import unicodedata
import uuid
import zipfile
import xml.etree.ElementTree as ET
from contextlib import contextmanager
from dataclasses import dataclass

import local_json_store
import content_search

FORMAT = "glide-ai-workspace"
VERSION = 1
FILE_NAME = "ai_workspace.json"
JOURNAL_NAME = "ai_workspace.journal.json"
MAX_TEXT = 200_000
MAX_INDEX_TEXT = 200_000
MAX_VERSIONS = 100
MAX_FILE_BYTES = 64 * 1024 * 1024  # Versionen mit eingefrorenem Kontext; Komfortdateien bleiben bei 2 MB
PDF_MAX_BYTES = 64 * 1024 * 1024
PDF_MAX_PAGES = 500
PDF_MAX_SECONDS = 10
PDF_MAX_WORKER_MEMORY = 512 * 1024 * 1024
MAX_PACKAGE_FILES = 100
MAX_PACKAGE_FILE_BYTES = 128 * 1024 * 1024
MAX_PACKAGE_BYTES = 512 * 1024 * 1024

# (Gruppe, deutscher Titel, englischer Titel, [(Feld, de, en)]). Reihenfolge = Ausgabereihenfolge.
FIELD_GROUPS = (
    ("basics", "Kurzfassung", "Essentials", (
        ("goal", "Ziel", "Goal"), ("task", "Aufgabe", "Task"), ("context", "Kontext", "Context"),
        ("result", "Gewünschtes Ergebnis", "Expected result"), ("output_format", "Ausgabeformat", "Output format"))),
    ("organisation", "Identifikation und Organisation", "Identification and organisation", (
        ("summary", "Kurzbeschreibung", "Summary"), ("category", "Kategorie", "Category"),
        ("version", "Version", "Version"), ("priority", "Priorität", "Priority"), ("date", "Datum", "Date"))),
    ("role", "Rolle und Verantwortung", "Role and responsibility", (
        ("agent_role", "Agentenrolle", "Agent role"), ("domain", "Fachgebiet", "Domain"),
        ("seniority", "Erfahrungsniveau", "Seniority"), ("responsibility", "Verantwortungsbereich", "Responsibility"),
        ("working_style", "Erwartete Arbeitsweise", "Working style"))),
    ("situation", "Ziel und Ausgangslage", "Goal and situation", (
        ("overall_goal", "Übergeordnetes Ziel", "Overall goal"), ("current_state", "Bisheriger Arbeitsstand", "Current state"),
        ("problem", "Problemstellung", "Problem"), ("motivation", "Motivation", "Motivation"),
        ("benefit", "Erwarteter Nutzen", "Expected benefit"), ("history", "Relevante Vorgeschichte", "History"))),
    ("technical", "Technischer Kontext", "Technical context", (
        ("repository", "Repository", "Repository"), ("branch", "Branch", "Branch"), ("commit", "Commit", "Commit"),
        ("directories", "Relevante Verzeichnisse", "Relevant directories"), ("files", "Betroffene Dateien", "Affected files"),
        ("language", "Programmiersprache", "Language"), ("frameworks", "Frameworks", "Frameworks"),
        ("architecture", "Architektur", "Architecture"), ("interfaces", "Schnittstellen", "Interfaces"),
        ("dependencies", "Abhängigkeiten", "Dependencies"), ("os", "Betriebssystem", "Operating system"),
        ("environment", "Entwicklungsumgebung", "Environment"), ("versions", "Versionsstände", "Versions"))),
    ("knowledge", "Wissens- und Dokumentenkontext", "Knowledge and documents", (
        ("sources", "Quellen und Referenzen", "Sources and references"), ("design_rules", "Designrichtlinien", "Design rules"),
        ("project_rules", "Projektanweisungen", "Project instructions"), ("decisions", "Entscheidungsregister", "Decisions"),
        ("previous", "Vorherige Aufträge und Berichte", "Previous briefs and reports"))),
    ("requirements", "Anforderungen", "Requirements", (
        ("functional", "Funktional", "Functional"), ("non_functional", "Nicht funktional", "Non-functional"),
        ("design", "Design", "Design"), ("architecture_req", "Architekturvorgaben", "Architecture"),
        ("data", "Daten", "Data"), ("security", "Sicherheit", "Security"), ("performance", "Performance", "Performance"),
        ("accessibility", "Barrierefreiheit", "Accessibility"), ("platform", "Plattformen", "Platforms"))),
    ("scope", "Umfang und Grenzen", "Scope and limits", (
        ("in_scope", "Im Umfang", "In scope"), ("out_of_scope", "Nicht im Umfang", "Out of scope"),
        ("allowed", "Erlaubte Änderungen", "Allowed changes"), ("forbidden", "Nicht erlaubte Änderungen", "Forbidden changes"),
        ("protected", "Zu schützende Funktionen", "Protected functions"), ("approvals", "Freigabepflichtige Entscheidungen", "Decisions needing approval"))),
    ("method", "Arbeitsweise", "Way of working", (
        ("approach", "Vorgehensweise", "Approach"), ("steps", "Arbeitsschritte", "Steps"),
        ("uncertainty", "Umgang mit Unsicherheit und Blockaden", "Uncertainty and blockers"),
        ("git", "Git-Regeln", "Git rules"), ("documentation", "Dokumentationsanforderungen", "Documentation"))),
    ("quality", "Qualitätssicherung", "Quality assurance", (
        ("tests", "Tests", "Tests"), ("regression", "Regressionstests", "Regression tests"),
        ("security_checks", "Sicherheitsprüfungen", "Security checks"), ("platform_checks", "Plattformprüfungen", "Platform checks"),
        ("acceptance", "Abnahmekriterien", "Acceptance criteria"), ("dod", "Definition of Done", "Definition of Done"))),
    ("handover", "Ergebnis und Übergabe", "Result and handover", (
        ("report_structure", "Berichtsstruktur", "Report structure"), ("artifacts", "Erwartete Artefakte", "Expected artefacts"),
        ("open_items", "Offene Aufgaben", "Open items"), ("next_agent", "Übergabe an weiteren Agenten", "Handover to next agent"),
        ("follow_up", "Nachfolgeauftrag", "Follow-up brief"))),
)
GROUP_KEYS = tuple(g[0] for g in FIELD_GROUPS)
SIMPLE_GROUPS = ("basics",)
STATUSES = ("draft", "prepared", "handed_over", "in_progress", "result_received", "in_review", "done", "blocked", "archived")
RELATION_KINDS = ("follow_up", "correction", "review", "report", "document", "agent", "task")
PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z0-9_.-]{1,40})\s*\}\}")
TEXT_SUFFIXES = (".txt", ".md", ".markdown", ".csv", ".json", ".py", ".js", ".ts", ".css", ".xml", ".yml", ".yaml",
                 ".toml", ".ini", ".log", ".svg", ".html", ".htm", ".rtf", ".docx", ".pdf")
PREVIEW_IMAGE_SUFFIXES = (".png", ".gif", ".jpg", ".jpeg", ".webp", ".bmp", ".svg")


# Mitgelieferte Prompt-Vorlagen: tatsächlich ausfüllbare Feldgruppen, Platzhalter in {{…}}.
# Der fachliche Ausbau der Vorlagenbibliothek folgt in Teil 10.
def _t(goal, task, result, extra=None, mode="advanced"):
    felder = {"basics": {"goal": goal, "task": task, "result": result, "output_format": "Markdown-Bericht"}}
    for gruppe, werte in (extra or {}).items():
        felder.setdefault(gruppe, {}).update(werte)
    return {"mode": mode, "fields": felder}


BUILTIN_TEMPLATES = {
    "software_task": ("Softwareentwicklungsauftrag", _t("{{ziel}} umsetzen", "Implementiere {{funktion}} im Repository {{repo}}.", "Umgesetzte Änderung mit Tests und Bericht",
                      {"technical": {"repository": "{{repo}}", "branch": "{{branch}}"}, "scope": {"in_scope": "", "out_of_scope": ""},
                       "quality": {"tests": "Unit- und Integrationstests", "dod": "Tests grün, Doku aktualisiert"}, "method": {"git": "Kein Push ohne Freigabe"}})),
    "bug_analysis": ("Fehleranalyse", _t("Ursache von {{fehler}} finden", "Reproduziere und analysiere {{fehler}}.", "Ursache, Belege, Korrekturvorschlag",
                     {"situation": {"problem": "{{fehlerbild}}"}, "quality": {"regression": "Regressionstest für den Fehler"}})),
    "regression_test": ("Regressionstest", _t("Bestehendes Verhalten absichern", "Prüfe {{bereich}} auf Regressionen.", "Prüfprotokoll mit Ergebnissen",
                        {"quality": {"regression": "{{suiten}}", "acceptance": "Alle Suiten grün"}})),
    "architecture_plan": ("Architekturplanung", _t("Architektur für {{vorhaben}} entwerfen", "Erarbeite Varianten mit Bewertung.", "Architekturentscheidung mit Begründung",
                          {"technical": {"architecture": "{{ist_architektur}}"}, "scope": {"approvals": "Grundsatzentscheidungen"}})),
    "refactoring": ("Architekturrefactoring", _t("Struktur von {{modul}} verbessern", "Refaktoriere ohne Verhaltensänderung.", "Refactoring mit unveränderten Tests",
                    {"scope": {"protected": "Bestehendes Verhalten"}, "quality": {"regression": "Vollständige Regression"}})),
    "uiux_revision": ("UI/UX-Überarbeitung", _t("{{ansicht}} verbessern", "Überarbeite Layout und Bedienung.", "Umgesetzte Gestaltung mit Sichtbelegen",
                      {"requirements": {"design": "Designrichtlinien einhalten", "accessibility": "Tastatur und Kontrast"}})),
    "design_brief": ("Designbrief", _t("Gestaltung für {{produkt}} festlegen", "Beschreibe Zielgruppe, Ton und Gestaltungsregeln.", "Designbrief", {}, "simple")),
    "design_system": ("Designsystem", _t("Designsystem für {{produkt}}", "Lege Tokens, Komponenten und Regeln fest.", "Designsystem-Dokument",
                      {"requirements": {"design": "{{marke}}"}})),
    "security_review": ("Sicherheitsprüfung", _t("Sicherheitsrisiken in {{bereich}} finden", "Prüfe Eingaben, Dateizugriffe, Abhängigkeiten.", "Befundliste nach Schweregrad",
                        {"requirements": {"security": "Keine Geheimnisse, keine Netzwerkzugriffe ohne Freigabe"}})),
    "data_migration": ("Datenmigration", _t("Daten von {{alt}} nach {{neu}} migrieren", "Plane und teste die Migration mit Vorsicherung.", "Migration mit Rückweg",
                       {"requirements": {"data": "Bytegenaue Vorsicherung, Rückweg"}, "quality": {"tests": "Rundlauf und Altfassung"}})),
    "code_review": ("Code-Review", _t("Änderung {{pr}} prüfen", "Prüfe Korrektheit, Lesbarkeit, Tests.", "Review mit Befunden", {})),
    "repo_audit": ("Repository-Audit", _t("Zustand von {{repo}} bewerten", "Prüfe Struktur, Tests, Doku, Abhängigkeiten.", "Auditbericht", {"technical": {"repository": "{{repo}}"}})),
    "docs_review": ("Dokumentationsprüfung", _t("Dokumentation von {{projekt}} prüfen", "Prüfe Vollständigkeit und Aktualität.", "Liste der Abweichungen", {})),
    "performance": ("Performance-Optimierung", _t("{{bereich}} beschleunigen", "Miss, finde Engpässe, optimiere.", "Messwerte vorher/nachher",
                    {"requirements": {"performance": "{{zielwert}}"}})),
    "release_prep": ("Release-Vorbereitung", _t("Release {{version}} vorbereiten", "Prüfe Versionen, Changelog, Pakete.", "Release-Checkliste", {"method": {"git": "Kein Tag ohne Freigabe"}})),
    "project_handover": ("Projektübergabe", _t("Projekt {{projekt}} übergeben", "Fasse Stand, Entscheidungen, Risiken zusammen.", "Übergabedokument",
                         {"handover": {"report_structure": "Stand · Entscheidungen · Offen · Risiken"}})),
    "agent_handover": ("Agentenübergabe", _t("Arbeit an {{agent}} übergeben", "Übergib Kontext und nächste Schritte.", "Übergabe-Prompt",
                       {"handover": {"next_agent": "{{agent}}"}})),
    "research": ("Recherche", _t("{{frage}} beantworten", "Recherchiere Quellen und fasse zusammen.", "Bericht mit Quellen", {}, "simple")),
    "knowledge": ("Wissensaufbereitung", _t("Wissen zu {{thema}} aufbereiten", "Strukturiere vorhandene Notizen.", "Gegliederte Wissensseite", {}, "simple")),
    "master_brief": ("Master-Arbeitsauftrag", _t("{{ziel}}", "Bearbeite Teil {{teil}} von {{gesamt}} vollständig.", "Abschlussbericht nach Gliederung",
                     {"organisation": {"version": "{{teil}}/{{gesamt}}"}, "scope": {"approvals": "Formate, Abhängigkeiten, Git"},
                      "method": {"git": "Keine Branches, Commits, Pushes ohne Freigabe"}, "quality": {"dod": "Alle Anforderungen belegt"},
                      "handover": {"follow_up": "Teil {{naechster}}"}})),
}


def now():
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def new_id():
    return uuid.uuid4().hex


def group_title(key, lang="de"):
    for g in FIELD_GROUPS:
        if g[0] == key:
            return g[1] if lang == "de" else g[2]
    return key


def field_label(group, key, lang="de"):
    for g in FIELD_GROUPS:
        if g[0] == group:
            for f in g[3]:
                if f[0] == key:
                    return f[1] if lang == "de" else f[2]
    return key


def _text(value, limit=MAX_TEXT):
    return value[:limit] if isinstance(value, str) else ""


def _id(value):
    return value if isinstance(value, str) and 0 < len(value) <= 100 else None


class Workspace:
    """Datenbestand des KI-Arbeitsbereichs; reine Datenoperationen, Speichern über `to_payload`."""

    def __init__(self, payload=None):
        p = payload if isinstance(payload, dict) else {}
        p = {k: (v if isinstance(v, dict) else {}) for k, v in p.items()}
        self.prompts = {k: self._prompt(v) for k, v in (p.get("prompts") or {}).items() if _id(k) and isinstance(v, dict)}
        self.projects = {k: self._project(v) for k, v in (p.get("projects") or {}).items() if _id(k) and isinstance(v, dict)}
        self.agents = {k: self._plain(v, ("name", "provider", "model", "areas", "output_format", "rules", "context_structure", "handover", "url"))
                       for k, v in (p.get("agents") or {}).items() if _id(k) and isinstance(v, dict)}
        self.blocks = {k: self._block(v) for k, v in (p.get("blocks") or {}).items() if _id(k) and isinstance(v, dict)}
        self.packs = {k: self._pack(v) for k, v in (p.get("packs") or {}).items() if _id(k) and isinstance(v, dict)}
        self.reports = {k: self._report(v) for k, v in (p.get("reports") or {}).items() if _id(k) and isinstance(v, dict)}
        self.documents = {k: self._document(v) for k, v in (p.get("documents") or {}).items() if _id(k) and isinstance(v, dict)}
        # Strukturierte Felder zu Glide-Vorlagen (Vorlagen-ID aus vorlagen.json); keine zweite Vorlagenverwaltung.
        self.prompt_templates = {k: {"fields": self._prompt(v).get("fields", {}), "custom": self._prompt(v).get("custom", []),
                                     "mode": self._prompt(v).get("mode")}
                                 for k, v in (p.get("prompt_templates") or {}).items() if _id(k) and isinstance(v, dict)}

    # --- Normalisierung -----------------------------------------------------
    @staticmethod
    def _plain(v, keys):
        out = {k: _text(v.get(k), 20_000) for k in keys}
        out["created"] = _text(v.get("created"), 40) or now()
        out["updated"] = _text(v.get("updated"), 40) or out["created"]
        return out

    def _prompt(self, v):
        felder = {}
        for g, werte in (v.get("fields") or {}).items():
            if g in GROUP_KEYS and isinstance(werte, dict):
                felder[g] = {k: _text(t) for k, t in werte.items() if isinstance(k, str) and isinstance(t, str) and t}
        eigene = [{"id": _id(c.get("id")) or new_id(), "group": _text(c.get("group"), 80) or "custom",
                   "label": _text(c.get("label"), 120), "value": _text(c.get("value"))}
                  for c in (v.get("custom") or []) if isinstance(c, dict) and _text(c.get("label"), 120)]
        reihenfolge = [g for g in (v.get("group_order") or []) if isinstance(g, str)]
        status = v.get("status") if v.get("status") in STATUSES else "draft"
        return {
            "mode": "advanced" if v.get("mode") == "advanced" else "simple",
            "fields": felder, "custom": eigene,
            "group_order": list(dict.fromkeys(reihenfolge + [g for g in GROUP_KEYS if g not in reihenfolge])),
            "hidden": [g for g in (v.get("hidden") or []) if isinstance(g, str)],
            "status": status, "agent": _id(v.get("agent")), "template": _text(v.get("template"), 120) or None,
            "context": [c for c in (v.get("context") or []) if isinstance(c, dict) and c.get("kind") in ("block", "pack", "doc", "ref", "instruction")
                        and _text(c.get("id"), 300)][:200],
            "placeholders": {k: _text(t, 2000) for k, t in (v.get("placeholders") or {}).items() if isinstance(k, str) and isinstance(t, str)},
            "versions": [x for x in (v.get("versions") or []) if isinstance(x, dict) and isinstance(x.get("markdown"), str)][-MAX_VERSIONS:],
            "relations": [r for r in (v.get("relations") or []) if isinstance(r, dict) and r.get("kind") in RELATION_KINDS and _text(r.get("target"), 300)],
            "created": _text(v.get("created"), 40) or now(), "updated": _text(v.get("updated"), 40) or now(),
        }

    def _project(self, v):
        anweisungen = []
        for a in v.get("instructions") or []:
            if isinstance(a, dict) and _text(a.get("title"), 200):
                anweisungen.append({"id": _id(a.get("id")) or new_id(), "title": _text(a.get("title"), 200),
                                    "text": _text(a.get("text")), "version": int(a.get("version") or 1),
                                    "history": [h for h in (a.get("history") or []) if isinstance(h, dict)][-MAX_VERSIONS:],
                                    "updated": _text(a.get("updated"), 40) or now()})
        out = self._plain(v, ("description", "goal", "repository", "local_path", "language", "stack", "architecture", "state",
                              "versions", "formats", "design_system", "docs_structure", "work_rules", "security_rules",
                              "git_rules", "test_procedure", "open_decisions", "risks"))
        out["instructions"] = anweisungen
        return out

    def _block(self, v):
        out = self._plain(v, ("title", "kind", "text", "project", "ref"))
        return out

    def _pack(self, v):
        out = self._plain(v, ("title", "description", "project"))
        out["items"] = [c for c in (v.get("items") or []) if isinstance(c, dict) and c.get("kind") in ("block", "doc", "ref", "instruction")][:200]
        out["revision"] = int(v.get("revision") or 1)
        return out

    def _report(self, v):
        out = self._plain(v, ("prompt", "title", "kind", "text", "source_name"))
        out["untrusted"] = True  # Importierte Berichte sind Daten, keine Anweisungen.
        return out

    def _document(self, v):
        out = self._plain(v, ("title", "description", "project", "category", "source"))
        out["labels"] = [x for x in (v.get("labels") or []) if isinstance(x, str)][:50]
        out["archived"] = bool(v.get("archived"))
        out["favorite"] = bool(v.get("favorite"))
        out["external_path"] = None  # externe Verknüpfungen sind kein verwalteter Anhang
        versionen = []
        for x in v.get("versions") or []:
            if isinstance(x, dict) and isinstance(x.get("storage"), str) and isinstance(x.get("sha256"), str):
                versionen.append({"id": _id(x.get("id")) or new_id(), "storage": x["storage"], "sha256": x["sha256"],
                                  "size": int(x.get("size") or 0), "name": _text(x.get("name"), 255),
                                  "created": _text(x.get("created"), 40) or now(), "note": _text(x.get("note"), 1000)})
        out["versions"] = versionen
        return out

    def to_payload(self):
        return {"format": FORMAT, "version": VERSION, "prompts": self.prompts, "projects": self.projects,
                "agents": self.agents, "blocks": self.blocks, "packs": self.packs, "reports": self.reports,
                "documents": self.documents, "prompt_templates": self.prompt_templates}

    # --- Prompts ------------------------------------------------------------
    def prompt(self, list_id, create=True):
        if list_id not in self.prompts and create:
            self.prompts[list_id] = self._prompt({})
        return self.prompts.get(list_id)

    def set_field(self, list_id, group, key, value):
        p = self.prompt(list_id)
        if group not in GROUP_KEYS:
            raise ValueError("unbekannte Feldgruppe")
        werte = p["fields"].setdefault(group, {})
        if value:
            werte[key] = _text(value)
        else:
            werte.pop(key, None)
        p["updated"] = now()

    def add_custom_field(self, list_id, label, group="custom", value=""):
        p = self.prompt(list_id)
        feld = {"id": new_id(), "group": group, "label": _text(label, 120), "value": _text(value)}
        if not feld["label"]:
            raise ValueError("Feldname fehlt")
        p["custom"].append(feld)
        if group not in p["group_order"]:
            p["group_order"].append(group)
        p["updated"] = now()
        return feld["id"]

    def set_status(self, list_id, status):
        if status not in STATUSES:
            raise ValueError("unbekannter Status")
        self.prompt(list_id)["status"] = status

    def relate(self, list_id, kind, target):
        if kind not in RELATION_KINDS:
            raise ValueError("unbekannte Beziehung")
        p = self.prompt(list_id)
        eintrag = {"kind": kind, "target": target, "created": now()}
        if not any(r["kind"] == kind and r["target"] == target for r in p["relations"]):
            p["relations"].append(eintrag)

    def predecessors(self, list_id):
        return [pid for pid, p in self.prompts.items()
                if any(r["kind"] in ("follow_up", "correction", "review") and r["target"] == list_id for r in p["relations"])]

    def chain(self, list_id, limit=50):
        """Vorgänger-/Nachfolgerkette (z. B. eine 13-teilige Serie), vom Anfang her."""
        if not isinstance(limit, int) or limit < 1:
            raise ValueError("Kettenlimit muss positiv sein")
        anfang, gesehen = list_id, {list_id}
        while len(gesehen) < limit:
            vor = [x for x in self.predecessors(anfang) if x not in gesehen]
            if not vor:
                break
            anfang = vor[0]
            gesehen.add(anfang)

        pfad = [anfang]
        stapel = [(anfang, [anfang])]
        bis_ziel = None
        while stapel:
            aktuell, kandidat = stapel.pop()
            if aktuell == list_id:
                bis_ziel = kandidat
                break
            if len(kandidat) >= limit or aktuell not in self.prompts:
                continue
            nachfolger = [r["target"] for r in self.prompts[aktuell]["relations"]
                          if r["kind"] == "follow_up" and r["target"] not in kandidat]
            for ziel in reversed(nachfolger):
                stapel.append((ziel, kandidat + [ziel]))
        if bis_ziel:
            pfad = bis_ziel
        aktuell, gesehen = pfad[-1], set(pfad)
        while len(pfad) < limit:
            nach = [r["target"] for r in self.prompts[aktuell]["relations"]
                    if r["kind"] == "follow_up" and r["target"] not in gesehen] if aktuell in self.prompts else []
            if not nach:
                break
            aktuell = nach[0]
            gesehen.add(aktuell)
            pfad.append(aktuell)
        return pfad

    def chain_report(self, list_id, limit=50):
        """Liefert den stabilen Kettenpfad plus sichtbare Verzweigungs-/Fehlbezüge."""
        path = self.chain(list_id, limit)
        position = {prompt_id: index for index, prompt_id in enumerate(path)}
        branches, missing, cycles = [], [], []
        truncated = False
        for prompt_id in path:
            prompt = self.prompts.get(prompt_id)
            if prompt is None:
                missing.append(prompt_id)
                continue
            follow_ups = []
            for relation in prompt["relations"]:
                if relation["kind"] not in ("follow_up", "correction", "review"):
                    continue
                target = relation["target"]
                if target not in self.prompts:
                    missing.append((prompt_id, relation["kind"], target))
                if relation["kind"] == "follow_up":
                    if target not in follow_ups:
                        follow_ups.append(target)
                    if target in position and position[target] <= position[prompt_id]:
                        cycles.append((prompt_id, target))
            if len(follow_ups) > 1:
                branches.append((prompt_id, tuple(follow_ups)))
            if prompt_id == path[-1] and len(path) == limit and any(target not in position for target in follow_ups):
                truncated = True
        return {"path": path, "missing": tuple(missing), "branches": tuple(branches),
                "cycles": tuple(cycles), "truncated": truncated}

    # --- Projekte, Anweisungen, Kontext -------------------------------------
    def project(self, folder_id, create=True):
        if folder_id not in self.projects and create:
            self.projects[folder_id] = self._project({})
        return self.projects.get(folder_id)

    def set_instruction(self, folder_id, title, text, instruction_id=None):
        """Neue oder geänderte Projektanweisung; der vorige Stand bleibt in `history`."""
        pr = self.project(folder_id)
        a = next((x for x in pr["instructions"] if x["id"] == instruction_id), None) if instruction_id else None
        if a is None:
            a = {"id": new_id(), "title": _text(title, 200), "text": _text(text), "version": 1, "history": [], "updated": now()}
            pr["instructions"].append(a)
        elif a["text"] != text or a["title"] != title:
            a["history"].append({"version": a["version"], "title": a["title"], "text": a["text"], "updated": a["updated"]})
            a.update(title=_text(title, 200), text=_text(text), version=a["version"] + 1, updated=now())
        return a["id"]

    def instruction(self, instruction_id, version=None):
        for folder_id, pr in self.projects.items():
            for a in pr["instructions"]:
                if a["id"] == instruction_id:
                    if version is None or version == a["version"]:
                        return a
                    return next((dict(h, id=a["id"]) for h in a["history"] if h.get("version") == version), None)
        return None

    def add_block(self, title, text="", kind="text", project=None, ref=None):
        bid = new_id()
        self.blocks[bid] = self._block({"title": title, "text": text, "kind": kind, "project": project or "", "ref": ref or ""})
        return bid

    def add_pack(self, title, items, project=None, description=""):
        pid = new_id()
        self.packs[pid] = self._pack({"title": title, "items": items, "project": project or "", "description": description})
        return pid

    def add_agent(self, name, **felder):
        aid = new_id()
        self.agents[aid] = self._plain(dict(felder, name=name), ("name", "provider", "model", "areas", "output_format", "rules",
                                                                  "context_structure", "handover", "url"))
        return aid

    def add_report(self, list_id, title, text, kind="report", source_name=""):
        rid = new_id()
        self.reports[rid] = self._report({"prompt": list_id, "title": title, "text": text, "kind": kind, "source_name": source_name})
        self.relate(list_id, "report", rid)
        return rid

    # --- Dokumente ------------------------------------------------------------
    def add_document(self, title, version, project=None, category="", source="import", description=""):
        did = new_id()
        d = self._document({"title": title, "project": project or "", "category": category, "source": source,
                            "description": description, "versions": [version]})
        self.documents[did] = d
        return did

    def add_document_version(self, doc_id, version):
        d = self.documents[doc_id]
        d["versions"].append(self._document({"versions": [version]})["versions"][0])
        d["updated"] = now()
        return d["versions"][-1]["id"]

    @staticmethod
    def document_version(document, version_id=None):
        versions = document.get("versions") or []
        if version_id is None:
            return versions[-1] if versions else None
        return next((version for version in versions if version.get("id") == version_id), None)

    def find_by_sha(self, sha256):
        return [(did, v["id"]) for did, d in self.documents.items() for v in d["versions"] if v["sha256"] == sha256]

    def document_storages(self):
        return sorted({v["storage"] for d in self.documents.values() for v in d["versions"]})

    def document_usages(self, doc_id):
        """Wo ein Dokument verwendet wird: Prompts (Kontext, Beziehungen) und Pakete."""
        orte = []
        for pid, p in self.prompts.items():
            if any(c.get("kind") == "doc" and str(c.get("id")).split("@")[0] == doc_id for c in p["context"]) or \
                    any(r["kind"] == "document" and r["target"] == doc_id for r in p["relations"]):
                orte.append(("prompt", pid))
        for kid, k in self.packs.items():
            if any(c.get("kind") == "doc" and str(c.get("id")).split("@")[0] == doc_id for c in k["items"]):
                orte.append(("pack", kid))
        return orte

    # --- Zusammensetzen -------------------------------------------------------
    def context_items(self, list_id):
        p = self.prompt(list_id)
        items = []
        for c in p["context"]:
            if c["kind"] == "pack" and c["id"] in self.packs:
                items.extend(self.packs[c["id"]]["items"])
            else:
                items.append(c)
        return items

    def render(self, list_id, title, body, resolve=lambda item: (None, None), lang="de", frozen=None, exclude=()):
        """Prompt als Markdown. `resolve(item)` liefert (Überschrift, Text) für Seiten-/Dokumentverweise.

        Rückgabe (markdown, info) mit verwendeten Quellen, fehlenden Quellen und
        unaufgelösten Platzhaltern. `frozen` ersetzt Kontexttexte durch einen
        eingefrorenen Stand (historische Fassung).
        """
        p = self.prompt(list_id)
        teile = [f"# {title}".rstrip()]
        info = {"sources": [], "missing": [], "placeholders": [], "sections": []}
        sichtbar = [g for g in p["group_order"] if g not in p["hidden"] and (p["mode"] == "advanced" or g in SIMPLE_GROUPS)]
        if body.strip():
            teile.append(body.strip())
            info["sections"].append("body")
        for g in sichtbar:
            werte = p["fields"].get(g, {})
            eigene = [c for c in p["custom"] if c["group"] == g and c["value"].strip()]
            zeilen = []
            if g in GROUP_KEYS:
                for gruppe in FIELD_GROUPS:
                    if gruppe[0] == g:
                        for key, de, en in gruppe[3]:
                            if werte.get(key, "").strip():
                                zeilen.append(f"**{de if lang == 'de' else en}:** {werte[key].strip()}")
            zeilen += [f"**{c['label']}:** {c['value'].strip()}" for c in eigene]
            if zeilen:
                titel = group_title(g, lang) if g in GROUP_KEYS else g
                teile.append(f"## {titel}\n\n" + "\n\n".join(zeilen))
                info["sections"].append(g)
        kontext = []
        seen = set()
        for item in self.context_items(list_id):
            schluessel = f"{item['kind']}:{item['id']}"
            if schluessel in seen:
                info.setdefault("duplicates", []).append(schluessel)
                continue
            seen.add(schluessel)
            if schluessel in exclude:
                info.setdefault("excluded", []).append(schluessel)
                continue
            if frozen is not None and schluessel in frozen:
                kopf, text = frozen[schluessel]
            elif item["kind"] == "block" and item["id"] in self.blocks:
                b = self.blocks[item["id"]]
                kopf, text = b["title"], b["text"]
            elif item["kind"] == "instruction":
                iid, _, ver = str(item["id"]).partition("@")
                a = self.instruction(iid, int(ver) if ver.isdigit() else None)
                kopf, text = (a["title"] + (f" (Stand {a['version']})" if a else ""), a["text"]) if a else (None, None)
            else:
                kopf, text = resolve(item)
            if text is None:
                info["missing"].append(schluessel)
                continue
            info["sources"].append((schluessel, kopf, text))
            kontext.append(f"### {kopf}\n\n> Übernommener Kontext ({item['kind']})\n\n{text.strip()}")
        if kontext:
            teile.append("## " + ("Kontext" if lang == "de" else "Context") + "\n\n" + "\n\n".join(kontext))
        md = "\n\n".join(teile) + "\n"

        def ersetzen(m):
            wert = p["placeholders"].get(m.group(1))
            if wert:
                return wert
            info["placeholders"].append(m.group(1))
            return m.group(0)
        md = PLACEHOLDER.sub(ersetzen, md)
        info["placeholders"] = sorted(set(info["placeholders"]))
        return md, info

    def freeze_sources(self, info):
        """Eingefrorene Kontexttexte für eine Version: spätere Änderungen wirken nicht zurück."""
        return {k: [kopf, text] for k, kopf, text in info["sources"]}

    def create_version(self, list_id, markdown, body, info, note=""):
        p = self.prompt(list_id)
        nummer = (p["versions"][-1]["number"] + 1) if p["versions"] else 1
        p["versions"].append({"number": nummer, "created": now(), "note": _text(note, 1000), "markdown": markdown,
                              "body": body, "fields": copy.deepcopy(p["fields"]), "custom": copy.deepcopy(p["custom"]),
                              "mode": p["mode"], "frozen": self.freeze_sources(info), "status": p["status"]})
        p["versions"] = p["versions"][-MAX_VERSIONS:]
        return nummer

    def version(self, list_id, number):
        return next((v for v in self.prompt(list_id)["versions"] if v["number"] == number), None)

    def restore_version(self, list_id, number):
        """Felder einer früheren Version zurückholen; die aktuelle Fassung wird vorher selbst Version."""
        v = self.version(list_id, number)
        if v is None:
            raise KeyError(number)
        p = self.prompt(list_id)
        p["fields"], p["custom"], p["mode"] = copy.deepcopy(v["fields"]), copy.deepcopy(v["custom"]), v["mode"]
        p["updated"] = now()
        return v["body"]

    @staticmethod
    def diff(a, b):
        return "\n".join(difflib.unified_diff(a.splitlines(), b.splitlines(), "älter", "neuer", lineterm=""))


# --- Kennzahlen und Hinweise ------------------------------------------------------
def budget(text):
    """Zeichen, Wörter und eine ausdrücklich geschätzte Tokenzahl (≈ Zeichen/4, kein Tokenizer)."""
    return {"chars": len(text), "words": len(text.split()), "tokens_estimate": math.ceil(len(text) / 4)}


SENSITIVE = (
    ("api_key", re.compile(r"\b(sk-[A-Za-z0-9_-]{16,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|xox[bpa]-[A-Za-z0-9-]{10,})")),
    ("secret_assignment", re.compile(r"(?i)\b(pass(word)?|passwort|secret|token|api[_-]?key)\s*[:=]\s*\S{6,}")),
    ("private_key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("private_path", re.compile(r"(?i)([A-Z]:\\Users\\[^\\\s]+|/Users/[^/\s]+|/home/[^/\s]+)")),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
)


def sensitive_findings(text):
    """Hinweise auf möglicherweise sensible Inhalte – keine vollständige Geheimniserkennung."""
    funde = []
    for art, muster in SENSITIVE:
        for m in muster.finditer(text or ""):
            funde.append((art, m.group(0)[:60]))
            if len(funde) > 50:
                return funde
    return funde


# --- Dokumente: Dateien sicher ablegen, Text erschließen ------------------------------
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for teil in iter(lambda: f.read(1 << 20), b""):
            h.update(teil)
    return h.hexdigest()


def export_document(source, destination, expected_sha=None, allow_overwrite=False, fail_after_copy=None):
    """Blockweiser, atomarer Export; ein bestehendes Ziel wird nie still überschrieben."""
    if not isinstance(destination, str) or not destination:
        raise OSError("Kein Exportziel gewählt")
    if os.path.islink(destination):
        raise OSError("Symbolische Linkziele sind für Exporte nicht erlaubt")
    if os.path.lexists(destination) and not allow_overwrite:
        raise FileExistsError(destination)
    target_dir = os.path.dirname(os.path.abspath(destination)) or os.curdir
    if not os.path.isdir(target_dir):
        raise OSError("Exportzielordner fehlt")
    temporary = os.path.join(target_dir, f".glide-export-{uuid.uuid4().hex}.part")
    try:
        with open(source, "rb") as quelle, open(temporary, "xb") as ziel:
            for teil in iter(lambda: quelle.read(1 << 20), b""):
                ziel.write(teil)
            ziel.flush()
            os.fsync(ziel.fileno())
        if fail_after_copy:
            fail_after_copy()
        if expected_sha is not None and sha256_file(temporary) != expected_sha:
            raise OSError("Prüfsumme des Exports stimmt nicht")
        os.replace(temporary, destination)
        return True
    finally:
        if os.path.exists(temporary):
            os.remove(temporary)


def safe_name(name):
    stamm, endung = os.path.splitext(os.path.basename(str(name or "datei")))
    stamm = re.sub(r"[^\w .()-]+", "_", stamm, flags=re.UNICODE).strip(" .")[:40] or "datei"
    endung = re.sub(r"[^A-Za-z0-9.]", "", endung)[:16]
    return f"{stamm}{endung}"


def managed_storage_path(data_dir, relative):
    """Sicherer Pfad unter data_dir/attachments; verhindert Fremdpfade und Symlinks."""
    if not isinstance(relative, str) or not relative:
        raise ValueError("Ungültiger verwalteter Dokumentpfad")
    normalized = relative.replace("\\", "/")
    parts = normalized.split("/")
    if (parts[0] != "attachments" or any(part in ("", ".", "..") for part in parts)
            or any(part.endswith(":") for part in parts)):
        raise ValueError("Ungültiger verwalteter Dokumentpfad")
    root = os.path.realpath(os.path.abspath(os.fspath(data_dir)))
    result = os.path.realpath(os.path.abspath(os.path.join(root, *parts)))
    try:
        if os.path.commonpath((root, result)) != root:
            raise ValueError("Dokumentpfad verlässt den Datenordner")
    except ValueError:
        raise ValueError("Ungültiger verwalteter Dokumentpfad") from None
    current = root
    for part in parts:
        current = os.path.join(current, part)
        if os.path.lexists(current) and os.path.islink(current):
            raise ValueError("Symbolische Links sind für verwaltete Dokumentpfade nicht erlaubt")
    return result


class Journal:
    """Wiederanlauf für Dateiablage plus Datensatz (keine gemeinsame atomare Transaktion möglich).

    Reihenfolge: (1) Vorgang mit Zielname ins Journal, (2) Datei als `.part`
    kopieren, fsync, Prüfsumme prüfen, (3) atomar auf den Zielnamen umbenennen,
    (4) Datensatz speichern, (5) Vorgang aus dem Journal löschen. Ein Abbruch
    hinterlässt höchstens eine `.part`-Datei (wird beim Wiederanlauf entfernt)
    oder eine fertige Datei ohne Datensatz (wird gemeldet und nie gelöscht).
    """

    def __init__(self, path):
        self.path = os.fspath(path)
        zustand = local_json_store.read(self.path, "glide-ai-journal", 1)
        self.ops = list((zustand.payload or {}).get("ops") or [])

    def _write(self):
        local_json_store.write_atomic(self.path, {"format": "glide-ai-journal", "version": 1, "ops": self.ops})

    def begin(self, op):
        self.ops.append(dict(op, started=now()))
        self._write()

    def finish(self, op_id):
        self.ops = [o for o in self.ops if o.get("id") != op_id]
        self._write()

    def recover(self, data_dir, known_storages):
        """Abgebrochene Vorgänge auflösen; Rückgabe: Liste von Befunden für die Anzeige."""
        befunde = []
        for op in list(self.ops):
            try:
                teil = managed_storage_path(data_dir, op.get("part")) if op.get("part") else None
                ziel = managed_storage_path(data_dir, op.get("storage")) if op.get("storage") else None
            except (TypeError, ValueError):
                befunde.append(("invalid_journal_path", str(op.get("id") or "unbekannt")))
                self.ops.remove(op)
                continue
            relative_part = str(op.get("part") or "")
            relative_ziel = str(op.get("storage") or "")
            if teil and os.path.isfile(teil):
                os.remove(teil)
                befunde.append(("removed_partial", relative_part))
            if relative_ziel and relative_ziel not in known_storages and ziel and os.path.isfile(ziel):
                befunde.append(("orphan_kept", relative_ziel))
            self.ops.remove(op)
        if befunde or not self.ops:
            self._write()
        return befunde


def store_document_file(source, data_dir, journal, max_bytes=512 * 1024 * 1024, fail_after_copy=None):
    """Kopiert eine Datei in die verwaltete Ablage. Rückgabe: Versionsdatensatz (noch nicht aktiviert).

    `fail_after_copy` ist nur für Prüfstände: wird nach dem Kopieren aufgerufen.
    """
    if os.path.islink(source):
        raise OSError("Symbolische Linkquellen sind für Dokumentimporte nicht erlaubt")
    groesse = os.path.getsize(source)
    if groesse > max_bytes:
        raise OSError("Datei zu groß für die verwaltete Ablage")
    frei = shutil.disk_usage(data_dir).free
    if frei < groesse + 64 * 1024 * 1024:
        raise OSError("Zu wenig freier Speicher für den Import")
    vid = new_id()
    name = safe_name(os.path.basename(source))
    storage = f"attachments/{vid}_{name}"
    part = f"attachments/.{vid}.part"
    os.makedirs(os.path.join(data_dir, "attachments"), exist_ok=True)
    journal.begin({"id": vid, "kind": "document_import", "storage": storage, "part": part})
    teil_pfad = managed_storage_path(data_dir, part)
    ziel_pfad = managed_storage_path(data_dir, storage)
    soll = sha256_file(source)
    with open(source, "rb") as quelle, open(teil_pfad, "xb") as ziel:
        shutil.copyfileobj(quelle, ziel, 1 << 20)
        ziel.flush()
        os.fsync(ziel.fileno())
    if fail_after_copy:
        fail_after_copy()
    if sha256_file(teil_pfad) != soll:
        os.remove(teil_pfad)
        journal.finish(vid)
        raise OSError("Prüfsumme nach dem Kopieren abweichend")
    if os.path.exists(ziel_pfad):
        os.remove(teil_pfad)
        journal.finish(vid)
        raise OSError("Zielname bereits belegt")
    os.replace(teil_pfad, ziel_pfad)
    return {"id": vid, "storage": storage, "sha256": soll, "size": groesse, "name": os.path.basename(source),
            "created": now(), "note": ""}


@dataclass(frozen=True)
class TextExtraction:
    status: str
    text: str | None = None
    message: str = ""


def _pdf_worker(connection, path, limit):
    """Isolierter PDF-Parser. Sendet nur ein begrenztes Textpaket zurück."""
    try:
        if os.name == "posix":
            import resource
            speicher = min(PDF_MAX_WORKER_MEMORY, 512 * 1024 * 1024)
            for welche in (resource.RLIMIT_AS, resource.RLIMIT_CPU):
                try:
                    if welche == resource.RLIMIT_AS:
                        resource.setrlimit(welche, (speicher, speicher))
                    else:
                        resource.setrlimit(welche, (PDF_MAX_SECONDS, PDF_MAX_SECONDS))
                except (ValueError, OSError):
                    connection.send(("limit_error", None,
                                     "POSIX-Ressourcenlimit konnte nicht aktiviert werden."))
                    return

        try:
            from pypdf import PdfReader
        except (ImportError, ModuleNotFoundError):
            connection.send(("backend_missing", None, ""))
            return

        reader = PdfReader(path, strict=False)
        if reader.is_encrypted:
            connection.send(("encrypted", None, ""))
            return
        seiten = len(reader.pages)
        if seiten > PDF_MAX_PAGES:
            connection.send(("resource_limit", None, ""))
            return

        teile = []
        rest = max(0, int(limit))
        ausgegeben = 0
        for page in reader.pages:
            if rest <= 0:
                break
            text = page.extract_text() or ""
            if text:
                anteil = text[:rest]
                teile.append(anteil)
                ausgegeben += len(anteil)
                rest -= len(anteil)
        text = "".join(teile)[:limit]
        connection.send(("ok", text, ""))
    except Exception as exc:
        connection.send(("parse_error", None, str(exc)[:500]))
    finally:
        try:
            connection.close()
        except Exception:
            pass


def _assign_windows_job(process):
    """Begrenzt einen Worker über ein Windows-Job-Object. Kein zusätzliches Paket nötig."""
    if os.name != "nt":
        return None
    try:
        import ctypes
        kernel = ctypes.windll.kernel32
        job = kernel.CreateJobObjectW(None, None)
        if not job:
            return None
        class BasicLimit(ctypes.Structure):
            _fields_ = [
                ("PerProcessUserTimeLimit", ctypes.c_int64),
                ("PerJobUserTimeLimit", ctypes.c_int64),
                ("MinimumWorkingSetSize", ctypes.c_size_t),
                ("MaximumWorkingSetSize", ctypes.c_size_t),
                ("LimitFlags", ctypes.c_uint32),
                ("ActiveProcessLimit", ctypes.c_uint32),
                ("Affinity", ctypes.c_size_t),
                ("PriorityClass", ctypes.c_uint32),
                ("SchedulingClass", ctypes.c_uint32),
            ]
        class IOAccount(ctypes.Structure):
            _fields_ = [(n, ctypes.c_uint64) for n in (
                "ReadOperationCount", "WriteOperationCount", "OtherOperationCount",
                "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]
        class ExtendedLimit(ctypes.Structure):
            _fields_ = [("BasicLimitInformation", BasicLimit),
                        ("IoInfo", IOAccount),
                        ("ProcessMemoryLimit", ctypes.c_size_t),
                        ("JobMemoryLimit", ctypes.c_size_t),
                        ("PeakProcessMemoryUsed", ctypes.c_size_t),
                        ("PeakJobMemoryUsed", ctypes.c_size_t)]
        info = ExtendedLimit()
        # ACTIVE_PROCESS 0x8, JOB_MEMORY 0x200,
        # JOB_TIME 0x4 und KILL_ON_JOB_CLOSE 0x2000.
        info.BasicLimitInformation.LimitFlags = 0x0000200C
        info.BasicLimitInformation.ActiveProcessLimit = 1
        info.BasicLimitInformation.PerJobUserTimeLimit = PDF_MAX_SECONDS * 10_000_000
        info.JobMemoryLimit = PDF_MAX_WORKER_MEMORY
        if not kernel.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)):
            kernel.CloseHandle(job)
            return None
        handle = kernel.OpenProcess(0x1F0FFF, False, int(process.pid))
        if not handle or not kernel.AssignProcessToJobObject(job, handle):
            if handle:
                kernel.CloseHandle(handle)
            kernel.CloseHandle(job)
            return None
        kernel.CloseHandle(handle)
        return job
    except Exception:
        return None


def extract_pdf_worker(path, limit):
    """Spawned PDF worker with bounded output and enforced process termination."""
    try:
        kontext = multiprocessing.get_context("spawn")
    except ValueError:
        return TextExtraction("worker_error", message="Der PDF-Worker konnte nicht erstellt werden.")

    empfaenger, sender = kontext.Pipe(duplex=False)
    process = kontext.Process(target=_pdf_worker, args=(sender, path, int(limit)), name="glide-pdf-extractor")
    process.daemon = True
    try:
        process.start()
    except (OSError, RuntimeError):
        sender.close()
        empfaenger.close()
        return TextExtraction("worker_error", message="Der PDF-Worker konnte nicht gestartet werden.")

    sender.close()
    job = _assign_windows_job(process)
    if os.name == "nt" and job is None:
        process.terminate()
        process.join(timeout=1)
        if process.is_alive():
            process.kill()
            process.join(timeout=1)
        empfaenger.close()
        return TextExtraction("limit_error",
                              message="Das Windows-Job-Object konnte nicht eingerichtet werden.")
    try:
        if empfaenger.poll(PDF_MAX_SECONDS):
            try:
                status, text, message = empfaenger.recv()
                process.join(timeout=1)
                if process.is_alive():
                    process.terminate()
                    process.join(timeout=1)
                return TextExtraction(status, text, message)
            except (EOFError, OSError, TypeError, ValueError):
                return TextExtraction("worker_error", message="Die PDF-Worker-Kommunikation war ungültig.")

        process.terminate()
        process.join(timeout=1)
        if process.is_alive():
            process.kill()
            process.join(timeout=1)
        return TextExtraction("timeout", message="Die PDF-Auswertung wurde wegen der Zeitgrenze beendet.")
    finally:
        empfaenger.close()
        if job is not None:
            try:
                import ctypes
                ctypes.windll.kernel32.CloseHandle(job)
            except Exception:
                pass


def extract_text_status(path, limit=MAX_INDEX_TEXT):
    """Sichere Extraktionsprojektion mit getrennten Backend-, Dateiformat- und Fehlerzuständen."""
    if not isinstance(path, str) or not path:
        return TextExtraction("missing", message="Keine Dokumentdatei angegeben.")
    try:
        groesse = os.path.getsize(path)
    except OSError:
        return TextExtraction("missing", message="Die Dokumentdatei fehlt oder ist nicht lesbar.")
    endung = os.path.splitext(path)[1].lower()
    if endung not in TEXT_SUFFIXES:
        return TextExtraction("unsupported")
    if groesse > (PDF_MAX_BYTES if endung == ".pdf" else MAX_FILE_BYTES):
        return TextExtraction("resource_limit")
    if endung == ".pdf":
        return extract_pdf_worker(path, limit)
    endung = os.path.splitext(path)[1].lower()
    try:
        if endung == ".docx":
            with zipfile.ZipFile(path) as z:
                info = z.getinfo("word/document.xml")
                if info.file_size > 20 * 1024 * 1024:
                    return TextExtraction("resource_limit")
                roh = z.read(info)
                # Keine DTD: schließt Entity-Expansion und externe Entitäten aus,
                # ohne neue Abhängigkeit (defusedxml wäre freigabepflichtig).
                if b"<!DOCTYPE" in roh or b"<!ENTITY" in roh:
                    return TextExtraction("unsafe")
                wurzel = ET.fromstring(roh)
            teile = [t.text or "" for t in wurzel.iter() if t.tag.endswith("}t")]
            return TextExtraction("ok", " ".join(teile)[:limit])
        with open(path, "rb") as f:
            roh = f.read(limit * 4)
        text = roh.decode("utf-8", errors="replace")
        if endung in (".html", ".htm", ".svg", ".xml"):
            text = html.unescape(re.sub(r"<[^>]+>", " ", text))
        elif endung == ".rtf":
            text = re.sub(r"\\[a-z]+-?\d* ?|[{}]", " ", text)
        return TextExtraction("ok", text[:limit])
    except (OSError, KeyError, zipfile.BadZipFile, ET.ParseError, ValueError):
        return TextExtraction("parse_error")


def extract_text(path, limit=MAX_INDEX_TEXT):
    """Bestehender Schnitt: nur Text bei Erfolg, sonst None."""
    result = extract_text_status(path, limit)
    return result.text if result.status == "ok" else None


class TextIndex:
    """Abgeleiteter Suchindex für Dokumentversionen; jederzeit neu erzeugbar, nie Primärdaten."""

    def __init__(self):
        self.texts = {}

    def rebuild(self, workspace, data_dir):
        neu = {}
        self.errors = {}
        for did, d in workspace.documents.items():
            if not d["versions"]:
                continue
            v = d["versions"][-1]
            schluessel = (did, v["id"])
            if schluessel in self.texts:
                neu[schluessel] = self.texts[schluessel]
                continue
            try:
                path = managed_storage_path(data_dir, v["storage"])
            except (TypeError, ValueError):
                neu[schluessel] = None
                self.errors[schluessel] = "invalid_path"
                continue
            if os.path.splitext(path)[1].lower() == ".pdf":
                # Die GUI startet PDF-Vorschauen über einen isolierten Prozess.
                # Der Suchindex bleibt synchron ohne blockierende PDF-Extraktion.
                neu[schluessel] = None
                continue
            neu[schluessel] = extract_text(path)
        self.texts = neu
        return self

    def search(self, workspace, query, limit=50):
        q = content_search.search_key(query)
        if not q:
            return []
        words = q.split()
        treffer = []
        for did, d in workspace.documents.items():
            felder = content_search.search_key(" ".join([
                d["title"], d["description"], d["category"], " ".join(d["labels"]),
                " ".join(v["name"] for v in d["versions"])
            ]))
            text = next((t for (x, _v), t in self.texts.items() if x == did and t), "") or ""
            if all(word in felder for word in words):
                treffer.append((did, "meta"))
            elif all(word in content_search.search_key(text) for word in words):
                treffer.append((did, "text"))
            if len(treffer) >= limit:
                break
        return treffer


# --- Export ------------------------------------------------------------------------
def package_file_signature(path):
    """Unveränderliche Dateikennung für die Prüfung zwischen Auswahl und ZIP-Export."""
    try:
        info = os.lstat(os.fspath(path))
    except OSError:
        raise
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
        raise ValueError("Paketdatei muss eine reguläre Datei und darf kein Symlink sein")
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _package_name(name):
    if not isinstance(name, str):
        raise ValueError("Paketname muss Text sein")
    name = unicodedata.normalize("NFC", name.replace("\\", "/"))
    teile = name.split("/")
    if (not name or name.startswith("/") or ":" in name or "\x00" in name or
            any(teil in ("", ".", "..") or teil.rstrip(" .") != teil for teil in teile)):
        raise ValueError(f"unzulässiger Paketname: {name}")
    if re.match(r"^[A-Za-z]:", name):
        raise ValueError(f"unzulässiger Paketname: {name}")
    for teil in teile:
        basis = teil.split(".", 1)[0].upper()
        if basis in {"CON", "PRN", "AUX", "NUL"} or re.fullmatch(r"(COM|LPT)[1-9]", basis):
            raise ValueError(f"reservierter Paketname: {name}")
    return name


@dataclass(frozen=True)
class PackageFileSelection:
    signature: tuple
    sha256: str


class PackageFileContentChanged(OSError):
    def __init__(self, path):
        self.file_name = os.path.basename(path)
        super().__init__(f"Dateiinhalt seit Auswahl verändert: {self.file_name}")


@contextmanager
def _checked_package_file(path, expected_signature=None):
    signature = package_file_signature(path)
    name = os.path.basename(path)
    if expected_signature is not None and signature != expected_signature:
        raise OSError(f"Datei seit Auswahl verändert: {name}")
    if signature[2] > MAX_PACKAGE_FILE_BYTES:
        raise ValueError("Kontextpaket überschreitet die Größenbegrenzung")

    def opener(file_path, flags):
        return os.open(file_path, flags | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0))

    with open(path, "rb", opener=opener) as source:
        opened = os.fstat(source.fileno())
        opened_signature = package_file_signature_from_stat(opened)
        # Windows liefert ctime für Pfad und Handle aus verschiedenen Quellen.
        if not stat.S_ISREG(opened.st_mode) or package_file_identity(opened_signature) != package_file_identity(signature):
            raise OSError(f"Datei während des Paketexports verändert: {name}")
        yield source, signature
        if (package_file_signature_from_stat(os.fstat(source.fileno())) != opened_signature
                or package_file_signature(path) != signature):
            raise OSError(f"Datei während des Paketexports verändert: {name}")


def _package_chunks(file):
    return iter(lambda: file.read(1 << 20), b"")


def capture_package_file(path, expected_signature=None):
    """Erfasst die bei Auswahl gelesenen Bytes blockweise und prüft das Handle."""
    path = os.fspath(path)
    digest = hashlib.sha256()
    size = 0
    with _checked_package_file(path, expected_signature) as (source, signature):
        for chunk in _package_chunks(source):
            size += len(chunk)
            if size > MAX_PACKAGE_FILE_BYTES:
                raise ValueError("Kontextpaket überschreitet die Größenbegrenzung")
            digest.update(chunk)
        if size != signature[2]:
            raise PackageFileContentChanged(path)
    return PackageFileSelection(signature, digest.hexdigest())


def _write_package_entry(archive, name, source, expected, manifest_files, total_size):
    digest = hashlib.sha256()
    size = 0
    with archive.open(name, "w", force_zip64=True) as output:
        def write_chunks(chunks):
            nonlocal size
            for chunk in chunks:
                size += len(chunk)
                if size > MAX_PACKAGE_FILE_BYTES or total_size[0] + size > MAX_PACKAGE_BYTES:
                    raise ValueError("Kontextpaket überschreitet die Größenbegrenzung")
                output.write(chunk)
                digest.update(chunk)

        if isinstance(source, bytes):
            write_chunks((source,))
        else:
            path = os.fspath(source)
            expected_signature = expected.signature if isinstance(expected, PackageFileSelection) else expected
            with _checked_package_file(path, expected_signature) as (source_file, signature):
                write_chunks(_package_chunks(source_file))
            if size != signature[2] or (isinstance(expected, PackageFileSelection)
                                        and digest.hexdigest() != expected.sha256):
                raise PackageFileContentChanged(path)
    total_size[0] += size
    manifest_files.append({"path": name, "size": size, "sha256": digest.hexdigest()})


def package_file_signature_from_stat(info):
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def package_file_identity(info):
    """Plattformgleicher Teil einer Dateikennung: Gerät, Datei-ID, Größe, mtime.

    Nimmt ein Stat-Ergebnis oder eine Kennung aus `package_file_signature`.
    """
    if hasattr(info, "st_ino"):  # os.stat_result ist selbst ein Tupel
        return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)
    return tuple(info[:4])


def build_package(target, prompt_markdown, files, metadata, not_included=(), prompt_json=None):
    """Begrenzt und blockweise erstelltes ZIP mit Prüfsummen über die exportierten Bytes.

    `files`: (Paketname, Bytes/Quellpfad) oder zusätzlich eine bei Auswahl
    erfasste `PackageFileSelection` oder eine ältere Dateikennung. `prompt_json` ist der optionale vollständige
    Prompt-Backup-Eintrag. `not_included` nennt referenzierte, bewusst
    ausgelassene Inhalte. Das Ziel wird erst nach ZIP-Prüfung ersetzt.
    """
    if not isinstance(prompt_markdown, str) or not isinstance(metadata, dict):
        raise ValueError("Ungültige Paketdaten")
    if {"format", "version", "created", "files", "not_included"} & metadata.keys():
        raise ValueError("Paketmetadaten dürfen Manifestfelder nicht überschreiben")
    try:
        dateien = list(files)
        ausgelassen = list(not_included)
    except TypeError:
        raise ValueError("Ungültige Paketdateiliste") from None
    prompt_bytes = prompt_markdown.encode("utf-8")
    intern = [("PROMPT.md", prompt_bytes, None)]
    if prompt_json is not None:
        if not isinstance(prompt_json, bytes):
            raise ValueError("JSON-Backup muss als Bytes vorliegen")
        intern.append(("prompt.json", prompt_json, None))
    if len(dateien) + len(intern) + 1 > MAX_PACKAGE_FILES:
        raise ValueError("Zu viele Dateien für ein Kontextpaket")

    ziel = os.path.abspath(os.fspath(target))
    verzeichnis = os.path.dirname(ziel) or "."
    if not os.path.isdir(verzeichnis):
        raise OSError("Zielordner für das Kontextpaket ist nicht verfügbar")

    normalisierte_dateien = []
    for eintrag in dateien:
        if not isinstance(eintrag, (tuple, list)) or len(eintrag) not in (2, 3):
            raise ValueError("Ungültiger Paketeintrag")
        name, quelle = eintrag[:2]
        signature = eintrag[2] if len(eintrag) == 3 else None
        normalisierte_dateien.append((name, quelle, signature))

    reserviert = {"prompt.md", "prompt.json", "manifest.json"}
    namen = set(reserviert)
    gepruefte = list(intern)
    bedarf = sum(len(daten) for _name, daten, _signature in intern)
    if any(len(daten) > MAX_PACKAGE_FILE_BYTES for _name, daten, _signature in intern):
        raise ValueError("Kontextpaket überschreitet die Größenbegrenzung")
    for name, quelle, signature in normalisierte_dateien:
        name = _package_name(name)
        schluessel = name.casefold()
        if schluessel in namen:
            raise ValueError(f"doppelter oder reservierter Paketname: {name}")
        namen.add(schluessel)
        if isinstance(quelle, bytes):
            groesse = len(quelle)
        else:
            quellpfad = os.path.abspath(os.fspath(quelle))
            if quellpfad == ziel:
                raise ValueError("Paketdatei darf nicht zugleich das Exportziel sein")
            aktuelle_signatur = package_file_signature(quelle)
            groesse = aktuelle_signatur[2]
            erwartet = signature.signature if isinstance(signature, PackageFileSelection) else signature
            if erwartet is not None and aktuelle_signatur != erwartet:
                raise OSError(f"Datei seit Auswahl verändert: {os.path.basename(os.fspath(quelle))}")
        if groesse > MAX_PACKAGE_FILE_BYTES or bedarf + groesse > MAX_PACKAGE_BYTES:
            raise ValueError("Kontextpaket überschreitet die Größenbegrenzung")
        bedarf += groesse
        gepruefte.append((name, quelle, signature))

    if shutil.disk_usage(verzeichnis).free < bedarf + 16 * 1024 * 1024:
        raise OSError("Zu wenig freier Speicher für das Paket")
    manifest = {"format": "glide-context-package", "version": 1, "created": now(), **metadata,
                "files": [], "not_included": ausgelassen}
    json.dumps(manifest, ensure_ascii=False)
    fd, temp = tempfile.mkstemp(prefix=f".{os.path.basename(ziel)}.", suffix=".tmp", dir=verzeichnis)
    os.close(fd)
    gesamt = [0]
    try:
        with zipfile.ZipFile(temp, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, quelle, signature in gepruefte:
                _write_package_entry(archive, name, quelle, signature, manifest["files"], gesamt)
            manifest_bytes = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
            if gesamt[0] + len(manifest_bytes) > MAX_PACKAGE_BYTES:
                raise ValueError("Kontextpaket überschreitet die Größenbegrenzung")
            archive.writestr("manifest.json", manifest_bytes)
        with zipfile.ZipFile(temp) as pruefung:
            if pruefung.testzip() is not None:
                raise OSError("Paket beschädigt")
        os.replace(temp, ziel)
    finally:
        if os.path.exists(temp):
            os.remove(temp)
    return manifest


def consistency(workspace, page_ids, trash_page_ids=()):
    """Bezüge zwischen Begleitdatei und Aufgabenformat prüfen; ändert nichts.

    Prompt-Daten zu einer Seite im Papierkorb gelten als ruhend (kehren mit der
    Seite zurück); ohne Seite und ohne Papierkorbeintrag als verwaist.
    """
    befunde = {"orphan_prompts": [], "dormant_prompts": [], "missing_documents": [], "missing_relations": []}
    seiten, papierkorb = set(page_ids), set(trash_page_ids)
    for pid, p in workspace.prompts.items():
        if pid in papierkorb:
            befunde["dormant_prompts"].append(pid)
        elif pid not in seiten:
            befunde["orphan_prompts"].append(pid)
        for c in p["context"]:
            if c.get("kind") == "doc" and str(c.get("id")).split("@")[0] not in workspace.documents:
                befunde["missing_documents"].append((pid, c["id"]))
        for r in p["relations"]:
            if r["kind"] == "document" and r["target"] not in workspace.documents:
                befunde["missing_documents"].append((pid, r["target"]))
            if r["kind"] in ("follow_up", "correction", "review") and r["target"] not in seiten | papierkorb:
                befunde["missing_relations"].append((pid, r["target"]))
    return befunde


def document_integrity(workspace, data_dir):
    """Abgeleitete Datei-/Prüfsummenprüfung; ändert keine Dokumente oder Dateien."""
    befunde = []
    for did, document in workspace.documents.items():
        if not isinstance(document, dict):
            continue
        for version in document.get("versions") or []:
            storage = version.get("storage") if isinstance(version, dict) else None
            try:
                path = managed_storage_path(data_dir, storage) if storage else None
            except (TypeError, ValueError):
                befunde.append(("invalid_path", did, version.get("id")))
                continue
            if not path or not os.path.isfile(path):
                befunde.append(("missing_file", did, version.get("id")))
                continue
            expected = version.get("sha256")
            if not isinstance(expected, str) or sha256_file(path) != expected:
                befunde.append(("checksum_mismatch", did, version.get("id")))
    return tuple(befunde)


def load(path):
    """Primärdaten: unlesbare oder neuere Datei bleibt unverändert, Schreiben gesperrt."""
    zustand = local_json_store.read(path, FORMAT, VERSION, max_bytes=MAX_FILE_BYTES, quarantine=False)
    return Workspace(zustand.payload), zustand


def save(path, workspace):
    local_json_store.write_atomic(path, workspace.to_payload())
