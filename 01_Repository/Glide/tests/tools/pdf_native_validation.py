#!/usr/bin/env python3
# SPDX-License-Identifier: MPL-2.0
"""Reproduzierbarer PDF-Nativeingang; nur künstliche Dateien."""
from __future__ import annotations

import json
import multiprocessing
import os
from pathlib import Path
import platform
import resource
import tempfile
import time
import sys

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src" / "glide"
sys.path.insert(0, str(SRC))

import ai_workspace as aw


def peak_rss_kb():
    wert = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return wert if os.name != "posix" or sys.platform != "darwin" else wert // 1024


def main():
    multiprocessing.freeze_support()
    with tempfile.TemporaryDirectory(prefix="glide-pdf-native-", dir="/tmp") as tmp:
        root = Path(tmp)
        normal = root / "normal.pdf"
        damaged = root / "damaged.pdf"
        too_large = root / "too-large.pdf"
        damaged.write_bytes(b"%PDF-1.4\nnot a valid pdf\n")
        with too_large.open("wb") as f:
            f.truncate(aw.PDF_MAX_BYTES + 1)

        matrix = {}
        try:
            from pypdf import PdfWriter
            writer = PdfWriter()
            page = writer.add_blank_page(width=300, height=300)
            writer.add_metadata({"/Title": "Synthetic PDF"})
            with normal.open("wb") as f:
                writer.write(f)
        except ImportError:
            normal.write_bytes(b"%PDF-1.4\n")

        cases = (
            ("PDF-N01", normal),
            ("PDF-N02", damaged),
            ("PDF-N03", too_large),
        )
        for case_id, path in cases:
            start = time.perf_counter()
            result = aw.extract_text_status(str(path), 20_000)
            elapsed_ms = (time.perf_counter() - start) * 1000
            matrix[case_id] = {
                "status": result.status,
                "elapsed_ms": round(elapsed_ms, 3),
                "bytes": path.stat().st_size,
                "message": result.message[:500],
            }

        repetitions = []
        for _ in range(10):
            start = time.perf_counter()
            result = aw.extract_pdf_worker(str(normal), 20_000)
            repetitions.append({
                "status": result.status,
                "elapsed_ms": round((time.perf_counter() - start) * 1000, 3),
            })

        report = {
            "platform": platform.platform(),
            "system": platform.system(),
            "machine": platform.machine(),
            "python": platform.python_version(),
            "source_commit": os.environ.get("GLIDE_NATIVE_SOURCE_COMMIT", ""),
            "package_identity": os.environ.get("GLIDE_NATIVE_PACKAGE_ID", "source-checkout"),
            "cases": matrix,
            "repeated_worker": repetitions,
            "peak_parent_rss_kb": peak_rss_kb(),
            "worker_limit_bytes": aw.PDF_MAX_WORKER_MEMORY,
            "worker_timeout_seconds": aw.PDF_MAX_SECONDS,
            "worker_output_limit": aw.MAX_INDEX_TEXT,
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
