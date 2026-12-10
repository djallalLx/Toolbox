# Toolbox

Boîte à outils d’audit en Python par Djallal. Utilise les modules uniquement sur les systèmes pour lesquels tu disposes d’une autorisation.

## Installation sous Linux

Depuis un terminal avec Git et Python 3.9 ou supérieur, crée un environnement isolé.

```bash
git clone https://github.com/djallalLx/Toolbox.git
cd Toolbox
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python menu.py
```

Certains modules dépendent aussi de programmes système, notamment Nmap et dig.

![Capture1](https://github.com/djallalLx/Toolbox/assets/170573967/177b8238-62b7-44e3-b4af-02fc5d0a30cd)

## Consulter une CVE

Choisis l’option 2 puis saisis par exemple `CVE-2023-52286`. Les minuscules sont acceptées. Appuie sur Entrée sans saisir de texte pour revenir au menu.

La recherche utilise le fichier local `cve.json`. Une fiche absente peut exister dans le catalogue officiel. Rouvre le module après une mise à jour du fichier.

## Exporter le journal

Depuis le même répertoire que celui où tu as lancé la Toolbox, exécute `python generate_report.py`.

Le rapport `intrusion_test_toolbox_detailed_report.pdf` récapitule les actions présentes dans `actions_log.json` par module, puis les détaille dans l’ordre du journal. Un export réussi remplace le PDF précédent. Vérifie le contenu avant de le partager.

Le dépôt contient déjà un exemple de journal et un PDF. Déplace ces fichiers avant ta première session pour isoler tes propres résultats. Git suit déjà ces deux chemins. Vérifie tes modifications avant chaque commit.
