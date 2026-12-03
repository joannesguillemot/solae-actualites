"""Régénère les formulaires GitHub (.github/ISSUE_TEMPLATE/*.yml) depuis schema.py."""
import json
from pathlib import Path

from schema import RUBRIQUES

RACINE = Path(__file__).resolve().parent.parent
DOSSIER = RACINE / ".github" / "ISSUE_TEMPLATE"


def q(texte):
    # Une chaîne JSON est une chaîne YAML valide : pas besoin de PyYAML.
    return json.dumps(texte, ensure_ascii=False)


def formulaire(cle, r):
    lignes = [
        f"name: {q(r['titre_formulaire'])}",
        f"description: {q(r['description'])}",
        f"title: {q(r['prefixe_titre'])}",
        f"labels: [{q(r['label'])}, \"à valider\"]",
        "body:",
        "  - type: markdown",
        "    attributes:",
        "      value: "
        + q("Merci ! Votre contribution sera publiée sur le site et ajoutée à l'Excel "
            "dès qu'un·e modérateur·ice l'aura validée."),
    ]
    for champ, libelle, genre, requis, options in r["champs"]:
        lignes += [f"  - type: {genre}", f"    id: {champ}", "    attributes:",
                   f"      label: {q(libelle)}"]
        if options:
            lignes.append("      options:")
            lignes += [f"        - {q(o)}" for o in options]
        lignes += ["    validations:", f"      required: {'true' if requis else 'false'}"]
    return "\n".join(lignes) + "\n"


if __name__ == "__main__":
    DOSSIER.mkdir(parents=True, exist_ok=True)
    for cle, r in RUBRIQUES.items():
        (DOSSIER / f"{r['label']}.yml").write_text(formulaire(cle, r), encoding="utf-8")
    (DOSSIER / "config.yml").write_text("blank_issues_enabled: false\n", encoding="utf-8")
    print("Formulaires régénérés dans", DOSSIER)
