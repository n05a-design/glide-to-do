# SPDX-License-Identifier: MPL-2.0
"""G3 Lizenzseite und Berechtigungshaken in den Einstellungen (Bento 0.8.0, D114).

Künstliche Lizenzen, Test-Double-Prüfer (HMAC der Standardbibliothek mit
Zufallsschlüssel je Lauf) anstelle des vom Host injizierten Signaturprüfers.
"""
import base64
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sys
import tkinter as tk
import unittest

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from glide_bento import BentoContext  # noqa: E402
from glide_bento.license_view import LicenseView, license_pages  # noqa: E402
from glide_bento.settings_view import SettingsView  # noqa: E402
from glide_shell import licensing as lz  # noqa: E402
from glide_shell import settings_registry as sr  # noqa: E402

NOW = 1_800_000_000
_ROOT = None


def root():
    global _ROOT
    if _ROOT is None:
        try:
            _ROOT = tk.Tk()
        except tk.TclError as exc:
            if os.environ.get("GLIDE_REQUIRE_TK") == "1":
                raise RuntimeError(f"GLIDE_REQUIRE_TK=1, Tk fehlt: {exc}") from exc
            _ROOT = False
    return _ROOT


class Pruefer:
    key_id = "test-1"

    def __init__(self):
        self._key = secrets.token_bytes(32)

    def sign(self, data):
        return hmac.new(self._key, data, hashlib.sha256).digest()

    def verify(self, payload, signature):
        return hmac.compare_digest(self.sign(payload), signature)


def dokument(p, **felder):
    payload = {"license_id": "L-1", "tier": "premium", "products": ["demo"], "features": [],
               "issued_at": NOW - 10, "licensee": "Test GmbH", "key_id": p.key_id, "expires_at": NOW + 86400 * 30}
    payload.update(felder)
    return json.dumps({"format": lz.FORMAT, "version": 1, "payload": payload,
                       "signature": base64.b64encode(p.sign(lz.canonical_payload(payload))).decode()})


def texte(widget):
    out = []
    try:
        out.append(str(widget.cget("text")))
    except tk.TclError:
        pass
    for kind in widget.winfo_children():
        out.extend(texte(kind))
    return out


class LizenzSeite(unittest.TestCase):
    def setUp(self):
        self.root = root()
        if not self.root:
            self.skipTest("Tk nicht verfügbar")
        self.win = tk.Toplevel(self.root)
        self.win.geometry("1000x700+10+10")
        self.p = Pruefer()
        self.e = lz.Entitlements("demo", {"demo.export_pdf", "demo.themes_extra"})
        self.importe = []

    def tearDown(self):
        self.win.destroy()
        self.root.update()

    def pump(self):
        for _ in range(3):
            self.root.update()

    def test_kostenlos_ohne_kauf_behauptung(self):
        v = LicenseView(self.win, BentoContext(), self.e, language="de", on_import=lambda: self.importe.append(1),
                        on_remove=lambda: None, feature_labels={"demo.export_pdf": "PDF-Export"})
        v.pack(fill="both", expand=True)
        self.pump()
        self.assertEqual(v.tier_label.cget("text"), "Kostenlos")
        alle = " ".join(texte(v))
        for verboten in ("Kaufen", "Preis", "€", "aktiviert", "gekauft"):
            self.assertNotIn(verboten, alle)
        self.assertIn("bleiben kostenlos", alle)
        self.assertEqual([b.cget("text") for b in v.actions.buttons], ["Lizenzdatei importieren"])
        v.actions.buttons[0].invoke()
        self.assertEqual(self.importe, [1])
        self.assertEqual({r["state"] for r in v.features_table.rows}, {"Nicht enthalten"})
        self.assertIn("PDF-Export", [r["feature"] for r in v.features_table.rows])

    def test_gueltige_und_abgelehnte_lizenz_aktualisieren_die_seite(self):
        v = LicenseView(self.win, BentoContext(), self.e, language="de", on_import=lambda: None, on_remove=self.e.clear)
        v.pack(fill="both", expand=True)
        self.e.load(dokument(self.p), self.p, now=NOW)
        self.pump()
        self.assertEqual(v.tier_label.cget("text"), "Premium")
        alle = " ".join(texte(v))
        self.assertIn("Test GmbH", alle)
        self.assertIn("Gültig bis", alle)
        self.assertEqual({r["state"] for r in v.features_table.rows}, {"Enthalten"})
        v.actions.buttons[1].invoke()  # Lizenz entfernen
        self.pump()
        self.assertEqual(v.tier_label.cget("text"), "Kostenlos")
        roh = json.loads(dokument(self.p))
        roh["payload"]["tier"] = "ecosystem_premium"
        self.e.load(json.dumps(roh), self.p, now=NOW)
        self.pump()
        self.assertEqual(v.tier_label.cget("text"), "Kostenlos")
        self.assertIn("Signatur ungültig", v.reason_label.cget("text"))

    def test_einstellungen_sperren_nur_premium_und_folgen_der_lizenz(self):
        reg = sr.SettingsRegistry(sr.shell_settings() + [
            sr.Setting("demo.pdf_quality", "choice", "normal", "export", "PDF quality", choices=("normal", "high"),
                       category="app", requires="demo.export_pdf")], categories=sr.standard_categories())
        draft = sr.SettingsDraft(reg, {})
        view = SettingsView(self.win, BentoContext(), reg, draft, language="en", initial="app",
                            pages=license_pages(self.e, on_import=lambda: None), is_entitled=self.e.is_entitled)
        view.pack(fill="both", expand=True)
        self.e.subscribe(lambda _e: view.refresh())
        self.pump()
        self.assertIn("license", view.nav_items)
        self.assertIs(view.nav_items["license"].master, view.nav_footer)
        zustand = lambda: str(view.controls["demo.pdf_quality"].winfo_children()[0].cget("state")) \
            if view.controls["demo.pdf_quality"].winfo_children() else str(view.controls["demo.pdf_quality"].cget("state"))
        self.assertEqual(zustand(), "disabled")
        # freie Einstellung bleibt bedienbar
        view.select("appearance")
        self.pump()
        frei = view.controls["shell.theme_mode"]
        kinder = frei.winfo_children() or [frei]
        self.assertTrue(all(str(k.cget("state")) != "disabled" for k in kinder if "state" in k.keys()))
        self.e.load(dokument(self.p), self.p, now=NOW)
        self.pump()
        view.select("app")
        self.pump()
        self.assertNotEqual(zustand(), "disabled")
        view.select("license")
        self.pump()
        seite = [w for w in view.content.winfo_children()]
        self.assertTrue(any(isinstance(w, LicenseView) or any(isinstance(c, LicenseView) for c in w.winfo_children())
                            for w in seite))

    def test_texte_folgen_der_kartenbreite(self):
        view = LicenseView(self.win, BentoContext(), self.e, on_import=lambda: None)
        view.pack(fill="both", expand=True)
        for breite in (1000, 420):
            self.win.geometry(f"{breite}x700")
            self.pump()
            label = view.tier_label
            self.assertLessEqual(abs(int(str(label.cget("wraplength"))) - (label.winfo_width() - 8)), 1)
            self.assertLess(label.winfo_width(), breite)

    def test_englisch(self):
        v = LicenseView(self.win, BentoContext(), self.e, language="en")
        v.pack()
        self.pump()
        self.assertEqual(v.tier_label.cget("text"), "Free")
        self.assertIsNone(v.actions)
        v.set_language("de")
        self.pump()
        self.assertEqual(v.tier_label.cget("text"), "Kostenlos")


if __name__ == "__main__":
    unittest.main()
