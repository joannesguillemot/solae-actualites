"""Ajoute au bon CSV le contenu d'un formulaire GitHub validé, puis reconstruit l'Excel.

Variables d'environnement (fournies par .github/workflows/publier.yml) :
  ISSUE_BODY    corps de l'issue (formulaire rempli)
  ISSUE_LABELS  labels de l'issue, séparés par des virgules
"""
import csv
import os
import re
import sys
from datetime import date
from pathlib import Path

from build_excel import construire
from schema import RUBRIQUES, colonnes

DATA = Path(__file__).resolve().parent.parent / "data"
VIDE = {"_No response_", "_Pas de réponse_", "None", ""}


def lire_formulaire(corps):
    """Le corps d'un formulaire GitHub est une suite de '### Libellé' suivis de la réponse."""
    blocs = re.split(r"^###\s+", corps.replace("\r\n", "\n"), flags=re.M)
    reponses = {}
    for bloc in blocs[1:]:
        libelle, _, valeur = bloc.partition("\n")
        valeur = valeur.strip()
        reponses[libelle.strip()] = "" if valeur in VIDE else valeur
    return reponses


def main():
    labels = {l.strip() for l in os.environ.get("ISSUE_LABELS", "").split(",")}
    rubrique = next((k for k, r in RUBRIQUES.items() if r["label"] in labels), None)
    if rubrique is None:
        sys.exit("Aucun label de rubrique (projet / publication / arrivant) sur l'issue.")

    reponses = lire_formulaire(os.environ.get("ISSUE_BODY", ""))
    ligne = {"date_publication": date.today().isoformat()}
    for cle, libelle, *_ in RUBRIQUES[rubrique]["champs"]:
        # Une cellule par champ : les retours à la ligne deviennent des espaces.
        ligne[cle] = " ".join(reponses.get(libelle, "").split())

    chemin = DATA / f"{rubrique}.csv"
    nouveau = not chemin.exists()
    with chemin.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=colonnes(rubrique))
        if nouveau:
            w.writeheader()
        w.writerow(ligne)
    print(f"Ajouté à {chemin.name} : {ligne}")
    construire()


if __name__ == "__main__":
    main()
