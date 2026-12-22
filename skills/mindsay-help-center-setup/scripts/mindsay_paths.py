"""Chemins communs aux scripts du skill : jamais de chemin de poste en dur.

- `skill_dir()`      : le dossier du skill (relatif à ce fichier).
- `find_contract()`     : le dossier qui contient le contrat du Studio (`core.yaml`).
- `sibling_script()` : un script d'un skill frère (`mindsay-api`, `mindsay-help-center-clone`) rangé dans le même dossier `skills/`.
- `die()`            : une erreur qui dit quoi faire (code de sortie 2 = mauvais usage ou prérequis manquant).
"""
import os
import sys

CONTRACT_REL = "core.yaml"
NAMES_REL = "public-names.ts"
HERE = os.path.dirname(os.path.abspath(__file__))
TEST_CONTRACT_DIR = os.path.join(HERE, "tests", "fixtures", "contract")


def die(msg, code=2):
    sys.stderr.write(msg.rstrip() + "\n")
    sys.exit(code)


def skill_dir():
    return os.path.dirname(HERE)


def _is_contract(root):
    return bool(root) and os.path.isfile(os.path.join(root, CONTRACT_REL))


def contract_candidates():
    out = [os.environ.get("MINDSAY_CONTRACT_DIR", "")]
    return [c for c in out if c]


BUNDLED_CONTRACT = os.path.join(os.path.dirname(os.path.dirname(HERE)), "mindsay-api", "references", "contract")


def find_contract(allow_test_contract=False, allow_bundled=True):
    """Dossier du contrat : MINDSAY_CONTRACT_DIR, sinon la copie fournie avec mindsay-api. None si rien n'est trouvé."""
    for c in contract_candidates():
        if _is_contract(c):
            return c
    if allow_bundled and _is_contract(BUNDLED_CONTRACT):
        return BUNDLED_CONTRACT
    if allow_test_contract and _is_contract(TEST_CONTRACT_DIR):
        return TEST_CONTRACT_DIR
    return None


def contract_kind(path):
    return "fourni" if path and os.path.normpath(path) == os.path.normpath(BUNDLED_CONTRACT) else "choisi"


CONTRACT_HELP = (
    "Le contrat du Studio est introuvable.\n"
    "  Installez le skill mindsay-api à côté de celui-ci : il le fournit (mindsay-api/references/contract)."
)


def require_contract(allow_test_contract=False):
    f = find_contract(allow_test_contract)
    if not f:
        die(CONTRACT_HELP)
    return f


def sibling_script(skill, rel):
    """Chemin d'un script d'un skill frère, ou None s'il n'est pas installé à côté."""
    for base in (os.path.dirname(skill_dir()), os.path.join(os.path.expanduser("~"), ".claude", "skills")):
        p = os.path.join(base, skill, rel)
        if os.path.isfile(p):
            return p
    return None


def need_file(path, what, hint=""):
    if not os.path.isfile(path):
        die("Fichier introuvable : %s (%s).%s" % (path, what, (" " + hint) if hint else ""))
    return path
