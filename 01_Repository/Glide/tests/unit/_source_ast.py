# SPDX-License-Identifier: MPL-2.0
"""Shared, read-only view of Python source for structural unit tests."""

import ast
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=2)
def _parse(path: str, source: bytes) -> ast.Module:
    return ast.parse(source, filename=path)


def source_tree(path: Path) -> ast.Module:
    """Parse the bytes we read. Callers must only inspect the shared tree."""
    path = path.resolve()
    return _parse(str(path), path.read_bytes())
