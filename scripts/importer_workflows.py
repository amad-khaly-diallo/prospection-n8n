"""Importe les workflows du dépôt dans le n8n local de docker compose.

Les fichiers versionnés ne portent ni id de workflow ni id de credential (règle 5 de CLAUDE.md).
Ce script les ajoute au moment de l'import, sur une copie dans le conteneur :
- l'id du workflow de même nom déjà présent, pour le remplacer au lieu de créer un doublon ;
- l'id de chaque credential, retrouvé par son nom et son type ;
- l'id du workflow d'erreur (settings.errorWorkflow) et des sous-workflows appelés (nœuds Execute Workflow),
  désignés par leur nom dans le dépôt.

Un import dépublie le workflow (constaté avec n8n 2.44) : le script republie ce qui était publié avant,
et publie aussi les nouveaux avec --publier. Il redémarre ensuite n8n pour que la publication prenne effet.

Usage : .venv/bin/python scripts/importer_workflows.py [--publier] [fichier.json ...]   (par défaut, tous)
"""
import copy
import json
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
DOSSIER = RACINE / "n8n" / "workflows"


class CredentialManquant(Exception):
    pass


class WorkflowManquant(Exception):
    pass


def preparer(workflow, ids_workflows, ids_credentials):
    """Copie du workflow avec les id locaux. ids_credentials : {(nom, type): id}."""
    prepare = copy.deepcopy(workflow)
    if prepare["name"] in ids_workflows:
        prepare["id"] = ids_workflows[prepare["name"]]
    erreur = prepare.get("settings", {}).get("errorWorkflow")
    if erreur:
        if erreur not in ids_workflows:
            raise WorkflowManquant(f"workflow d'erreur « {erreur} » absent de n8n : l'importer d'abord")
        prepare["settings"]["errorWorkflow"] = ids_workflows[erreur]
    for noeud in prepare["nodes"]:
        if noeud["type"] == "n8n-nodes-base.executeWorkflow":
            cible = noeud["parameters"]["workflowId"]
            if cible["value"] not in ids_workflows:
                raise WorkflowManquant(f"sous-workflow « {cible['value']} » absent de n8n : l'importer d'abord")
            cible["cachedResultName"] = cible["value"]
            cible["value"] = ids_workflows[cible["value"]]
        for type_, cred in noeud.get("credentials", {}).items():
            cle = (cred["name"], type_)
            if cle not in ids_credentials:
                raise CredentialManquant(
                    f"credential « {cred['name']} » de type {type_} absent de n8n (nœud « {noeud['name']} »)")
            cred["id"] = ids_credentials[cle]
    return prepare


def a_publier(nom, publies_avant, publier_nouveaux):
    return nom in publies_avant or publier_nouveaux


def _compose(*args, entree=None):
    return subprocess.run(["docker", "compose", *args], cwd=RACINE, input=entree, text=True,
                          capture_output=True, check=True).stdout


def _requete(sql):
    sortie = _compose("exec", "-T", "postgres", "psql", "-U", "n8n", "-d", "n8n", "-At", "-F", "\t", "-c", sql)
    return [ligne.split("\t") for ligne in sortie.splitlines() if ligne]


def lire_publies():
    return {nom for (nom,) in _requete('select name from workflow_entity where active and not "isArchived"')}


def lire_ids_n8n():
    workflows = {nom: id_ for id_, nom in _requete('select id, name from workflow_entity where not "isArchived"')}
    credentials = {(nom, type_): id_ for id_, nom, type_ in _requete("select id, name, type from credentials_entity")}
    return workflows, credentials


def importer(fichier, ids_workflows, ids_credentials):
    prepare = preparer(json.loads(fichier.read_text(encoding="utf-8")), ids_workflows, ids_credentials)
    cible = f"/tmp/import-{fichier.name}"
    _compose("exec", "-T", "n8n", "sh", "-c", f"cat > {cible}", entree=json.dumps(prepare, ensure_ascii=False))
    _compose("exec", "-T", "n8n", "n8n", "import:workflow", f"--input={cible}")
    _compose("exec", "-T", "n8n", "rm", "-f", cible)
    return "remplacé" if "id" in prepare else "créé"


def main(arguments):
    publier_nouveaux = "--publier" in arguments
    chemins = [a for a in arguments if a != "--publier"]
    # WF-99 puis WF-98 en premier : les autres les désignent comme workflow d'erreur ou sous-workflow
    ordre = {"wf-99-erreurs.json": 0, "wf-98-echec-prospect.json": 1}
    fichiers = [Path(a) for a in chemins] or sorted(DOSSIER.glob("*.json"), key=lambda f: (ordre.get(f.name, 2), f.name))
    ids_workflows, ids_credentials = lire_ids_n8n()
    publies_avant = lire_publies()
    code = 0
    for fichier in fichiers:
        try:
            nom = json.loads(fichier.read_text(encoding="utf-8"))["name"]
            print(f"{fichier.name} : {importer(fichier, ids_workflows, ids_credentials)}")
            ids_workflows, _ = lire_ids_n8n()  # un workflow créé peut servir aux suivants
            if a_publier(nom, publies_avant, publier_nouveaux):
                _compose("exec", "-T", "n8n", "n8n", "publish:workflow", f"--id={ids_workflows[nom]}")
                print(f"{fichier.name} : publié")
        except (CredentialManquant, WorkflowManquant) as exc:
            print(f"{fichier.name} : non importé, {exc}")
            code = 1
            break
    _compose("restart", "n8n", "n8n-worker")
    print("n8n redémarré")
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
