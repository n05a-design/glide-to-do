# SPDX-License-Identifier: MPL-2.0
"""Geteilter, nur lesend genutzter AST großer Quelldateien für Unit-Tests.

`ast.parse` von `app.pyw` kostet rund 1,8 s. Mehrere Tests lesen denselben
Baum; einmal je Prozess genügt. Schlüssel ist Pfad, Größe und mtime, damit
eine während des Laufs geänderte Datei neu gelesen wird. Aufrufer dürfen den
Baum nicht verändern.
"""
import ast
import functools
from pathlib import Path


@functools.lru_cache(maxsize=8)
def _parse(pfad, groesse, mtime_ns, encoding):
    return ast.parse(Path(pfad).read_text(encoding=encoding), filename=pfad)


def quellbaum(pfad, encoding="utf-8-sig"):
    pfad = Path(pfad).resolve()
    stand = pfad.stat()
    return _parse(str(pfad), stand.st_size, stand.st_mtime_ns, encoding)
