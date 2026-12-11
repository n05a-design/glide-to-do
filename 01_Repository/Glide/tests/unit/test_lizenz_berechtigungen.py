# SPDX-License-Identifier: MPL-2.0
"""G3 Lizenz- und Berechtigungsvertrag (Shell 0.17.0, D114), Tk-frei.

Der Prüfer hier ist ein Test-Double auf HMAC-SHA256 der Standardbibliothek mit
einem nur im Test erzeugten Zufallsschlüssel. Er steht für den vom Host
injizierten Signaturprüfer (Ed25519 aus einer etablierten Bibliothek) und ist
ausdrücklich kein Produktverfahren.
"""
import base64
import hashlib
import hmac
import json
from pathlib import Path
import secrets
import sys
import unittest

SRC = Path(__file__).resolve().parents[2] / "src" / "glide"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from glide_shell import licensing as lz  # noqa: E402

NOW = 1_800_000_000
PREMIUM = {"steps.export_pdf", "steps.pro_templates"}


class TestPruefer:
    def __init__(self, key_id="test-1"):
        self.key_id = key_id
        self._key = secrets.token_bytes(32)

    def sign(self, payload_bytes):
        return hmac.new(self._key, payload_bytes, hashlib.sha256).digest()

    def verify(self, payload, signature):
        return hmac.compare_digest(self.sign(payload), signature)


def dokument(pruefer, **felder):
    payload = {"license_id": "L-1", "tier": "premium", "products": ["steps"], "features": [],
               "issued_at": NOW - 10, "licensee": "Test", "key_id": pruefer.key_id}
    payload.update(felder)
    payload = {k: v for k, v in payload.items() if v is not None}
    sig = base64.b64encode(pruefer.sign(lz.canonical_payload(payload))).decode("ascii")
    return json.dumps({"format": lz.FORMAT, "version": lz.VERSION, "payload": payload, "signature": sig})


