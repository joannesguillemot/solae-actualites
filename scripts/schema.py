"""Description unique des trois rubriques du site SOLAE.

Ce fichier est la référence : colonnes des CSV, onglets de l'Excel, et
correspondance avec les colonnes des tables Grist (par libellé ou par identifiant).
Les options des listes déroulantes servent à configurer les colonnes « Choix » dans Grist.
"""

# Chaque champ : (clé CSV, libellé affiché, type, obligatoire, options)
# type : "input" (une ligne), "textarea" (plusieurs lignes), "dropdown" (liste)

RUBRIQUES = {
    "projets": {
        "label": "projet",
        "table_grist": "Projets",
        "onglet": "Projets en montage",
        "titre_formulaire": "Nouveau projet en montage",
        "description": "Signaler un projet en cours de montage ou déposé (ANR, Europe, région...).",
        "prefixe_titre": "[Projet] ",
        "champs": [
            ("titre", "Titre du projet", "input", True, None),
            ("acronyme", "Acronyme", "input", False, None),
            ("porteur", "Porteur·se du projet", "input", True, None),
            ("equipe", "Équipe(s) SOLAE impliquée(s)", "input", True, None),
            ("financeur", "Financeur", "dropdown", True,
             ["ANR", "Europe (Horizon Europe, LIFE...)", "PEPR / France 2030", "Région",
              "Ministère / Agence (OFB, ADEME...)", "Fondation / Privé", "Interne INRAE", "Autre"]),
            ("appel", "Appel à projets", "input", False, None),
            ("statut", "Statut", "dropdown", True,
             ["En montage", "Déposé", "Accepté", "Refusé"]),
            ("date_limite", "Date limite de dépôt (AAAA-MM-JJ)", "input", False, None),
            ("partenaires", "Partenaires", "textarea", False, None),
            ("description", "Description courte (3-5 lignes)", "textarea", True, None),
            ("contact", "Contact (email)", "input", True, None),
            ("lien", "Lien (site, appel...)", "input", False, None),
        ],
    },
    "publications": {
        "label": "publication",
        "table_grist": "Publications",
        "onglet": "Publications",
        "titre_formulaire": "Nouvelle publication",
        "description": "Signaler une publication scientifique (article, ouvrage, rapport...).",
        "prefixe_titre": "[Publication] ",
        "champs": [
            ("titre", "Titre", "input", True, None),
            ("auteurs", "Auteur·ices (séparé·es par ;)", "textarea", True, None),
            ("revue", "Revue / Éditeur", "input", True, None),
            ("annee", "Année", "input", True, None),
            ("doi", "DOI (ex. 10.1016/j.foreco.2026.000000)", "input", False, None),
            ("type", "Type", "dropdown", True,
             ["Article", "Preprint", "Chapitre d'ouvrage", "Ouvrage", "Rapport / Expertise",
              "Data paper / Jeu de données", "Article de vulgarisation", "Autre"]),
            ("equipe", "Équipe(s) SOLAE", "input", True, None),
            ("resume_court", "Résumé en 2-3 phrases (grand public)", "textarea", False, None),
            ("lien", "Lien (HAL, site de l'éditeur...)", "input", False, None),
        ],
    },
    "arrivants": {
        "label": "arrivant",
        "table_grist": "Arrivants",
        "onglet": "Nouveaux arrivants",
        "titre_formulaire": "Nouvel·le arrivant·e",
        "description": "Présenter une personne qui rejoint l'UMR (titulaire, CDD, doctorant·e, stagiaire...).",
        "prefixe_titre": "[Arrivée] ",
        "champs": [
            ("nom", "Prénom et nom", "input", True, None),
            ("statut", "Statut", "dropdown", True,
             ["Chercheur·se / Enseignant·e-chercheur·se", "Ingénieur·e / Technicien·ne",
              "Post-doctorant·e", "Doctorant·e", "CDD", "Stagiaire", "Chercheur·se invité·e", "Autre"]),
            ("equipe", "Équipe d'accueil", "input", True, None),
            ("date_arrivee", "Date d'arrivée (AAAA-MM-JJ)", "input", True, None),
            ("date_fin", "Date de fin si contrat (AAAA-MM-JJ)", "input", False, None),
            ("sujet", "Sujet / missions", "textarea", True, None),
            ("encadrement", "Encadrement / référent·e", "input", False, None),
            ("bureau", "Bureau / site", "input", False, None),
            ("contact", "Contact (email)", "input", False, None),
            ("presentation", "Petit mot de présentation", "textarea", False, None),
        ],
    },
}


def colonnes(rubrique):
    """Colonnes du CSV : date de publication sur le site, puis les champs."""
    return ["date_publication"] + [c[0] for c in RUBRIQUES[rubrique]["champs"]]
