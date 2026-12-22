#!/usr/bin/env python3
"""Étape 0 du skill mindsay-help-center-clone : vérifie chaque prérequis et dit quoi faire s'il manque.

    python3 scripts/preflight.py            # contrôle complet (lance aussi l'auto-test hors ligne)
    python3 scripts/preflight.py --rapide   # sans l'auto-test
    python3 scripts/preflight.py --json     # sortie lisible par un programme

Une ligne par prérequis :  ✅ ce qui est prêt · ❌ « manque X → la commande » (bloquant) · ℹ️ conseil (jamais bloquant).
Code de sortie : 0 si rien ne bloque, 1 sinon. Ne contacte aucun serveur Mindsay, n'écrit rien, n'affiche jamais une clé.
Bibliothèque standard seulement, Python 3.9 ou plus : rien à installer.
"""
import glob
import json
import os
import shutil
import subprocess
import sys

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~")
# Les fichiers du contrat que le skill lit (même liste que CONTRACT_FILES de hc_clone.py : un test le garantit).
CONTRACT_FILES = (
    "core.yaml",
    "article-schema.json",
    "public-names.ts",
    "install-code.ts",
)
BUNDLED_CONTRACT = os.path.normpath(os.path.join(SKILL, "..", "mindsay-api", "references", "contract"))


def contract_missing(folder):
    return [f for f in CONTRACT_FILES if not os.path.isfile(os.path.join(folder, f))]


