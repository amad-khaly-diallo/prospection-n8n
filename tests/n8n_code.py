"""Exécute le code d'un nœud Code n8n avec Node, dans des conditions proches du bac à sable de n8n 2.44.

Le bac à sable n'expose pas URL ni URLSearchParams (constaté le 21/10) : on les retire.
Mode « une fois pour tous » : $input.all() et $('nœud').first() / .all().
Mode « une fois par item » : $json et $('nœud').item, l'item apparié du nœud cité (ou .first()).
$runIndex : numéro du passage du nœud dans une boucle (0 au premier).
"""
import json
import subprocess

ENTETE = "const URL = undefined, URLSearchParams = undefined;\n"


def executer_pour_tous(code, items, refs=None, run_index=0):
    """items : liste de json ; refs : {nom: [json, ...]}. Rend la liste des json de sortie."""
    programme = (
        ENTETE
        + f"const items = {json.dumps([{'json': i} for i in items])};\n"
        + f"const refs = {json.dumps(refs or {})};\n"
        + f"const $runIndex = {int(run_index)};\n"
        + "const $input = { all: () => items, first: () => items[0] };\n"
        + "const $ = (nom) => ({ first: () => ({ json: refs[nom][0] }), all: () => refs[nom].map((j) => ({ json: j })) });\n"
        + f"const sortie = (function () {{\n{code}\n}})();\n"
        + "console.log(JSON.stringify(sortie.map((i) => i.json)));\n"
    )
    return _node(programme)


def executer_par_item(code, item, refs=None, run_index=0):
    """item : json de l'item courant ; refs : {nom: json de l'item apparié}. Rend le json de sortie."""
    programme = (
        ENTETE
        + f"const $json = {json.dumps(item)};\n"
        + f"const $runIndex = {int(run_index)};\n"
        + f"const refs = {json.dumps(refs or {})};\n"
        + "const $ = (nom) => ({ item: { json: refs[nom] }, first: () => ({ json: refs[nom] }) });\n"
        + f"const sortie = (function () {{\n{code}\n}})();\n"
        + "console.log(JSON.stringify(sortie && sortie.json !== undefined ? sortie.json : sortie));\n"
    )
    return _node(programme)


def _node(programme):
    resultat = subprocess.run(["node", "-e", programme], capture_output=True, text=True)
    if resultat.returncode != 0:
        raise RuntimeError(resultat.stderr)
    return json.loads(resultat.stdout)
