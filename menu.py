#!/usr/bin/env python3
import argparse
import shutil
from pathlib import Path
from logger import log_action
import datetime
from concurrent.futures import ThreadPoolExecutor
from colorama import Fore, Style

from modules.module_nmap import run_nmap, print_nmap_logo, validate_ip
from modules.module_dnslookup import DNSLookUp, fetch_dns_records_dig
from modules.module_cve_lookup import CVELookUp, print_cve_logo
from modules.module_hydra import run_hydra, print_hydra_welcome, start_animation, stop_animation
from modules.module_john import run_john, show_john_results
from modules.module_web_inspector import check_server, check_robots_txt, find_github, url_discover, is_valid_url
from modules.module_scan_user_wordpress import scan_wordpress_users, print_wordpress_logo 
from modules.module_sqlinjection import sql_injection_test, print_sqlinjection_logo
from modules.module_xss import run_xss_test, print_xss_logo

from rich.console import Console
from rich.table import Table
from rich.text import Text
import logger
from exports import export
from modules.catalogue import online_record

console = Console(highlight=False, markup=False)
DATABASE = Path(__file__).with_name("cve.json")


def history():
    rows = logger.read_logs(logger.log_file)
    table = Table(title=f"Journal · {len(rows)} événements · 20 derniers affichés")
    for label in ("Date", "Module", "Activité"):
        table.add_column(label)
    for row in reversed(rows[-20:]):
        table.add_row(*(Text(str(row[k])) for k in ("timestamp", "module", "action")))
    console.print(table)


def online():
    key = input("Identifiant à transmettre à la NVD : ")
    result = online_record(key)
    console.print(Text(result))
    log_action("CVE / NVD", result)


def main_menu():
    actions = {
        "1": ("Réseau et DNS", enumeration_menu),
        "2": ("CVE locales", main_cve_lookup),
        "n": ("CVE en ligne · NVD", online),
        "h": ("Historique", history),
        "r": ("Rapport PDF", lambda: export("pdf")),
        "w": ("Rapport HTML", lambda: export("html")),
        "j": ("Rapport JSON", lambda: export("json")),
        "d": ("Diagnostic", diagnose),
        "3": ("Hydra", main_hydra), "4": ("John", main_john),
        "5": ("Inspection web", main_web_inspector),
        "6": ("WordPress", main_scan_wordpress_users),
        "7": ("SQL", main_sql_injection), "8": ("XSS", main_xss),
    }
    diagnose()
    while True:
        table = Table(title="TOOLBOX   /   2.0     Djallal", show_header=False)
        table.add_column(style="bold cyan")
        table.add_column()
        for key, (label, _) in actions.items():
            if key in ("h", "3"):
                table.add_section()
            table.add_row(key.upper(), label)
        table.add_section()
        table.add_row("Q", "Quitter")
        console.print(table)
        key = input("Choix > ").strip().lower()
        if key in ("10", "q"):
            return
        if key not in actions:
            print("Choix inconnu.")
            continue
        label, action = actions[key]
        try:
            if key in "345678":
                log_action(label, "Ouverture du module")
            action()
        except KeyboardInterrupt:
            print("\nRetour au menu.")
        except (OSError, ValueError, ImportError) as error:
            print(f"{label} indisponible : {error}")


def enumeration_menu():
    """Affiche le menu d'énumération et gère les choix de l'utilisateur."""
    while True:
        print("\nOptions d'Énumération :")
        print(f"{Fore.GREEN}1. Nmap{Style.RESET_ALL}")
        print(f"{Fore.GREEN}2. Recherche DNS{Style.RESET_ALL}")
        print(f"{Fore.GREEN}3. Recherche DNS avancée (dig){Style.RESET_ALL}")
        print(f"{Fore.GREEN}4. Retour{Style.RESET_ALL}")
        choix = input("Entrez votre choix : ")

        if choix == '1':
            main_nmap()
        elif choix == '2':
            main_dns_lookup()
        elif choix == '3':
            main_dns_lookup_advanced()
        elif choix == '4':
            return
        else:
            print(f"{Fore.RED}Choix non valide. Veuillez essayer à nouveau.{Style.RESET_ALL}")

