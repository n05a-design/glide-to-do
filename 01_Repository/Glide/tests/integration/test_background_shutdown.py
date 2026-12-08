# SPDX-License-Identifier: MPL-2.0
"""Native TaskQueue regression without an application or database."""
import gc
import pathlib
import sys
import threading
import time
import tkinter as tk
import unittest
from unittest.mock import patch
import weakref

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "src" / "glide"))
from glide_shell.background import TaskQueue

WAIT = 5


class BackgroundShutdown(unittest.TestCase):
    def make_queue(self, root, *, workers=1, poll_ms=60000):
        work = TaskQueue(root, workers=workers, poll_ms=poll_ms)
        self.addCleanup(work.close, True)
        return work

    def pump_until(self, root, calls):
        deadline = time.monotonic() + WAIT
        while not calls and time.monotonic() < deadline:
            root.update()
            time.sleep(0.001)

    def park_worker(self, work, release):
        started = threading.Event()

        def run():
            started.set()
            release.wait(WAIT)

        job = work.submit(run)
        self.assertTrue(started.wait(WAIT))
        return job

    def test_owner_destroy_releases_ui_callback_with_worker_still_active(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        root.withdraw()
        owner = tk.Frame(root)
        work = self.make_queue(owner)
        started = threading.Event()
        release = threading.Event()
        self.addCleanup(release.set)

        def run():
            started.set()
            return release.wait(WAIT)

        variable = tk.StringVar(master=owner)
        reference = weakref.ref(variable)
        work.submit(run, on_done=variable.set)
        del variable
        self.assertTrue(started.wait(WAIT))
        owner.destroy()
        self.assertIsNone(reference(), "active job retained the Tk callback after owner destroy")
        release.set()
        self.assertTrue(work.close(wait=True))
        self.assertTrue(root.winfo_exists())

    def test_empty_repeat_submit_after_close(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        work = self.make_queue(root)
        self.assertTrue(work.close(wait=True))
        self.assertTrue(work.close())
        self.assertIsNone(work.submit(lambda: None))

    def test_buffered_running_and_pending_jobs_are_cancelled(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        work = self.make_queue(root)
        release = threading.Event()
        self.addCleanup(release.set)
        calls = []

        class Result:
            pass

        result = Result()
        ref = weakref.ref(result)
        buffered = work.submit(lambda value: value, result, on_done=calls.append)
        del result
        # A single worker starting its next job proves publication of the first.
        running = self.park_worker(work, release)
        queued = work.submit(calls.append, "queued")
        self.assertFalse(work.close(wait=True, timeout=0.01))
        self.assertIsNone(ref())
        release.set()
        self.assertTrue(work.close(wait=True))
        root.update()
        self.assertEqual(calls, [])
        self.assertEqual(work.pending(), 0)
        self.assertEqual(work.stats()["cancelled"], 3)
        for job in buffered, running, queued:
            self.assertTrue(job.cancelled)
            self.assertEqual(job.state, "cancelled")

    def test_noncooperative_workers_share_one_deadline(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        work = self.make_queue(root, workers=2)
        release = threading.Event()
        self.addCleanup(release.set)
        self.park_worker(work, release)
        self.park_worker(work, release)
        with patch("glide_shell.background.time.monotonic", side_effect=[10, 10, 10.75]), \
                patch.object(work._threads[0], "join") as first, \
                patch.object(work._threads[1], "join") as second:
            self.assertFalse(work.close(wait=True, timeout=1))
        first.assert_called_once_with(1)
        second.assert_called_once_with(0.25)
        self.assertFalse(work.close(wait=True, timeout=0))
        release.set()
        self.assertTrue(work.close(wait=True))

    def test_callback_close_stops_buffered_error_delivery(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        work = self.make_queue(root, poll_ms=1)
        release = threading.Event()
        self.addCleanup(release.set)
        calls = []

        def close_from_callback(value):
            calls.append(value)
            work.close()
            release.set()

        def fail():
            raise ValueError("buffered")

        success = work.submit(lambda: "delivered", on_done=close_from_callback)
        failure = work.submit(fail, on_error=calls.append)
        self.park_worker(work, release)
        self.pump_until(root, calls)
        self.assertTrue(work.close(wait=True))
        self.assertEqual(calls, ["delivered"])
        self.assertEqual((success.state, failure.state), ("done", "cancelled"))

    def test_error_delivered_on_tk_thread_without_worker_locals(self):
        root = tk.Tk()
        self.addCleanup(root.destroy)
        work = self.make_queue(root, poll_ms=1)
        release = threading.Event()
        self.addCleanup(release.set)
        calls = []

        def fail():
            worker_local = object()
            raise ValueError("worker failed", type(worker_local).__name__)

        job = work.submit(fail, on_error=lambda error: calls.append((threading.get_ident(), error)))
        self.park_worker(work, release)
        self.pump_until(root, calls)
        self.assertEqual(len(calls), 1)
        thread_id, error = calls[0]
        self.assertEqual(thread_id, threading.get_ident())
        self.assertIsInstance(error, ValueError)
        self.assertEqual(error.__traceback__.tb_frame.f_code.co_name, "fail")
        self.assertNotIn("worker_local", error.__traceback__.tb_frame.f_locals)
        self.assertEqual(job.state, "failed")
        self.assertEqual(work.stats()["errors"], 1)

    def test_three_root_lifecycles_under_active_load(self):
        with patch.object(sys, "unraisablehook") as unraisable:
            for index in range(3):
                with self.subTest(root=index):
                    root = tk.Tk()
                    root.withdraw()
                    if index == 0:
                        print(f"Native runtime: Python {sys.version.split()[0]}, "
                              f"Tk {root.tk.call('package', 'provide', 'Tk')}", flush=True)
                    errors = []
                    root.report_callback_exception = lambda *exc: errors.append(exc)
                    work = TaskQueue(root, workers=2)
                    started = threading.Event()

                    def run(stop):
                        started.set()
                        stop.wait(WAIT)
                        raise RuntimeError("expected worker error during shutdown")

                    variable = tk.StringVar(master=root)
                    reference = weakref.ref(variable)
                    job = work.submit(run, work.shutdown_event, on_error=variable.set)
                    del variable
                    try:
                        self.assertTrue(started.wait(WAIT))
                    finally:
                        root.destroy()
                        closed = work.close(wait=True, timeout=1)
                    self.assertTrue(closed)
                    self.assertIsNone(reference())
                    self.assertEqual(job.state, "cancelled")
                    self.assertEqual(errors, [])
                    self.assertFalse(any(t.name.startswith("glide-shell-task-") for t in threading.enumerate()))
                    del root, work
                    gc.collect()
            unraisable.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
