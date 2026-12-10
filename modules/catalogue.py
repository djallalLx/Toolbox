"""Consultation explicite du catalogue NVD, sans modifier la base fournie."""
import re
import requests


def online_record(identifier):
    key = identifier.strip().upper()
    if not re.fullmatch(r"CVE-[0-9]{4}-[0-9]{4,}", key):
        raise ValueError("Identifiant CVE invalide")
    response = requests.get("https://services.nvd.nist.gov/rest/json/cves/2.0",
                            params={"cveId": key}, timeout=(4, 12))
    response.raise_for_status()
    try:
        entries = response.json()["vulnerabilities"]
        if not entries:
            raise ValueError("Fiche absente du catalogue NVD")
        item = entries[0]["cve"]
        if item["id"] != key:
            raise ValueError("Identifiant inattendu dans la réponse")
        descriptions = {d["lang"]: d["value"] for d in item["descriptions"]}
        summary = descriptions.get("fr") or descriptions.get("en") or "Résumé indisponible"
        score = "non renseigné"
        for version in ("V40", "V31", "V30", "V2"):
            metrics = item.get("metrics", {}).get("cvssMetric" + version)
            if metrics:
                metric = metrics[0]["cvssData"]
                score = f"{metric['baseScore']} (v{metric['version']})"
                break
        return (f"{key} | NVD | CVSS {score}\n{summary}\n"
                f"Mise à jour : {item.get('lastModified', 'inconnue')}\n"
                f"https://nvd.nist.gov/vuln/detail/{key}")
    except (KeyError, IndexError, TypeError, AttributeError) as error:
        raise ValueError("Réponse NVD incomplète") from error
