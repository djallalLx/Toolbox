import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests
import exports
import logger
import menu
from modules.catalogue import online_record


class VersionTwo(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        change = patch.object(logger, "log_file", self.root / "actions_log.json")
        change.start()
        self.addCleanup(change.stop)

    def test_html_escapes(self):
        logger.log_action("<script>", "é & <b>")
        page = exports.export("html").read_text(encoding="utf-8")
        self.assertNotIn("<script>", page)
        self.assertIn("é &amp; &lt;b&gt;", page)

    def test_json_round_trip(self):
        logger.log_action("CVE", "Été Ω")
        rows = json.loads(exports.export("json").read_text(encoding="utf-8"))
        self.assertEqual(rows, logger.read_logs(logger.log_file))

    def test_invalid_export(self):
        with self.assertRaises(ValueError):
            exports.export("../actions_log")

    def test_empty_export(self):
        self.assertIsNone(exports.export("html"))

    def test_damaged_journal(self):
        logger.log_file.write_text("bad")
        self.assertFalse(menu.diagnose())

    def test_separate_folder(self):
        folder = self.root / "autre dossier"
        with patch("sys.argv", ["menu.py", "--dossier", str(folder), "--historique"]):
            self.assertEqual(menu.main(), 0)
        logger.log_action("DNS", "test")
        self.assertTrue((folder / "actions_log.json").exists())
        self.assertFalse((self.root / "actions_log.json").exists())

    @patch("requests.get")
    def test_local_only(self, get):
        with patch("builtins.input", side_effect=["2", "CVE-2023-52286", "", "q"]):
            menu.main_menu()
        get.assert_not_called()

    @patch("requests.get")
    def test_invalid_id(self, get):
        with self.assertRaises(ValueError):
            online_record("abc")
        get.assert_not_called()

    @patch("requests.get")
    def test_nvd(self, get):
        item = {"id": "CVE-2023-52286", "descriptions": [
            {"lang": "en", "value": "English"}, {"lang": "fr", "value": "Français"}],
            "metrics": {"cvssMetricV31": [{"cvssData": {"baseScore": 0, "version": "3.1"}}]}}
        get.return_value.json.return_value = {"vulnerabilities": [{"cve": item}]}
        result = online_record(" cve-2023-52286 ")
        self.assertIn("Français", result)
        self.assertIn("0 (v3.1)", result)
        self.assertIn("timeout", get.call_args.kwargs)

    @patch("requests.get", side_effect=requests.Timeout("délai"))
    def test_network_failure_returns_to_menu(self, get):
        with patch("builtins.input", side_effect=["n", "CVE-2023-52286", "q"]):
            menu.main_menu()
        self.assertFalse(logger.log_file.exists())

    @patch("requests.get")
    def test_missing_record(self, get):
        get.return_value.json.return_value = {"vulnerabilities": []}
        with self.assertRaises(ValueError):
            online_record("CVE-2023-52286")
