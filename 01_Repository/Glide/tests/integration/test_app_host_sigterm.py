# SPDX-License-Identifier: MPL-2.0
"""Isolated subprocess tests for D110/#233 external SIGTERM lifecycle handling."""
from __future__ import annotations

import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import unittest

REPO = Path(__file__).resolve().parents[2]
SRC_GLIDE = REPO / "src" / "glide"
APP_PATH = SRC_GLIDE / "app.pyw"
sys.path.insert(0, str(SRC_GLIDE))

from glide_shell import app_host  # noqa: E402


def _close_proc(proc: subprocess.Popen) -> str:
    try:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=5)
        return proc.stderr.read() if proc.stderr else ""
    finally:
        if proc.stdout:
            proc.stdout.close()
        if proc.stderr:
            proc.stderr.close()


def _wait_for_line(proc: subprocess.Popen, prefix: str, timeout: float = 15.0) -> str:
    deadline = time.monotonic() + timeout
    lines = []
    sel = selectors.DefaultSelector()
    sel.register(proc.stdout, selectors.EVENT_READ)
    try:
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            if not sel.select(timeout=min(remaining, 0.2)):
                if proc.poll() is not None:
                    break
                continue
            line = proc.stdout.readline()
            if not line:
                if proc.poll() is not None:
                    break
                continue
            stripped = line.strip()
            lines.append(stripped)
            if stripped.startswith(prefix):
                return stripped
    finally:
        sel.close()
    if proc.poll() is None:
        proc.kill()
        proc.wait(timeout=5)
    stderr = proc.stderr.read() if proc.stderr else ""
    raise AssertionError(
        f"Did not receive {prefix!r} from child (rc={proc.poll()}, lines={lines}, stderr={stderr!r})"
    )


def _child_env(data_dir: str) -> dict[str, str]:
    env = os.environ.copy()
    env["GLIDE_DATA_DIR"] = data_dir
    env["GLIDE_TEST_MODE"] = "1"
    env["PYTHONPATH"] = str(SRC_GLIDE)
    return env


