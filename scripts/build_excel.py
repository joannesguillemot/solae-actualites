"""Construit data/SOLAE_actualites.xlsx à partir des trois CSV (un onglet par rubrique)."""
import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from schema import RUBRIQUES, colonnes

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data"
SORTIE = DATA / "SOLAE_actualites.xlsx"

ENTETE_FOND = PatternFill("solid", fgColor="2F5D3A")
ENTETE_POLICE = Font(bold=True, color="FFFFFF")
LIEN = Font(color="1F5FA8", underline="single")
TEXTE_LONG = {"description", "resume_court", "presentation", "sujet", "partenaires", "auteurs"}


def lire_csv(rubrique):
    chemin = DATA / f"{rubrique}.csv"
    if not chemin.exists():
        return []
    with chemin.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def construire():
    wb = Workbook()
    wb.remove(wb.active)
    for rubrique, r in RUBRIQUES.items():
        ws = wb.create_sheet(r["onglet"])
        cles = colonnes(rubrique)
        libelles = ["Publié le"] + [c[1] for c in r["champs"]]
        ws.append(libelles)
        for cell in ws[1]:
            cell.fill, cell.font = ENTETE_FOND, ENTETE_POLICE
            cell.alignment = Alignment(vertical="center", wrap_text=True)

        lignes = sorted(lire_csv(rubrique), key=lambda l: l.get("date_publication", ""), reverse=True)
        for ligne in lignes:
            ws.append([ligne.get(c, "") for c in cles])
            n = ws.max_row
            for j, cle in enumerate(cles, start=1):
                cell = ws.cell(row=n, column=j)
                cell.alignment = Alignment(vertical="top", wrap_text=cle in TEXTE_LONG)
                valeur = str(cell.value or "")
                if cle == "doi" and valeur:
                    cell.hyperlink = valeur if valeur.startswith("http") else f"https://doi.org/{valeur}"
                    cell.font = LIEN
                elif cle == "lien" and valeur.startswith("http"):
                    cell.hyperlink, cell.font = valeur, LIEN

        for j, cle in enumerate(cles, start=1):
            ws.column_dimensions[get_column_letter(j)].width = 50 if cle in TEXTE_LONG else 20
        ws.row_dimensions[1].height = 32
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = f"A1:{get_column_letter(len(cles))}{max(ws.max_row, 1)}"

    wb.save(SORTIE)
    print("Excel écrit :", SORTIE)


if __name__ == "__main__":
    construire()
