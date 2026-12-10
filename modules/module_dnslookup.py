import re
import subprocess
from html import escape

import requests


def valid_domain(value):
    name = value.strip().rstrip(".")
    try:
        name = name.encode("idna").decode("ascii")
    except UnicodeError:
        return None
    label = r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
    if len(name) <= 253 and all(re.fullmatch(label, part) for part in name.split(".")):
        return name
    return None


def DNSLookUp(domain, htmlRender=False):
    name = valid_domain(domain)
    if not name:
        return "Nom de domaine invalide."
    try:
        response = requests.get("https://networkcalc.com/api/dns/lookup/" + name, timeout=8)
        response.raise_for_status()
        data = response.json()
    except (requests.RequestException, ValueError):
        return "Service DNS indisponible ou réponse illisible."
    if not isinstance(data, dict) or data.get("status") != "OK" or not isinstance(data.get("records"), dict):
        return "Réponse DNS incomplète."
    lines = ["DNS / " + name]
    for kind in ("A", "AAAA", "CNAME", "MX", "NS", "SOA", "TXT"):
        values = data["records"].get(kind)
        if values:
            lines.append(f"{kind} : {values}")
    if len(lines) == 1:
        lines.append("Aucun enregistrement retourné.")
    return "<br>".join(map(escape, lines)) if htmlRender else "\n".join(lines)


def fetch_dns_records_dig(domain):
    name = valid_domain(domain)
    if not name:
        return "Nom de domaine invalide."
    try:
        result = subprocess.run(["dig", "+noall", "+answer", name, "ANY"],
                                capture_output=True, text=True, check=True, timeout=12)
        return result.stdout.strip() or "Aucune réponse à la requête ANY."
    except FileNotFoundError:
        return "dig est absent du PATH."
    except subprocess.TimeoutExpired:
        return "Délai DNS dépassé."
    except (OSError, subprocess.CalledProcessError):
        return "Échec de la commande dig."
