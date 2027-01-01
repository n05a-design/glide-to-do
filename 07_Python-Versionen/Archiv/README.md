# Archiv – Python-Versionen

Stand 01.01.2027 · Glide 1.4.6 · aktuelle Python-Lieferung 1.4.6

Hier liegen die Hauptdateien 1.3.1 bis 1.4.5. Glide 1.4.5 ist die veröffentlichte Vorabversion. Glide 1.3.0 steht nur noch in der Git-Historie.

Die frühere Archivregel bezog sich auf die abgelösten Hauptdateien `Glide-Aufgaben-und-Listen_v<Version>.pyw`: 3.65.0, 3.66.0, 3.67.0, 3.68.0, 3.69.0 und 3.70.0 (letzte Version der Entwicklungsreihe). Die aktuelle 1.0.0 liegt eine Ebene höher; sie gilt trotz kleinerer Nummer als neueste Version (offizieller Versionsschnitt, `release_notes.release_rank`). 3.64.0 fiel damit aus den sieben neuesten Versionen und bleibt in der Git-Historie. Für die nie gelieferte 3.48.0 wird keine Archivdatei erzeugt.

Aufbewahrt werden höchstens die sieben neuesten Projektversionen. Die überalterte 3.45.0 wurde beim Versionswechsel 3.50.2 nach der bestehenden Regel lokal bytegleich gesichert und aus dem aktiven Baum genommen; sämtliche Vorfassungen bleiben über Git abrufbar. `scripts/pflege/ablage_kuerzen.py` prüft die Altersgrenze. Diese README wird als aktuelle Ablageübersicht gepflegt; sie ist kein eingefrorener Altversionsbeleg.

Die aktuelle Lieferdatei gehört eine Ebene höher. Bytegleichheit zur Quelle wird beim tatsächlichen Lieferabschluss hergestellt; ein neuerer Prüfkandidat darf davon getrennt sein. Keine Ordnerkopien ganzer Stände – Vorfassungen der Module trägt Git.

Ältere Fassungen nur mit getrennter Ablage (`GLIDE_DATA_DIR`) starten. Sie brauchen passende Module ihres historischen Standes; die heutigen Module eine Ebene höher sind kein garantierter kompatibler Laufzeitstand. Einen Bestand aus einer neueren Formatstufe nur mit belegtem Altleser-Schreibschutz öffnen.
