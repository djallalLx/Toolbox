import io
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

import requests
from pypdf import PdfReader

import logger
import menu
from generate_report import generate_report
from modules.module_cve_lookup import CVELookUp
from modules.module_dnslookup import DNSLookUp, fetch_dns_records_dig


class LocalTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "actions.json"
        change = patch.object(logger, "log_file", self.path)
        change.start()
        self.addCleanup(change.stop)

    def test_concurrent(self):
        with ThreadPoolExecutor(5) as pool:
            list(pool.map(lambda i: logger.log_action("CVE", str(i)), range(30)))
        self.assertEqual({x["action"] for x in logger.read_logs(self.path)}, set(map(str, range(30))))

    def test_corrupt(self):
        self.path.write_text("{")
        logger.log_action("DNS", "test")
        self.assertEqual(self.path.read_text(), "{")
        self.assertIsNone(generate_report())

    def test_empty(self):
        self.assertIsNone(generate_report())

    def test_pdf(self):
        for i in range(40):
            logger.log_action("Réseau", f"entrée {i} Ω")
        pdf = PdfReader(io.BytesIO(Path(generate_report()).read_bytes()))
        self.assertGreater(len(pdf.pages), 1)
        body = " ".join(page.extract_text() for page in pdf.pages)
        self.assertIn("Réseau : 40", body)
        self.assertIn("entrée 39", body)

    def test_cve(self):
        db = CVELookUp(Path(menu.__file__).with_name("cve.json"))
        self.assertIn("invalide", db.lookup_cve("abc"))
        self.assertIn("7.5", db.lookup_cve(" cve-2023-52286 "))
        self.assertIn("absent", db.lookup_cve("CVE-9999-9999"))

    def test_missing_database(self):
        self.assertIn("impossible", CVELookUp(self.path).lookup_cve("CVE-2023-52286"))

    def test_menu(self):
        with patch("builtins.input", side_effect=["2", "CVE-2023-52286", "", "r", "d", "10"]), redirect_stdout(io.StringIO()):
            menu.main_menu()
        self.assertTrue(list(self.path.parent.glob("*.pdf")))

    def test_dns_input(self):
        self.assertIn("invalide", fetch_dns_records_dig("-f"))
        self.assertIn("invalide", DNSLookUp("https://example.org"))

    @patch("requests.get", side_effect=requests.Timeout)
    def test_timeout(self, get):
        self.assertIn("indisponible", DNSLookUp("example.org"))

    @patch("requests.get")
    def test_html(self, get):
        get.return_value.json.return_value = {"status": "OK", "records": {"TXT": "<script>"}}
        self.assertIn("&lt;script&gt;", DNSLookUp("example.org", True))
