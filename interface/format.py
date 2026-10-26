"""Mise en forme à la française et petits traitements de texte pour les gabarits."""
import re
import unicodedata
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from markupsafe import Markup, escape

PARIS = ZoneInfo("Europe/Paris")
MOIS = ("janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc.")
ESPACE_FINE = " "


def _local(dt):
    return dt.astimezone(PARIS) if dt.tzinfo else dt.replace(tzinfo=PARIS)


def date_complete(dt):
    if dt is None:
        return "—"
    d = _local(dt)
    return f"{d.day} {MOIS[d.month - 1]} {d.year} à {d:%H:%M}"


def relatif(dt, maintenant=None):
    """« il y a 5 min », « hier à 14:05 », « 12 oct. » : la date complète va dans l'attribut title."""
    if dt is None:
        return "—"
    d = _local(dt)
    m = _local(maintenant or datetime.now(PARIS))
    ecart = m - d
    if ecart < timedelta(minutes=1):
        return "à l'instant"
    if ecart < timedelta(hours=1):
        return f"il y a {int(ecart.total_seconds() // 60)} min"
    if d.date() == m.date():
        return f"il y a {int(ecart.total_seconds() // 3600)} h"
    if d.date() == (m - timedelta(days=1)).date():
        return f"hier à {d:%H:%M}"
    if d.year == m.year:
        return f"{d.day} {MOIS[d.month - 1]}"
    return f"{d.day} {MOIS[d.month - 1]} {d.year}"


def nombre(n):
    if n is None:
        return "—"
    return f"{int(n):,}".replace(",", ESPACE_FINE)


def dollars(x):
    if x is None:
        return "—"
    return f"{x:.2f}".replace(".", ",") + " $"


def pourcent(x):
    if x is None:
        return ""
    return f"{round(x * 100)}{ESPACE_FINE}%"


def compter_mots(texte):
    """Même règle que les contrôles de WF-06 : un mot contient au moins une lettre ou un chiffre."""
    return len([m for m in (texte or "").split() if re.search(r"\w", m)])


def sans_accents(texte):
    """Pour la recherche : « BÊTA » trouve « Bêta »."""
    decompose = unicodedata.normalize("NFD", texte or "")
    return "".join(c for c in decompose if unicodedata.category(c) != "Mn").casefold()


def surligner(texte, citation):
    """Texte échappé, la citation entourée de <mark>. Les mots sont cherchés dans l'ordre, quelle que soit la
    ponctuation ou la mise en forme Markdown entre eux (même tolérance que la vérification de WF-05)."""
    texte = texte or ""
    mots = re.findall(r"\w+", citation or "")
    if not mots:
        return Markup(escape(texte))
    motif = re.compile(r"[\W_]+".join(re.escape(m) for m in mots), re.IGNORECASE)
    trouve = motif.search(texte)
    if not trouve:
        return Markup(escape(texte))
    return (Markup(escape(texte[:trouve.start()])) + Markup("<mark>") + escape(trouve.group(0))
            + Markup("</mark>") + escape(texte[trouve.end():]))


def separer_pied(corps, campagne):
    """(texte rédigé par le modèle, pied de mail fixe). Le pied commence par le nom de l'expéditeur (WF-06)."""
    corps = corps or ""
    if campagne and campagne.get("expediteur_prenom") and campagne.get("expediteur_nom"):
        debut = f"\n\n{campagne['expediteur_prenom']} {campagne['expediteur_nom']}\n"
        position = corps.rfind(debut)
        if position >= 0:
            return corps[:position], corps[position + 2:]
    return corps, None