class AppHostSigtermTests(unittest.TestCase):
    def test_install_signal_shutdown_uninstall_and_non_main_thread(self):
        results = {}
        done = threading.Event()

        def worker():
            try:
                results["hook"] = app_host.install_signal_shutdown(None, lambda: None)
            finally:
                done.set()

        thread = threading.Thread(target=worker)
        thread.start()
        self.assertTrue(done.wait(5))
        thread.join(5)
        self.assertTrue(callable(results["hook"]))
        results["hook"]()

        if sys.platform != "win32":
            sig = signal.SIGTERM
            sentinel = lambda *_a: None
            previous = signal.getsignal(sig)
            root = tk.Tk()
            self.addCleanup(root.destroy)
            root.withdraw()
            try:
                signal.signal(sig, sentinel)
                uninstall = app_host.install_signal_shutdown(root, lambda: None, poll_ms=50, signals=(sig,))
                self.assertIsNot(signal.getsignal(sig), sentinel)
                uninstall()
                self.assertIs(signal.getsignal(sig), sentinel)
            finally:
                signal.signal(sig, previous)

    @unittest.skipIf(sys.platform == "win32", "POSIX signal handlers")
    def test_reinstall_restores_original_handler_in_either_disposal_order(self):
        code = """
import signal
import tkinter as tk
from glide_shell import app_host, window_lifetime

root = tk.Tk()
root.withdraw()
window_lifetime.scope_for(root)

def timers():
    return set(root.tk.splitlist(root.tk.call("after", "info")))

def sentinel(*_args):
    pass

signal.signal(signal.SIGTERM, sentinel)
initial_timers = timers()
initial_bindings = root.bind("<Destroy>").strip()
for first_removed_first in (True, False):
    first = app_host.install_signal_shutdown(root, lambda: None)
    replaced_job, = timers() - initial_timers
    second = app_host.install_signal_shutdown(root, lambda: None, signals=(signal.SIGTERM,) * 2)
    if first_removed_first:
        first()
    active_handler = signal.getsignal(signal.SIGTERM)
    active_job, = timers() - initial_timers
    assert active_job != replaced_job, "The old polling timer is still active"
    assert active_handler is not sentinel
    second()
    first()
    assert signal.getsignal(signal.SIGTERM) is sentinel, "An old handler survived disposal"
    assert timers() == initial_timers
    assert root.bind("<Destroy>").strip() == initial_bindings

app_host.install_signal_shutdown(root, lambda: None)
root.destroy()
assert signal.getsignal(signal.SIGTERM) is sentinel
"""
        with tempfile.TemporaryDirectory() as tmp:
            result = subprocess.run(
                [sys.executable, "-B", "-c", code],
                capture_output=True,
                text=True,
                env=_child_env(tmp),
                timeout=15,
            )
        self.assertEqual(result.returncode, 0, result.stderr)

    @unittest.skipIf(sys.platform == "win32", "POSIX SIGTERM subprocess test")
    def test_cancelled_close_rearms_sigterm_and_restores_handler_on_destroy(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = """
import signal
import tkinter as tk
from glide_shell import app_host

root = tk.Tk()
root.withdraw()
calls = 0

def sentinel(*_args):
    pass

signal.signal(signal.SIGTERM, sentinel)

def close():
    global calls
    calls += 1
    if calls == 1:
        root.after_idle(lambda: print("CANCELLED", flush=True))
        return
    root.destroy()

app_host.install_signal_shutdown(root, close, poll_ms=20)
root.after(20, lambda: print("READY", flush=True))
root.mainloop()
assert calls == 2 and signal.getsignal(signal.SIGTERM) is sentinel
"""
            proc = subprocess.Popen(
                [sys.executable, "-B", "-c", code],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=_child_env(tmp),
            )
            try:
                _wait_for_line(proc, "READY")
                proc.send_signal(signal.SIGTERM)
                _wait_for_line(proc, "CANCELLED")
                proc.send_signal(signal.SIGTERM)
                self.assertEqual(proc.wait(timeout=5), 0)
            finally:
                _close_proc(proc)

    def _pinned_aqua_qa_active(self):
        import importlib.util
        guard = sys.modules.get("d104_qa_runtime_guard")
        if guard is None:
            if (os.environ.get("D104_REQUIRE_PINNED_SIGNAL_CONTRACT") == "1"
                    or importlib.util.find_spec("d104_qa_runtime_guard") is not None):
                self.fail("D104 pinned Aqua QA guard required but not active")
            return False
        self.assertTrue(guard._INSTALLED, "D104 Aqua QA guard not installed")
        self.assertEqual(guard.pinned_signal_contract(), "preserve-preinstalled-handler")
        return True

    @unittest.skipUnless(sys.platform == "darwin", "Aqua Tk signal contract")
    def test_aqua_default_sigterm_leaves_recovery_marker(self):
        pinned = self._pinned_aqua_qa_active()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            if sys.platform == "darwin":
                # Unbedingte Negativkontrolle fuer alle Aqua-Tk-Versionen (8.6/9.0/9.1+):
                # Ohne AppHost und ohne eigenen Handler beendet TkMacOSXSignalHandler
                # bei SIGTERM hart ohne Recovery-Marker-Bereinigung (rc != 0).
                dfl_marker = tmp_path / "dfl_tk_marker.txt"
                dfl_code = """
import signal, sys, tkinter as tk
from pathlib import Path
signal.signal(signal.SIGTERM, signal.SIG_DFL)
marker = Path(sys.argv[1])
marker.write_text("running", encoding="utf-8")
root = tk.Tk()
root.withdraw()
if sys.argv[2] == "pinned":
    from d104_qa_runtime_guard import pinned_signal_contract
    assert pinned_signal_contract() == "preserve-preinstalled-handler"
    assert root.tk.call("package", "provide", "Tk") == "9.1.0"
assert root.tk.call("tk", "windowingsystem") == "aqua"
root.after(20, lambda: print("READY", flush=True))
root.mainloop()
"""
                dfl_proc = subprocess.Popen(
                    [sys.executable, "-B", "-c", dfl_code, str(dfl_marker),
                     "pinned" if pinned else "regular"],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    env=_child_env(tmp),
                )
                try:
                    _wait_for_line(dfl_proc, "READY")
                    dfl_proc.send_signal(signal.SIGTERM)
                    dfl_rc = dfl_proc.wait(timeout=10)
                finally:
                    _close_proc(dfl_proc)
                if pinned:
                    self.assertEqual(dfl_rc, 1, "Pinned Aqua Tk must exit through Tcl_Exit(1) with SIG_DFL")
                else:
                    self.assertNotEqual(dfl_rc, 0, "Bare Aqua Tk must terminate on SIGTERM")
                self.assertTrue(dfl_marker.exists(), "Bare Aqua Tk must not clean synthetic recovery marker")

    @unittest.skipUnless(sys.platform == "darwin", "Pinned Aqua Tk signal contract")
    def test_aqua_pre_tk_signal_contract(self):
        if not self._pinned_aqua_qa_active():
            self.skipTest("Pinned Aqua signal contract is not applicable to regular Tk")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            if sys.platform == "darwin":
                pre_marker = tmp_path / "pre_tk_marker.txt"
                pre_code = """
import os, signal, sys, time, tkinter as tk
from pathlib import Path
marker = Path(sys.argv[1])
marker.write_text("running", encoding="utf-8")
def pre_handler(_signum, _frame):
    marker.unlink(missing_ok=True)
    raise SystemExit(0)
signal.signal(signal.SIGTERM, pre_handler)
root = tk.Tk()
root.withdraw()
tk_ver = str(root.tk.call("package", "present", "Tk"))
# A version string alone does not establish native source provenance.
from d104_qa_runtime_guard import pinned_signal_contract
contract = pinned_signal_contract()
assert root.tk.call("tk", "windowingsystem") == "aqua"
assert tk_ver == "9.1.0"
root.after(20, lambda: print(f"READY {contract}", flush=True))
root.mainloop()
"""
                pre_proc = subprocess.Popen(
                    [sys.executable, "-B", "-c", pre_code, str(pre_marker)],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    text=True,
                    env=_child_env(tmp),
                )
                try:
                    ready_line = _wait_for_line(pre_proc, "READY")
                    self.assertEqual(ready_line, "READY preserve-preinstalled-handler")
                    pre_proc.send_signal(signal.SIGTERM)
                    pre_rc = pre_proc.wait(timeout=10)
                finally:
                    _close_proc(pre_proc)
                self.assertEqual(pre_rc, 0, "Pinned Aqua Tk must preserve the preinstalled handler")
                self.assertFalse(pre_marker.exists(), "Preserved handler must clean synthetic marker")

    @unittest.skipIf(sys.platform == "win32", "POSIX SIGTERM subprocess test")
    def test_app_host_external_sigterm_runs_cleanup_on_main_thread(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            marker = tmp_path / "post_tk_marker.txt"
            report = tmp_path / "cleanup_report.json"
            post_code = """
import json, signal, sys, threading, time
from pathlib import Path
from glide_shell import app_host
from glide_shell.background import TaskQueue

marker = Path(sys.argv[1])
report_path = Path(sys.argv[2])
marker.write_text("running", encoding="utf-8")
main_tid = threading.get_ident()
host = app_host.AppHost()
root = host.create_root()
root.withdraw()
queue = TaskQueue(root, workers=1, poll_ms=50)
worker_started = threading.Event()
stop_worker = threading.Event()

def idle_job():
    worker_started.set()
    stop_worker.wait(5)
    return "done"

queue.submit(idle_job)
worker_started.wait(5)

cleanup_info = {}
def cleanup_step():
    stop_worker.set()
    closed = queue.close(wait=True)
    marker.unlink(missing_ok=True)
    cleanup_info["cleanup_tid"] = threading.get_ident()
    cleanup_info["main_tid"] = main_tid
    cleanup_info["queue_closed"] = closed
    cleanup_info["workers_alive"] = any(t.is_alive() for t in queue._threads)
    report_path.write_text(json.dumps(cleanup_info), encoding="utf-8")

host.add_shutdown(cleanup_step)
app_host.install_signal_shutdown(root, host.shutdown, poll_ms=25)
root.after(20, lambda: print("READY", flush=True))
root.mainloop()
"""
            proc = subprocess.Popen(
                [sys.executable, "-B", "-c", post_code, str(marker), str(report)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=_child_env(tmp),
            )
            try:
                _wait_for_line(proc, "READY")
                proc.send_signal(signal.SIGTERM)
                rc = proc.wait(timeout=10)
            finally:
                stderr = _close_proc(proc)
            self.assertEqual(rc, 0, f"Expected clean SIGTERM exit 0, got {rc}, stderr={stderr!r}")
            self.assertFalse(marker.exists(), "Synthetic recovery marker should be removed by shutdown cleanup")
            info = json.loads(report.read_text(encoding="utf-8"))
            self.assertEqual(info["cleanup_tid"], info["main_tid"])
            self.assertTrue(info["queue_closed"])
            self.assertFalse(info["workers_alive"])

    @unittest.skipIf(sys.platform == "win32", "POSIX SIGTERM subprocess test")
    def test_repeated_sigterm_terminates_blocked_cleanup(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = """
import threading
from glide_shell import app_host

host = app_host.AppHost()
root = host.create_root()
root.withdraw()
gate = threading.Event()

def blocked_close():
    print("CLEANUP_STARTED", flush=True)
    gate.wait(30)

app_host.install_signal_shutdown(root, blocked_close, poll_ms=20)
root.after(20, lambda: print("READY", flush=True))
root.mainloop()
"""
            proc = subprocess.Popen(
                [sys.executable, "-B", "-c", code],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=_child_env(tmp),
            )
            try:
                _wait_for_line(proc, "READY")
                proc.send_signal(signal.SIGTERM)
                _wait_for_line(proc, "CLEANUP_STARTED", timeout=10)
                proc.send_signal(signal.SIGTERM)
                rc = proc.wait(timeout=5)
            finally:
                _close_proc(proc)
            self.assertEqual(rc, -signal.SIGTERM)

    @unittest.skipIf(sys.platform == "win32", "POSIX SIGKILL subprocess test")
    def test_sigkill_preserves_recovery_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "recovery_marker.txt"
            code = """
import sys
from pathlib import Path
from glide_shell import app_host

marker = Path(sys.argv[1])
marker.write_text("running", encoding="utf-8")
host = app_host.AppHost()
root = host.create_root()
root.withdraw()
app_host.install_signal_shutdown(root, host.shutdown, poll_ms=20)
root.after(20, lambda: print("READY", flush=True))
root.mainloop()
"""
            proc = subprocess.Popen(
                [sys.executable, "-B", "-c", code, str(marker)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=_child_env(tmp),
            )
            try:
                _wait_for_line(proc, "READY")
                proc.send_signal(signal.SIGKILL)
                rc = proc.wait(timeout=5)
            finally:
                _close_proc(proc)
            self.assertEqual(rc, -signal.SIGKILL)
            self.assertTrue(marker.exists(), "SIGKILL must leave recovery marker intact")

    @unittest.skipIf(sys.platform == "win32", "POSIX SIGTERM subprocess test")
    def test_listapp_external_sigterm_clean_shutdown_and_data_integrity(self):
        self._listapp_shutdown("signal")

    @unittest.skipIf(sys.platform == "win32", "POSIX SIGTERM subprocess test")
    def test_listapp_forced_sigterm_enters_recovery_on_restart(self):
        self._listapp_shutdown("forced")

    def test_listapp_regular_close_preserves_data(self):
        self._listapp_shutdown("regular")

    def _listapp_shutdown(self, mode):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            code = """
import faulthandler, importlib.machinery, importlib.util, json, signal, sys, threading
from pathlib import Path

if hasattr(signal, "SIGUSR1"):
    faulthandler.register(signal.SIGUSR1, all_threads=True)
app_path = Path(sys.argv[1])
info_path = Path(sys.argv[2])
mode = sys.argv[3]
sys.path.insert(0, str(app_path.resolve().parent))
loader = importlib.machinery.SourceFileLoader("glide_sigterm_test", str(app_path))
mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(loader.name, loader))
sys.modules[loader.name] = mod
loader.exec_module(mod)
mod.ListApp.system_is_dark = lambda self: False

root = mod.tk.Tk()
root.geometry("1200x800+20+20")
app = mod.ListApp(root)
app.show_error = lambda *a, **k: None
app.show_warning = lambda *a, **k: None
app.show_info = lambda *a, **k: None
for _ask in ("ask_yes_no", "ask_yes_no_cancel"):
    def _blocked(*a, _ask=_ask, **k):
        print("UNEXPECTED_MODAL " + _ask + " " + repr(a[:1]), file=sys.stderr, flush=True)
        return None
    setattr(app, _ask, _blocked)
if mode == "restart":
    assert app._data_read_only and app._read_only_reason == "recovery"
    assert app._recovery_assessment.needs_recovery
    assert not app.save_items(show_error=False)
    assert app._close_after_confirmation()
    sys.exit(0)

item = app.new_item("D110 SIGTERM Referenzziel")
task_id = item["id"]
app.lists[0]["items"].append(item)
app.dirty = True
assert app.save_items(), "save_items failed"
assert not app.dirty, "dirty flag stayed set after save_items"

if mode == "forced":
    def blocked_cleanup():
        print("CLEANUP_STARTED", flush=True)
        threading.Event().wait(30)

    app.flush_inline_drafts = blocked_cleanup
elif mode == "regular":
    root.after_idle(app.on_close)

marker_file = str(app._recovery_guard.marker_path)
_, marker_rec, _ = app._recovery_guard._marker()
assert marker_rec and marker_rec.get("state") == "running", marker_rec
assert Path(mod.LOCK_FILE).exists(), "LOCK_FILE missing before SIGTERM"
info_path.write_text(json.dumps({
    "save_file": mod.SAVE_FILE,
    "lock_file": mod.LOCK_FILE,
    "marker_file": marker_file,
    "task_id": task_id,
}), encoding="utf-8")
root.after(20, lambda: print("READY", flush=True))
root.mainloop()
"""
            info_file = tmp_path / "listapp_paths.json"
            proc = subprocess.Popen(
                [sys.executable, "-B", "-c", code, str(APP_PATH), str(info_file), mode],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=_child_env(tmp),
            )
            try:
                if mode != "regular":
                    _wait_for_line(proc, "READY", timeout=20)
                    proc.send_signal(signal.SIGTERM)
                if mode == "forced":
                    _wait_for_line(proc, "CLEANUP_STARTED")
                    proc.send_signal(signal.SIGTERM)
                try:
                    rc = proc.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    # Diagnose statt stummer Zeitüberschreitung: Stack des hängenden Prozesses und Rückfragen erfassen.
                    if hasattr(signal, "SIGUSR1"):
                        proc.send_signal(signal.SIGUSR1)
                        time.sleep(1.0)
                    stderr = _close_proc(proc)
                    self.fail(f"ListApp {mode}: kein Ende nach SIGTERM innerhalb 15 s; stderr={stderr[-3000:]!r}")
            finally:
                stderr = _close_proc(proc)
            forced = mode == "forced"
            expected_rc = -signal.SIGTERM if forced else 0
            self.assertEqual(rc, expected_rc, f"ListApp {mode} exit {rc}, stderr={stderr!r}")
            info = json.loads(info_file.read_text(encoding="utf-8"))
            self.assertEqual(Path(info["lock_file"]).exists(), forced)
            marker_path = Path(info["marker_file"])
            marker_bytes = marker_path.read_bytes()
            self.assertEqual(json.loads(marker_bytes)["state"], "running" if forced else "clean")
            save_path = Path(info["save_file"])
            save_bytes = save_path.read_bytes()
            saved_data = json.loads(save_bytes)
            all_ids = [item.get("id") for lst in saved_data.get("lists", []) for item in lst.get("items", [])]
            self.assertIn(info["task_id"], all_ids)

            if forced:
                restarted = subprocess.run(
                    [sys.executable, "-B", "-c", code, str(APP_PATH), str(info_file), "restart"],
                    capture_output=True,
                    text=True,
                    env=_child_env(tmp),
                    timeout=20,
                )
                self.assertEqual(restarted.returncode, 0, restarted.stderr)
                self.assertEqual(save_path.read_bytes(), save_bytes)
                self.assertEqual(marker_path.read_bytes(), marker_bytes)
                self.assertFalse(Path(info["lock_file"]).exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