def main_nmap():
    """Gère le module Nmap."""
    log_action("Nmap", "Ouverture du module")
    print_nmap_logo()

    while True:
        cible = input("Entrez l'adresse IP ou l'URL cible pour l'analyse Nmap : ")
        if not validate_ip(cible):
            print("Adresse IP non valide, veuillez entrer une adresse IP valide.")
        else:
            break

    options = {
        1: "Scan de port TCP (syn)",
        2: "Scan de port UDP",
        3: "Scan OS et version",
        4: "Scan de version (service)",
        5: "Scan agressif"
    }
    while True:
        print("\nChoisissez l'option de scan Nmap en entrant le numéro correspondant :")
        for k, v in options.items():
            print(f"{k}. {v}")

        try:
            option = int(input())
            if option not in options:
                raise ValueError
            break
        except ValueError:
            print("Option non valide. Veuillez choisir une option valide.")

    maintenant = datetime.datetime.now()
    print(f"Lancement de Nmap à {maintenant.strftime('%Y-%m-%d %H:%M:%S')}")
    erreur, resultat = run_nmap(cible, option)
    if erreur:
        print(erreur)
    else:
        print(resultat)

    while True:
        response = input("\nVoulez-vous effectuer une autre analyse Nmap ? (oui/non) : ").lower()
        if response == 'oui':
            return main_nmap()
        elif response == 'non':
            break
        else:
            print("Réponse non valide. Veuillez entrer 'oui' ou 'non'.")

def main_dns_lookup():
    """Gère la recherche DNS basique."""
    domaine = input("Entrez le nom de domaine à rechercher : ")
    log_action("DNS", "Recherche demandée")
    resultat = DNSLookUp(domaine)
    print(resultat)

def main_dns_lookup_advanced():
    """Gère la recherche DNS avancée avec dig."""
    domaine = input("Entrez le nom de domaine pour la recherche avancée avec dig : ")
    print("Récupération des enregistrements DNS avec dig...")
    log_action("DNS", "Recherche dig demandée")
    result = fetch_dns_records_dig(domaine)
    print(result)

def main_cve_lookup():
    """Gère le module de recherche CVE."""
    print_cve_logo()
    print("Module de Recherche CVE")
    database = DATABASE
    cve_lookup = CVELookUp(database)
    while True:
        cve_id = input("Identifiant CVE (ex. CVE-2023-52286, Entrée pour revenir) : ").strip()
        if not cve_id:
            return
        result = cve_lookup.lookup_cve(cve_id)
        print(result)
        if "https://www.cve.org/CVERecord?id=" in result:
            log_action("CVE", result.replace(Fore.GREEN, "").replace(Style.RESET_ALL, ""))


def main_hydra():
    """Gère le module Hydra pour le craquage de mot de passe."""
    print_hydra_welcome()

    target = input("Entrez l'adresse IP de la cible : ")
    userlist_path = input("Entrez le chemin vers la liste des utilisateurs : ")
    wordlist_path = input("Entrez le chemin vers la liste de mots de passe : ")
    port = int(input("Entrez le port sur lequel le service est exécuté : "))
    service = input("Entrez le service (ssh, ftp, etc.) : ")

    animation_thread = start_animation()

    result = run_hydra(target, userlist_path, wordlist_path, port, service)

    stop_animation(animation_thread)

    result_lines = result.split('\n')
    for line in result_lines:
        if "login:" in line or "password:" in line:
            line = line.replace("login:", f"{Fore.GREEN}login:{Style.RESET_ALL}")
            line = line.replace("password:", f"{Fore.GREEN}password:{Style.RESET_ALL}")
            print(f"{Fore.GREEN}{line}{Style.RESET_ALL}")
        else:
            print(line)

    print("\nHydra terminé. Résultat :")

def main_john():
    """Gère le module John the Ripper pour le craquage de mot de passe."""
    print("\nBienvenue dans le module John the Ripper")
    hash_file_path = input("Entrez le chemin du fichier de hash : ")
    format = input("Entrez le format du hash (appuyez sur Entrée si inconnu) : ").strip() or None

    print("\nCracking des hashes en cours...")
    cracking_result = run_john(hash_file_path, format)
    print(cracking_result)

    if input("\nVoulez-vous afficher les résultats du cracking ? (oui/non): ").strip().lower() == 'oui':
        results = show_john_results(hash_file_path)
        print(results)


