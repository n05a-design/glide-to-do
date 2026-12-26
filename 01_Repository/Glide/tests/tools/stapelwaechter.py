# SPDX-License-Identifier: MPL-2.0
"""Stapelauszug eines langsamen Prüffalls, ohne den geprüften Prozess zu gefährden.

`faulthandler.dump_traceback_later(..., repeat=True)` liest den Stapel aus einem
C-Thread ohne GIL. Läuft der Hauptthread dabei weiter, liest es ungültige Rahmen
und beendet den Prozess (Windows 0xC0000005, Linux SIGSEGV). Dieser Wächter läuft
als Python-Thread und hält beim Auszug das GIL, der Hauptthread steht so lange.

Grenze: Hält eine Blockade in C-Code selbst das GIL, erscheint kein Auszug. Das
Zeitlimit des Prüfwerkzeugs greift davon unabhängig. Der Wächter ändert kein
Zeitlimit und beendet nichts.
"""
import faulthandler
import sys
import threading


def starten(sekunden, datei=None):
    """Schreibt alle `sekunden` einen Auszug aller Threads; Rückgabe beendet den Wächter."""
    ziel = datei or sys.stderr
    ende = threading.Event()

    def wachen():
        while not ende.wait(sekunden):
            print(f"Stapelauszug nach weiteren {sekunden} s, der Fall läuft weiter:", file=ziel, flush=True)
            faulthandler.dump_traceback(file=ziel, all_threads=True)

    faden = threading.Thread(target=wachen, name="stapelwaechter", daemon=True)
    faden.start()

    def beenden():
        ende.set()
        faden.join(5)

    return beenden
