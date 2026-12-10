# Toolbox 2.0

**Djallal · Outils d’audit en français pour le terminal**

Consulte une fiche CVE, vérifie des informations DNS et conserve un journal par mission. Exporte ce journal en PDF, HTML ou JSON. Utilise les modules réseau uniquement sur les systèmes autorisés.

## Premier lancement

Avec Python 3.12 et Git, récupère la version de travail.

```sh
git clone --branch feature/toolbox-cve-rapports https://github.com/djallalLx/Toolbox.git
cd Toolbox
```

Sous Linux ou macOS, lance `sh setup.sh` puis `.venv/bin/python menu.py`.

Sous Windows, depuis PowerShell, exécute les commandes suivantes.

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe menu.py
```

Si tu utilises déjà la version précédente, réinstalle les dépendances dans ton environnement virtuel pour ajouter Rich. Dans les exemples ci-dessous, `python` désigne l’interpréteur de cet environnement.

## Une première session

1. Lance `python menu.py --dossier audits/demo`. Le diagnostic vérifie la lecture de la base et du journal et signale les exécutables absents.
2. Choisis **2**, saisis `CVE-2023-52286`, puis appuie sur Entrée sur une ligne vide pour revenir.
3. Choisis **H** pour relire les 20 derniers événements, puis **W** pour créer `audits/demo/rapport.html`.
4. Quitte avec **Q** ou **10**. Réutilise le même dossier pour reprendre cet audit.

| Touche | Fonction |
| --- | --- |
| 1 | Réseau et DNS |
| 2 | Catalogue local de 176 fiches |
| N | Fiche en ligne auprès de la NVD |
| D | Diagnostic local |
| H | Historique récent |
| R / W / J | Export PDF / HTML / JSON |
| 3 à 8 | Modules historiques |

La consultation locale fonctionne hors ligne. **N** transmet uniquement l’identifiant recherché à la NVD et ne remplace pas la base locale. La fiche indique la source, la date de modification et le score disponible. En cas de limitation du service, réessaie plus tard. Ce produit utilise les données de l’API NVD sans approbation ni certification de la NVD.

La recherche DNS simple transmet le domaine à NetworkCalc. La variante dig nécessite un exécutable local. Les outils externes ne sont pas installés par le script. Le module DDoS reste désactivé dans le menu.

## Commandes

```sh
python menu.py --version
python menu.py --diagnostic
python menu.py --dossier audits/demo --historique
python menu.py --dossier audits/demo --rapport pdf
python menu.py --dossier audits/demo --rapport html
python menu.py --dossier audits/demo --rapport json
```

## Données et limites

Le dossier indiqué par `--dossier` est prioritaire sur `TOOLBOX_DATA_DIR`, puis sur le dossier par défaut `~/.toolbox`. Les anciens exemples à la racine restent suivis par Git. Pour reprendre un journal, copie son fichier `actions_log.json` dans un dossier d’audit vide.

Les exports reprennent tout le journal du dossier et remplacent le précédent export du même format. Les fiches CVE consultées sont détaillées. Certains modules historiques enregistrent seulement leur ouverture. Le journal ne constitue donc pas une liste exhaustive des vulnérabilités trouvées. Le PDF représente les caractères hors Latin-1 par des séquences d’échappement. Choisis HTML ou JSON pour conserver le texte Unicode.

## Vérification

```sh
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Les tests isolent les journaux et simulent les services réseau. Ils couvrent notamment les écritures concurrentes, les exports, les erreurs de saisie et le retour au menu. Ils ne valident pas les programmes externes.
