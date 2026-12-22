"""Où lire le contrat du Studio. Ordre : --contrat, MINDSAY_CONTRACT_DIR, puis la copie fournie avec le skill mindsay-api."""
import os

CONTRAT = "core.yaml"
SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOURNI = os.path.normpath(os.path.join(SKILL, "..", "mindsay-api", "references", "contract"))
MESSAGE_FOURNI = "contrat : copie fournie avec mindsay-api"


def candidats(explicite=None):
    out = [explicite, os.environ.get("MINDSAY_CONTRACT_DIR")]
    return [(os.path.expanduser(c), "choisi") for c in out if c]


def trouver(explicite=None, fourni=True):
    """Retourne (dossier, genre) avec genre « choisi » ou « fourni », ou (None, None)."""
    for d, genre in candidats(explicite):
        if os.path.isfile(os.path.join(d, CONTRAT)):
            return d, genre
    if fourni and os.path.isfile(os.path.join(FOURNI, CONTRAT)):
        return FOURNI, "fourni"
    return None, None