def main_web_inspector():
    """Gère le module d'inspection web."""
    while True:
        try:
            url = input("Entrez l'URL à inspecter : ").strip()
            if not is_valid_url(url):
                print(">>> [!] L'URL saisie est invalide. Veuillez saisir une URL valide à inspecter.")
                continue

            tasks = [
                (check_server, (url, False)),
                (check_robots_txt, (url,)),
                (find_github, (url,)),
                (url_discover, (url,))
            ]

            with ThreadPoolExecutor(max_workers=4) as pool:
                jobs = [(fn.__name__, pool.submit(fn, *args)) for fn, args in tasks]
                for name, job in jobs:
                    try:
                        result = job.result()
                        if result:
                            print(result)
                    except (OSError, ValueError, TypeError, KeyError) as error:
                        print(f"{name} indisponible : {error}")

            again = input("Voulez-vous inspecter un autre site web ? (oui/non) : ").strip().lower()
            if again != 'oui':
                print("Fin du module d'inspection web.")
                break
        except KeyboardInterrupt:
            print("\nInspection interrompue. Fin du module d'inspection web.")
            break

def main_scan_wordpress_users():
    """Gère le module de scan des utilisateurs WordPress."""
    print_wordpress_logo()

    while True:
        site = input("Entrez l'URL du site WordPress à analyser : ")
        usern = int(input("Entrez le nombre d'utilisateurs à énumérer : "))

        result = scan_wordpress_users(site, usern)
        print(result)

        if result == "Le site utilise des mesures de sécurité pour empêcher l'énumération des utilisateurs.":
            choice = input("Voulez-vous analyser un autre site WordPress ? (o/n) ")
        else:
            choice = input("Voulez-vous analyser un autre site WordPress ? (o/n) ")

        if choice.lower() == "n":
            break

def main_sql_injection():
    print_sqlinjection_logo()
    url = input("Entrez l'URL du site à tester pour l'injection SQL : ")
    param = input("Entrez le nom du paramètre à tester (ex. 'id') : ")
    sql_injection_test(url, param)

def main_xss():
    """Gère le module de test XSS."""
    print_xss_logo()
    url = input("Entrez l'URL à tester pour les vulnérabilités XSS : ")
    param = input("Entrez le nom du paramètre à tester (ex. 'search') : ")
    payload_file = input("Entrez le chemin du fichier de payloads XSS : ")

    print("Test des vulnérabilités XSS en cours...")
    results = run_xss_test(url, param, payload_file)
    
    if results:
        print(f"{Fore.YELLOW}Vulnérabilités XSS trouvées !{Style.RESET_ALL}")
        for payload, target_url in results.items():
            print(f"{Fore.GREEN}Payload: {payload}{Style.RESET_ALL} - URL: {target_url}")
    else:
        print(f"{Fore.RED}Aucune vulnérabilité XSS trouvée.{Style.RESET_ALL}")

def diagnose():
    try:
        records = CVELookUp(DATABASE).load_data()
        count = sum(isinstance(row, dict) and bool(row.get("CVE")) for row in records)
        if not count:
            raise ValueError("Aucune fiche lisible")
        print(f"Base locale · {count} fiches")
        valid = True
    except (OSError, ValueError) as error:
        print(f"Base locale indisponible : {error}")
        valid = False
    missing = [cmd for cmd in ("dig", "nmap", "hydra", "john") if not shutil.which(cmd)]
    if missing:
        print("Outils facultatifs absents : " + ", ".join(missing))
    print("Journal :", Path(logger.log_file).resolve())
    try:
        logger.read_logs(logger.log_file)
    except (OSError, ValueError) as error:
        print(f"Journal illisible : {error}")
        valid = False
    return valid


def main():
    parser = argparse.ArgumentParser(description="Toolbox de Djallal")
    parser.add_argument("--version", action="version", version="Toolbox 2.0")
    parser.add_argument("--dossier", type=Path, help="Dossier de cet audit")
    commands = parser.add_mutually_exclusive_group()
    commands.add_argument("--diagnostic", action="store_true")
    commands.add_argument("--historique", action="store_true")
    commands.add_argument("--rapport", nargs="?", const="pdf", choices=["pdf", "html", "json"])
    args = parser.parse_args()
    if args.dossier:
        logger.log_file = args.dossier.expanduser().resolve() / "actions_log.json"
    try:
        if args.diagnostic:
            return 0 if diagnose() else 1
        if args.rapport:
            return 0 if export(args.rapport) else 1
        if args.historique:
            history()
        else:
            main_menu()
    except (KeyboardInterrupt, EOFError):
        print("\nFin de la session.")
    except (OSError, ValueError, ImportError) as error:
        print(f"Opération impossible : {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
