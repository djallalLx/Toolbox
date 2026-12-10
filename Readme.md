# Toolbox

Boîte à outils d’audit en Python par Djallal. Utilise les modules uniquement sur les systèmes pour lesquels tu disposes d’une autorisation.

## Installation sous Linux

Depuis un terminal avec Git et Python 3.12, crée un environnement isolé.

```bash
git clone https://github.com/djallalLx/Toolbox.git
cd Toolbox
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python menu.py
```

Certains modules dépendent aussi de programmes système, notamment Nmap et dig.


## Consulter une CVE

Choisis l’option 2 puis saisis par exemple `CVE-2023-52286`. Les minuscules sont acceptées. Appuie sur Entrée sans saisir de texte pour revenir au menu.

La recherche utilise le fichier local `cve.json`. Une fiche absente peut exister dans le catalogue officiel. Rouvre le module après une mise à jour du fichier.

## Menu et diagnostic

- **D** ou `python menu.py --diagnostic` affiche les chemins de la base, du journal, de dig et de Nmap.
- **R** ou `python menu.py --rapport` exporte le journal en PDF.
- **10** quitte le menu. L’entrée 9 est désactivée pour éviter une saturation réseau accidentelle. Son ancien fichier reste dans le dépôt et Scapy ne fait plus partie de l’installation standard.

Sous Linux ou macOS, `sh setup.sh` prépare aussi l’environnement Python sans modifier les paquets système. Sous Windows, crée le venv avec `py -3.12 -m venv .venv`, puis utilise `.venv\Scripts\python.exe` pour pip et le menu.

La recherche DNS simple transmet le domaine à NetworkCalc. La variante dig nécessite un exécutable local. D’autres fonctions nécessitent des outils système séparés.

## Journal et confidentialité

Par défaut, le journal et le PDF sont enregistrés dans `~/.toolbox`. Définis `TOOLBOX_DATA_DIR` pour choisir un autre dossier. Le journal indique les ouvertures de modules, les demandes DNS et les fiches CVE consultées. Une ouverture ne prouve ni la réussite de l’opération ni la présence d’une vulnérabilité.

Pour reprendre ton historique, copie ton ancien `actions_log.json` dans le nouveau dossier après avoir sauvegardé tout journal existant. Les exemples à la racine restent suivis par Git et ne sont plus lus automatiquement.

Un export réussi remplace le PDF précédent. Vérifie son contenu avant partage. Les caractères hors Latin-1 sont représentés par des séquences d’échappement.

## Vérification hors ligne

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Les tests utilisent des journaux temporaires et simulent les réponses DNS. Ils ne valident pas les outils externes.