class Vertrag(unittest.TestCase):
    def setUp(self):
        self.p = TestPruefer()
        self.e = lz.Entitlements("steps", PREMIUM)

    def test_ohne_lizenz_bleiben_freie_funktionen_frei(self):
        self.assertEqual(self.e.tier, "free")
        self.assertTrue(self.e.is_entitled("steps.edit_tracks"))
        self.assertFalse(self.e.is_entitled("steps.export_pdf"))
        with self.assertRaises(lz.NotEntitled) as ctx:
            self.e.require("steps.export_pdf")
        self.assertEqual(ctx.exception.reason, "no_license")
        self.e.require("steps.edit_tracks")

    def test_gueltige_lizenz_schaltet_frei(self):
        v = self.e.load(dokument(self.p), self.p, now=NOW)
        self.assertTrue(v.valid, v.reason)
        self.assertEqual(self.e.tier, "premium")
        self.e.require("steps.export_pdf")

    def test_merkmalsliste_begrenzt(self):
        self.e.load(dokument(self.p, features=["steps.export_pdf"]), self.p, now=NOW)
        self.assertTrue(self.e.is_entitled("steps.export_pdf"))
        self.assertFalse(self.e.is_entitled("steps.pro_templates"))

    def test_manipulation_und_fremder_schluessel(self):
        roh = json.loads(dokument(self.p))
        roh["payload"]["tier"] = "ecosystem_premium"
        self.assertEqual(self.e.load(json.dumps(roh), self.p, now=NOW).reason, "bad_signature")
        fremd = TestPruefer("test-1")
        self.assertEqual(self.e.load(dokument(fremd), self.p, now=NOW).reason, "bad_signature")
        self.assertEqual(self.e.load(dokument(TestPruefer("x")), self.p, now=NOW).reason, "unknown_key")
        self.assertFalse(self.e.is_entitled("steps.export_pdf"))

    def test_standardpruefer_vertraut_nichts(self):
        self.assertEqual(self.e.load(dokument(self.p), lz.RejectingVerifier(), now=NOW).reason, "bad_signature")

    def test_produkt_und_oekosystem(self):
        self.assertEqual(self.e.load(dokument(self.p, products=["glide"]), self.p, now=NOW).reason, "other_product")
        self.assertTrue(self.e.load(dokument(self.p, tier="ecosystem_premium", products=[]), self.p, now=NOW).valid)

    def test_laufzeit_und_uhrabweichung(self):
        abgelaufen = dokument(self.p, issued_at=NOW - 1000, expires_at=NOW - 500)
        self.assertTrue(self.e.load(abgelaufen, self.p, now=NOW, clock_skew=600).valid)
        self.assertEqual(self.e.load(abgelaufen, self.p, now=NOW, clock_skew=100).reason, "expired")
        zukunft = dokument(self.p, issued_at=NOW + 10_000)
        self.assertEqual(self.e.load(zukunft, self.p, now=NOW, clock_skew=100).reason, "not_yet_valid")
        # Zurückgestellte Uhr: zuletzt gesehene Zeit des Hosts gilt
        bald = dokument(self.p, issued_at=NOW - 1000, expires_at=NOW + 50)
        self.assertEqual(self.e.load(bald, self.p, now=NOW, last_seen=NOW + 500, clock_skew=0).reason, "expired")

    def test_entwicklungslizenz_isoliert(self):
        dev = dokument(self.p, tier="development")
        self.assertEqual(self.e.load(dev, self.p, now=NOW).reason, "development_not_allowed")
        test_e = lz.Entitlements("steps", PREMIUM, allow_development=True)
        self.assertTrue(test_e.load(dev, self.p, now=NOW).valid)

    def test_fehlerhafte_dokumente_werden_abgelehnt_ohne_absturz(self):
        faelle = ["", "{}", "[]", "x" * (lz.MAX_DOCUMENT_BYTES + 1), json.dumps({"format": lz.FORMAT, "version": 1}),
                  json.dumps({"format": lz.FORMAT, "version": 1, "payload": {"license_id": "L", "tier": "free"},
                              "signature": ""}),
                  json.dumps({"format": lz.FORMAT, "version": 1, "payload": {"license_id": "L", "tier": "premium",
                              "evil": 1}, "signature": ""}),
                  json.dumps({"format": lz.FORMAT, "version": 1, "payload": {"license_id": "L", "tier": "premium"},
                              "signature": "!!"})]
        for roh in faelle:
            v = self.e.load(roh, self.p, now=NOW)
            self.assertFalse(v.valid)
            self.assertTrue(v.reason.startswith("malformed"), (roh[:40], v.reason))

    def test_pruefer_ausnahme_ist_ablehnung(self):
        class Kaputt:
            key_id = "test-1"

            def verify(self, payload, signature):
                raise RuntimeError("boom")
        self.assertEqual(self.e.load(dokument(self.p), Kaputt(), now=NOW).reason, "bad_signature")

    def test_beobachter_und_zuruecksetzen(self):
        gesehen = []
        weg = self.e.subscribe(lambda e: gesehen.append(e.tier))
        self.e.load(dokument(self.p), self.p, now=NOW)
        self.e.clear()
        weg()
        self.e.load(dokument(self.p), self.p, now=NOW)
        self.assertEqual(gesehen, ["premium", "free"])

    def test_ungueltige_merkmals_ids(self):
        with self.assertRaises(ValueError):
            lz.Entitlements("steps", {"Export"})
        with self.assertRaises(ValueError):
            lz.feature_ids(["a"])

    def test_kanonische_nutzlast_stabil(self):
        self.assertEqual(lz.canonical_payload({"b": 1, "a": "ä"}), '{"a":"ä","b":1}'.encode("utf-8"))

    def test_kein_privater_schluessel_und_keine_eigene_krypto_in_der_shell(self):
        text = (SRC / "glide_shell" / "licensing.py").read_text(encoding="utf-8")
        for verboten in ("PRIVATE KEY", "hashlib", "hmac", "import random", "secrets"):
            self.assertNotIn(verboten, text)


if __name__ == "__main__":
    unittest.main()
