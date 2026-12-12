# GLIDE – PHASE III
## D – Production Integrity & Regression Closure

**Repository:** https://github.com/n05a-design/glide-to-do
**Owner-Freigabe:** Produktionsrunde 1.3.0
**Rolle:** Produktintegrität und fachliche Regression

### 1. Auftrag

Behebe die bestätigten Produktfehler aus den Testabdeckungs-, Codequalitäts- und Integritätsanalysen vom 05.12.2026.

Nutze vorhandene Reproduktionsfälle, Patches und lokale Commits.

Keine erneute allgemeine Codeanalyse.

### 2. Dateideskriptor-Leck

Bei Auswahl eines Ordners als Sicherungsquelle bleibt laut Testabdeckungsbericht ein Dateideskriptor offen.

Reproduziere den Fehler auf dem aktuellen Main.

Korrigiere den Ressourcenlebenszyklus.

Prüfe:

- Ungültige Sicherungsquelle.
- Fehler beim Öffnen.
- Verzeichnis statt Datei.
- Abbruch.
- Wiederholte Fehlversuche.
- Erfolgreiche Wiederherstellung.

Die Anzahl geöffneter Ressourcen darf nach abgeschlossener Verarbeitung nicht anwachsen.

### 3. Datumsvalidierung

Ein KI-Änderungsvorschlag mit `2026-02-31` wird laut Bericht ohne Validierung übernommen.

Ergänze eine konsistente fachliche Datumsprüfung vor jeder betroffenen Mutation.

Ungültige Eingaben werden kontrolliert abgewiesen.

Keine stillschweigende Normalisierung in ein anderes Datum.

Prüfe Schaltjahre, Monatsgrenzen, ungültige Datumswerte und vollständiges Rollback.

### 4. Shell-Schriftprovider

Befund:

`_app_control_font_provider` ruft das undefinierte `ui_font` auf.

Verifiziere die tatsächliche Ursache und binde den vorgesehenen Fontprovider an, voraussichtlich `app_font`.

Ergänze einen Regressionstest.

Stimme die native Sichtprüfung der betroffenen Shell-Controls mit Auftrag E ab.

### 5. Bento-Theme-Fehler

In `glide_bento/card.py` befindet sich ein unerreichbarer Codeblock zur Aktualisierung des Aktionsknopfs beim Themenwechsel.

Reproduziere die tatsächliche Auswirkung.

Korrigiere den Theme-Lebenszyklus.

Erhalte:

- fill_key.
- Bestehende semantische Oberflächenrollen.
- Light-/Dark-Wechsel.
- Akzentfarben.
- Öffentliche Komponenten-API.

Komponentenversion nach D104 bestimmen und mit Auftrag A/C/E abstimmen.

### 6. Anhangsintegrität schützen

PR #216 hat den SHA-256-Inhaltsschutz für ausgewählte Anhänge integriert.

Dieser Vertrag bleibt verbindlich.

Prüfe insbesondere die noch vorhandenen Aufrufe von build_package mit reiner Dateikennung.

Ermittle, ob produktive Aufrufer dadurch einen schwächeren Integritätsvertrag verwenden.

Sichere den tatsächlich vorgesehenen Exportweg ab, ohne ältere zulässige Aufrufverträge ungeprüft zu brechen.

Die Inhaltsprüfung muss sich auf exakt die exportierten Bytes beziehen.

### 7. Testabdeckung integrieren

Übernimm die bereits entwickelten 65 neuen Tests aus `testabdeckung-2026-12-05`.

Vergleiche sie mit dem aktuellen Main.

Entferne überholte Annahmen zu Windows-Dateikennungen.

Die beiden bisher erwarteten Fehlschläge müssen nach erfolgreicher Produktkorrektur als reguläre Tests bestehen.

Keine reine Coverage-Optimierung ohne fachlichen Nutzen.

### 8. Statische Qualitätsprüfung

Bereite die vorhandenen statischen Analysewerkzeuge als belastbare Qualitätssperre vor.

Prioritäten:

- Undefinierte Namen.
- Unerreichbarer Code.
- Unbeabsichtigte neue Totcode-Befunde.

Prüfe mit Mutationsgegenproben, dass tatsächliche Fehler erkannt werden.

Dynamische Tk-Callbacks, öffentliche APIs und Kompatibilitätsfassaden dürfen nicht fälschlich als unbenutzt entfernt werden.

Keine ungefragten neuen Runtime-Abhängigkeiten.

### 9. Produktions- und Liefervertrag

Führe für sämtliche Produktänderungen nach:

- Systemregister.
- Testregister.
- CHANGELOG.
- QA-Bericht.
- Architektur- und Funktionsdokumentation.
- Ressourcen- und Paketverträge.
- 07_Python-Versionen.
- Lieferparität.

Versionsanhebungen zentral mit Auftrag A abstimmen.

### 10. Abschluss

Liefere je Fehler:

- Reproduktion auf der alten Basis.
- Ursachenanalyse.
- Implementierte Korrektur.
- Rot-/Grün-Gegenprobe.
- Betroffene Komponenten.
- Verbleibende Risiken.

Anschließend vollständige lokale und GitHub-Regressionsprüfungen.

Alle Nachweise dauerhaft in OneDrive sichern.

P08 bleibt blockiert, PDF-Fail-close unverändert, M15 deaktiviert.

Keine eigenständigen Merges oder Releases.
