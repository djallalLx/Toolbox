import json
import re
from pathlib import Path

from colorama import Fore, Style


def print_cve_logo():
    logo = f"""{Fore.BLUE}
  ####    ##  ##    ####
 ##  ##   ##  ##   ##  ##
 ##       ##  ##   ######
 ##  ##    ####    ##
  ####      ##      #####
{Style.RESET_ALL}
"""
    print(logo)


class CVELookUp:
    def __init__(self, file_path):
        self.file_path = Path(file_path)
        self._index = None

    def load_data(self):
        with self.file_path.open(encoding="utf-8-sig") as source:
            records = json.load(source)
        if not isinstance(records, list):
            raise ValueError("Liste de fiches CVE attendue")
        return records

    def lookup_cve(self, cve_id):
        key = cve_id.strip().upper()
        if not re.fullmatch(r"CVE-[0-9]{4}-[0-9]{4,}", key):
            return "Identifiant invalide. Exemple : CVE-2023-52286"

        if self._index is None:
            try:
                index = {}
                for record in self.load_data():
                    if isinstance(record, dict) and isinstance(record.get("CVE"), str):
                        index.setdefault(record["CVE"].strip().upper(), record)
                if not index:
                    raise ValueError("Aucune fiche CVE lisible")
                self._index = index
            except (OSError, ValueError) as error:
                return f"Lecture impossible de {self.file_path} : {error}"

        record = self._index.get(key)
        if record is None:
            return f"{key} est absent de la base locale."
        summary = record.get("Summary") or "Description indisponible"
        score = record.get("Max CVSS Base Score")
        if score in (None, ""):
            score = "Non renseigné"
        return (
            f"{Fore.GREEN}{key} | Score CVSS maximal : {score}{Style.RESET_ALL}\n"
            f"{summary}\nhttps://www.cve.org/CVERecord?id={key}"
        )