def read_env_names(path):
    """Les noms et la passerelle d'un profil, jamais la clé."""
    out = {}
    try:
        with open(path, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    k = "MINDSAY_KEY" if k.strip() == "MINDSAY_API_KEY" else k.strip()
                    if k in ("MINDSAY_GATEWAY", "MINDSAY_ORG_NAME", "MINDSAY_KEY"):
                        out[k] = v.strip()
    except OSError:
        pass
    return out


def check_python():
    v = sys.version_info
    if v >= (3, 9):
        return "ok", f"Python {v.major}.{v.minor}", None
    return "bloquant", f"Python {v.major}.{v.minor} trop ancien (3.9 ou plus requis)", "brew install python"


def find_kb():
    for c in (
        os.environ.get("MINDSAY_API_DIR"),
        os.path.join(SKILL, "..", "mindsay-api", "scripts"),
        os.path.join(HOME, ".claude", "skills", "mindsay-api", "scripts"),
    ):
        if c and os.path.isfile(os.path.join(c, "kb.py")):
            return os.path.normpath(c)
    return None


def check_kb():
    path = find_kb()
    if path:
        return "ok", f"mindsay-api trouvé ({path})", None
    return (
        "bloquant",
        "manque le skill mindsay-api à côté de celui-ci",
        "installer le plugin « mindsay » : il contient mindsay-api et ce skill côte à côte",
    )


def check_helper():
    hc = os.path.join(SKILL, "scripts", "hc_clone.py")
    if not os.path.isfile(hc):
        return "bloquant", "manque scripts/hc_clone.py (installation incomplète du skill)", "réinstaller le plugin « mindsay »"
    return "ok", "hc_clone.py présent", None


def check_selftest(rapide):
    if rapide:
        return "info", "auto-test sauté (--rapide)", None
    st = os.path.join(SKILL, "scripts", "selftest.py")
    if not os.path.isfile(st):
        return "bloquant", "manque scripts/selftest.py", "réinstaller le plugin « mindsay »"
    try:
        r = subprocess.run([sys.executable, "-I", st], capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        return "bloquant", "l'auto-test ne finit pas", "python3 -I scripts/selftest.py et lire la dernière ligne"
    n = r.stdout.count("PASS")
    if r.returncode == 0 and n >= 6:
        return "ok", f"auto-test hors ligne : {n} PASS", None
    return "bloquant", f"auto-test en échec ({n} PASS)", "python3 -I scripts/selftest.py : lire l'erreur affichée"


def check_profile():
    if os.environ.get("MINDSAY_KEY"):
        gw = os.environ.get("MINDSAY_GATEWAY", "https://app.mindsay.io/gw/api")
        return "ok", f"clé d'API dans l'environnement ({'PRODUCTION' if 'app.mindsay.io' in gw else 'passerelle de test'})", None
    chosen = os.environ.get("MINDSAY_PROFILE")
    if chosen and not os.path.isfile(os.path.expanduser(chosen)):
        return "bloquant", f"MINDSAY_PROFILE pointe vers un fichier absent ({chosen})", "unset MINDSAY_PROFILE, ou créer le fichier de profil (voir la commande ci-dessous)"
    files = [os.path.join(HOME, ".config", "mindsay", ".env")] + sorted(glob.glob(os.path.join(HOME, ".claude", "mindsay", "*.env")))
    ok = []
    for f in files:
        d = read_env_names(f)
        if d.get("MINDSAY_KEY"):
            env = "PRODUCTION" if "app.mindsay.io" in d.get("MINDSAY_GATEWAY", "app.mindsay.io") else "passerelle de test"
            ok.append(" · ".join(x for x in (os.path.basename(f)[:-4] or "clé par défaut", d.get("MINDSAY_ORG_NAME"), env) if x))
    if ok:
        return "ok", "clé d'API : " + " | ".join(ok), None
    return (
        "bloquant",
        "aucune clé d'API Mindsay",
        "créez la clé dans Mindsay (Paramètres › Intégrations › Clés API), puis écrivez vous-même MINDSAY_API_KEY=msk_… dans ~/.config/mindsay/.env (jamais dans la conversation)",
    )


def check_contract():
    """Où le skill lit le contrat du Studio : MINDSAY_CONTRACT_DIR, sinon la copie fournie avec mindsay-api."""
    local = os.environ.get("MINDSAY_CONTRACT_DIR")
    bad = ""
    if local:
        miss = contract_missing(os.path.expanduser(local))
        if not miss:
            return "ok", f"contrat du Studio lu dans MINDSAY_CONTRACT_DIR ({local})", None
        bad = f"MINDSAY_CONTRACT_DIR ({local}) est incomplet (manque {miss[0]}) ; "
    if not contract_missing(BUNDLED_CONTRACT):
        return "ok", bad + "contrat du Studio : copie fournie avec mindsay-api", None
    return (
        "bloquant",
        bad + "contrat du Studio introuvable",
        "installer le plugin « mindsay » (le contrat est dans mindsay-api/references/contract)",
    )


def check_chrome():
    found = any(os.path.exists(p) for p in ("/Applications/Google Chrome.app", "/usr/bin/google-chrome", "/usr/bin/chromium")) or shutil.which("google-chrome")
    if found:
        return "info", "Chrome présent : lancez `claude --chrome` pour la comparaison côte à côte et les pages qui bloquent la lecture automatique", None
    return "info", "Chrome absent : sans lui, pas de comparaison côte à côte ni de lecture des pages dynamiques (installez Chrome + l'extension Claude)", "brew install --cask google-chrome"


def check_gh():
    if not shutil.which("gh"):
        return "info", "gh absent : seulement utile pour une page de démonstration GitHub Pages", "brew install gh && gh auth login"
    try:
        r = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True, timeout=30)
        if r.returncode == 0:
            return "info", "gh connecté (pages de démonstration possibles)", None
    except (subprocess.TimeoutExpired, OSError):
        pass
    return "info", "gh non connecté : seulement utile pour une page de démonstration", "gh auth login"


def check_runs_dir():
    d = os.path.join(HOME, ".claude", "mindsay", "runs")
    try:
        os.makedirs(d, exist_ok=True)
        probe = os.path.join(d, ".ecriture-ok")
        open(probe, "w").close()
        os.remove(probe)
        return "ok", f"journaux de reprise inscriptibles ({d})", None
    except OSError as e:
        return "bloquant", f"dossier des journaux non inscriptible ({d} : {e})", f"mkdir -p {d} && chmod u+rwx {d}"


def run(rapide=False):
    checks = [
        ("python", check_python()),
        ("mindsay-api", check_kb()),
        ("hc_clone.py", check_helper()),
        ("auto-test", check_selftest(rapide)),
        ("profil", check_profile()),
        ("contrat du Studio", check_contract()),
        ("journaux", check_runs_dir()),
        ("chrome", check_chrome()),
        ("gh", check_gh()),
    ]
    return [{"nom": n, "etat": s, "message": m, "commande": c} for n, (s, m, c) in checks]


def main(argv):
    rapide = "--rapide" in argv
    results = run(rapide)
    if "--json" in argv:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            icon = {"ok": "✅", "bloquant": "❌", "info": "ℹ️ "}[r["etat"]]
            print(f"{icon} {r['message']}")
            if r["commande"]:
                print(f"     → {r['commande']}")
        n = sum(r["etat"] == "bloquant" for r in results)
        print("\nTout est prêt." if n == 0 else f"\n{n} point(s) bloquant(s) : corrigez-les dans l'ordre, puis relancez.")
    return 1 if any(r["etat"] == "bloquant" for r in results) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
