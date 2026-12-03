"""Récupère les réponses des formulaires Grist et réécrit data/*.csv, puis l'Excel.

Grist est la source unique : une ligne supprimée ou corrigée dans Grist l'est aussi
sur le site à la synchronisation suivante.

Variables d'environnement (secrets du dépôt GitHub) :
  GRIST_API_KEY   clé d'API Grist (Profil → API)
  GRIST_DOC_ID    identifiant du document Grist (Paramètres du document → ID du document)
                  ou, si chaque table est dans son propre document :
                  GRIST_DOC_ID_PROJETS, GRIST_DOC_ID_PUBLICATIONS, GRIST_DOC_ID_ARRIVANTS
  GRIST_SERVER    facultatif, par défaut https://grist.numerique.gouv.fr
"""
import csv
import json
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

from build_excel import construire
from schema import RUBRIQUES, colonnes

DATA = Path(__file__).resolve().parent.parent / "data"
SERVEUR = (os.environ.get("GRIST_SERVER") or "https://grist.numerique.gouv.fr").rstrip("/")


def norm(texte):
    """Compare des libellés sans accents, casse, ponctuation ni précisions entre parenthèses."""
    texte = re.sub(r"\(.*?\)", "", str(texte))
    texte = unicodedata.normalize("NFD", texte).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", texte.lower())


def doc_id(rubrique):
    return os.environ.get(f"GRIST_DOC_ID_{rubrique.upper()}") or os.environ.get("GRIST_DOC_ID", "")


def api(doc, chemin):
    req = urllib.request.Request(
        f"{SERVEUR}/api/docs/{doc}/{chemin}",
        headers={"Authorization": f"Bearer {os.environ['GRIST_API_KEY']}", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def en_texte(cle, valeur):
    """Met une valeur Grist (texte, nombre, date, liste) sous forme de texte pour le CSV."""
    if valeur is None or valeur is False:
        return ""
    if isinstance(valeur, list):  # Choix multiples : ["L", "a", "b"]
        return "; ".join(str(v) for v in valeur[1:] if v not in (None, ""))
    if isinstance(valeur, (int, float)) and cle.startswith("date"):  # Date Grist = secondes depuis 1970
        return datetime.fromtimestamp(valeur, tz=timezone.utc).date().isoformat()
    if isinstance(valeur, float) and valeur.is_integer():
        valeur = int(valeur)
    return " ".join(str(valeur).split())


_TABLES = {}


def trouver_table(doc, nom):
    """Retrouve la table même si Grist l'a nommée un peu autrement (Projets_csv, projets…)."""
    if doc not in _TABLES:
        try:
            _TABLES[doc] = [t["id"] for t in api(doc, "tables")["tables"]]
        except urllib.error.HTTPError as e:
            sys.exit(f"ERREUR : document Grist inaccessible (HTTP {e.code}). Vérifie le secret "
                     f"GRIST_DOC_ID (« ID du document ») et que la clé API appartient à un compte "
                     f"qui a accès à ce document.")
        print(f"  Tables trouvées dans le document : {', '.join(_TABLES[doc])}")
    tables = _TABLES[doc]
    for t in tables:
        if norm(t) == norm(nom):
            return t
    for t in tables:
        if norm(t).startswith(norm(nom)):
            return t
    sys.exit(f"ERREUR : table « {nom} » introuvable. Tables présentes : {', '.join(tables)}. "
             f"Renomme la table dans Grist.")


def correspondance(doc, table, champs):
    """Associe chaque champ du schéma à une colonne Grist, par libellé ou par identifiant."""
    cols = api(doc, f"tables/{table}/columns")["columns"]
    index = {}
    for c in cols:
        index.setdefault(norm(c["fields"].get("label", "")), c["id"])
        index.setdefault(norm(c["id"]), c["id"])
    trouves, manquants = {}, []
    for cle, libelle, *_ in champs:
        col = index.get(norm(libelle)) or index.get(norm(cle))
        if col:
            trouves[cle] = col
        else:
            manquants.append(libelle)
    if manquants:
        print(f"  ⚠ Colonnes introuvables dans {table} (laissées vides) : {', '.join(manquants)}")
    return trouves


def dates_connues(rubrique):
    """Conserve la date de première publication de chaque ligne Grist déjà publiée."""
    chemin = DATA / f"{rubrique}.csv"
    if not chemin.exists():
        return {}
    with chemin.open(encoding="utf-8", newline="") as f:
        return {l["grist_id"]: l["date_publication"] for l in csv.DictReader(f) if l.get("grist_id")}


def synchroniser(rubrique, r):
    table = r["table_grist"]
    champs = r["champs"]
    doc = doc_id(rubrique)
    table = trouver_table(doc, table)
    cols = correspondance(doc, table, champs)
    deja = dates_connues(rubrique)
    aujourdhui = date.today().isoformat()
    lignes = []
    for rec in api(doc, f"tables/{table}/records")["records"]:
        f = rec["fields"]
        ligne = {cle: en_texte(cle, f.get(col)) for cle, col in cols.items()}
        premier = ligne.get(champs[0][0], "")
        if not premier or premier.startswith("[Exemple]"):
            continue  # ligne vide ou d'exemple
        gid = str(rec["id"])
        ligne["grist_id"] = gid
        ligne["date_publication"] = deja.get(gid, aujourdhui)
        lignes.append(ligne)

    with (DATA / f"{rubrique}.csv").open("w", encoding="utf-8", newline="") as fic:
        w = csv.DictWriter(fic, fieldnames=colonnes(rubrique) + ["grist_id"], extrasaction="ignore")
        w.writeheader()
        w.writerows(lignes)
    print(f"  {table} → data/{rubrique}.csv : {len(lignes)} ligne(s)")


def main():
    manquants = [v for v in ["GRIST_API_KEY"] if not os.environ.get(v)]
    manquants += [f"GRIST_DOC_ID (ou GRIST_DOC_ID_{k.upper()})" for k in RUBRIQUES if not doc_id(k)]
    if manquants:
        # Pas encore branché : on s'arrête sans erreur pour éviter un email d'échec chaque heure.
        print(f"Secret(s) manquant(s) : {', '.join(manquants)}. Voir le README, « Brancher Grist ».")
        sys.exit(0)
    print(f"Synchronisation depuis {SERVEUR}")
    avant = {k: (DATA / f"{k}.csv").read_bytes() if (DATA / f"{k}.csv").exists() else b"" for k in RUBRIQUES}
    for rubrique, r in RUBRIQUES.items():
        synchroniser(rubrique, r)
    change = any((DATA / f"{k}.csv").read_bytes() != v for k, v in avant.items())
    # L'Excel n'est reconstruit qu'en cas de changement, pour éviter un commit inutile chaque heure.
    if change or not (DATA / "SOLAE_actualites.xlsx").exists():
        construire()
    else:
        print("Aucun changement.")


if __name__ == "__main__":
    main()
