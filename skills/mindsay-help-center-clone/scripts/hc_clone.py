"""
Aide du skill mindsay-help-center-clone . Réutilise le transport de
mindsay-api (kb.py : clé, organisation, passerelle, reprises, garde « seulement la passerelle ») et ajoute ce
qu'un clonage demande en plus :

    python3 hc_clone.py --run <chantier> run-log
        Affiche le chemin du journal de reprise de ce chantier.

    python3 hc_clone.py --run <chantier> contrat
        Affiche le dossier qui contient les fichiers lus par le skill (contrat, catalogue des
        blocs d'article, noms CSS publics, code d'installation) : MINDSAY_CONTRACT_DIR s'il est défini,
        sinon la copie fournie avec le skill mindsay-api.
        Écrit aussi l'origine sur la sortie d'erreur.

    python3 hc_clone.py --run <chantier> plan-only on|off|status
        « on » pose un verrou : plus aucune écriture dans Mindsay pour ce chantier (step, publish,
        if-match, envois de fichiers refusent, code de sortie 3). « off » le retire (au « Lancer »).

    python3 hc_clone.py --run <chantier> step <clé> <MÉTHODE> <chemin> [json | @fichier.json]
        Une écriture, une seule fois par clé pour ce chantier. Relancée, elle rend l'identifiant
        enregistré au lieu de créer un doublon. Affiche {"key": ..., "value": ...}.

    python3 hc_clone.py --run <chantier> publish <clé> <idArticle> <CANAL1,CANAL2,…> <langue1,langue2,…>
        Relecture → publication dans chaque langue listée (une langue SKIPPED est retentée sur sa
        propre route) → canaux. Affiche {"live": [...], "offline": [...]} ; code 1 si une langue reste
        hors ligne. Journalisé sous <clé> une fois complet. Articles seulement : jamais un dossier.

    python3 hc_clone.py --run <chantier> if-match <MÉTHODE> <chemin> <révision> [json | @fichier.json]
        Un appel qui demande `If-Match` (sauvegarde du brouillon du centre, publication). Affiche le
        statut et le corps ; code 1 hors 2xx. Un 409/412 veut dire : relire la révision du brouillon.

    python3 hc_clone.py --run <chantier> article-image <idArticle> <fichier-ou-url>
        Envoie une image du corps d'un article (POST /core/articles/{id}/images). Affiche la réponse
        enregistrée (son `url` va dans le nœud image Tiptap).

    python3 hc_clone.py --run <chantier> centre-file <idCentre> <image|font|icon> <fichier-ou-url>
        Envoie un fichier au centre d'aide (POST /core/admin/help-centers/{id}/files) : logo, images
        d'en-tête et de pied, polices (woff2 seulement), icônes.

Les envois sont reprenables aussi : la clé est la source (URL ou chemin) + l'identifiant cible.
Un <fichier-ou-url> en https://… est d'abord téléchargé dans un dossier temporaire neuf, plafonné en
taille et vérifié en type (image/*, font/woff2), jamais ouvert ni exécuté : il est seulement renvoyé tel quel.
Codes de sortie : 0 ok · 1 refus du serveur ou langue hors ligne · 2 mauvais usage / fichier manquant · 3 verrou plan-only.
"""

import hashlib
import json
import mimetypes
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request
import uuid

MAX_DOWNLOAD = 10 * 1024 * 1024
ALLOWED_TYPES = ("image/", "font/woff2", "application/font-woff2")
RUNS_DIR = os.path.join(os.path.expanduser("~"), ".claude", "mindsay", "runs")


def _find_kb_dir():
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [
        os.environ.get("MINDSAY_API_DIR"),
        # mindsay-api sits next to this skill, in this repository and once installed.
        os.path.join(here, "..", "..", "mindsay-api", "scripts"),
        os.path.join(os.path.expanduser("~"), ".claude", "skills", "mindsay-api", "scripts"),
    ]
    for path in candidates:
        if path and os.path.isfile(os.path.join(path, "kb.py")):
            return path
    sys.exit(
        "kb.py introuvable : le skill mindsay-api doit se trouver à côté de celui-ci. "
        "Installez le plugin « mindsay » (il contient mindsay-api), "
        "ou indiquez son dossier scripts avec MINDSAY_API_DIR. "
        "Contrôle complet : python3 scripts/preflight.py"
    )


def _parse_run(argv):
    if len(argv) < 3 or argv[1] != "--run":
        print(__doc__)
        sys.exit(2)
    slug = argv[2]
    if not slug.replace("-", "").replace("_", "").isalnum():
        sys.exit("chantier : lettres, chiffres, - et _ seulement (ex. aide-exemple-fr = domaine du site, points remplacés par des tirets)")
    return slug, argv[3:]


SLUG, ARGS = _parse_run(sys.argv)
os.makedirs(RUNS_DIR, exist_ok=True)
PLAN_ONLY_FLAG = os.path.join(RUNS_DIR, f"{SLUG}.plan-only")
# kb.step() reads MINDSAY_MANIFEST at import time: set it first.
os.environ["MINDSAY_MANIFEST"] = os.path.join(RUNS_DIR, f"{SLUG}.json")
sys.path.insert(0, _find_kb_dir())
import kb  # noqa: E402


def _download(url):
    if not url.startswith(("https://", "http://")):
        sys.exit(f"ce n'est pas une adresse http(s) : {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (mindsay-help-center-clone)"})
    try:
        resp_cm = urllib.request.urlopen(req, timeout=60)
    except (urllib.error.URLError, OSError) as err:
        sys.exit(f"téléchargement impossible ({url}) : {err}. Un 403 est un mur du site : demandez le fichier, ne le contournez pas.")
    with resp_cm as resp:
        ctype = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        if not ctype.startswith(ALLOWED_TYPES):
            sys.exit(f"refusé {url} : le type {ctype or 'inconnu'} n'est ni une image ni du woff2. Téléchargez le fichier vous-même et donnez son chemin.")
        data = resp.read(MAX_DOWNLOAD + 1)
    if len(data) > MAX_DOWNLOAD:
        sys.exit(f"refusé {url} : plus de {MAX_DOWNLOAD // (1024 * 1024)} Mo. Réduisez le fichier ou prenez-en un autre.")
    folder = tempfile.mkdtemp(prefix="hc-clone-")
    name = os.path.basename(url.split("?")[0]) or "file"
    path = os.path.join(folder, name)
    with open(path, "wb") as fh:
        fh.write(data)
    return path, ctype


def _local(source):
    if source.startswith(("https://", "http://")):
        return _download(source)
    if not os.path.isfile(source):
        sys.exit(f"fichier introuvable : {source}. Donnez un chemin existant ou une adresse https://.")
    ctype = mimetypes.guess_type(source)[0] or "application/octet-stream"
    if source.lower().endswith(".woff2"):
        ctype = "font/woff2"
    return source, ctype


def _multipart(fields, file_path, file_type):
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in fields.items():
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode()
        )
    with open(file_path, "rb") as fh:
        content = fh.read()
    filename = "".join(c for c in os.path.basename(file_path) if c not in '"\r\n\\') or "file"
    parts.append(
        (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
            f'filename="{filename}"\r\nContent-Type: {file_type}\r\n\r\n'
        ).encode()
        + content
        + b"\r\n"
    )
    parts.append(f"--{boundary}--\r\n".encode())
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def _post_file(path, fields, file_path, file_type, tries=4):
    """Même contrat que kb.call() : (statut, corps), ne lève jamais sur une erreur HTTP."""
    url = kb._url(path)
    body, ctype = _multipart(fields, file_path, file_type)
    for attempt in range(tries):
        req = urllib.request.Request(url, data=body, method="POST")
        kb._headers(req)
        req.add_header("Content-Type", ctype)
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                raw = resp.read().decode()
                return resp.status, (json.loads(raw) if raw.strip() else None)
        except urllib.error.HTTPError as err:
            raw = err.read().decode()
            if err.code in kb.RETRYABLE and attempt < tries - 1:
                time.sleep(kb._retry_after(err.headers.get("Retry-After"), attempt))
                continue
            try:
                return err.code, json.loads(raw)
            except ValueError:
                return err.code, raw
        except urllib.error.URLError as err:
            if attempt < tries - 1:
                time.sleep(2 ** (attempt + 1))
                continue
            return 0, str(err)
    return 0, "retries exhausted"


def _call_if_match(method, path, revision, body):
    """Sauvegarde et publication du brouillon du centre : `If-Match` (révision du brouillon) obligatoire.

    Pas de nouvelle tentative sur 409/412 : une révision périmée veut dire relire le brouillon, jamais renvoyer.
    """
    url = kb._url(path)
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(4):
        req = urllib.request.Request(url, data=data, method=method)
        kb._headers(req)
        req.add_header("If-Match", f'"{revision}"')
        if data:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read().decode()
                return resp.status, (json.loads(raw) if raw.strip() else None)
        except urllib.error.HTTPError as err:
            raw = err.read().decode()
            if err.code in kb.RETRYABLE and attempt < 3:
                time.sleep(kb._retry_after(err.headers.get("Retry-After"), attempt))
                continue
            try:
                return err.code, json.loads(raw)
            except ValueError:
                return err.code, raw
        except urllib.error.URLError as err:
            if attempt < 3:
                time.sleep(2 ** (attempt + 1))
                continue
            return 0, str(err)
    return 0, "retries exhausted"


CONTRACT_FILES = (
    "core.yaml",
    "article-schema.json",
    "public-names.ts",
    "install-code.ts",
)
# Le contrat du Studio fourni avec le skill mindsay-api.
BUNDLED_CONTRACT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "mindsay-api", "references", "contract"))


def _contract_missing(folder):
    """Les fichiers du contrat qui manquent dans `folder` (liste vide = dossier valide)."""
    return [f for f in CONTRACT_FILES if not os.path.isfile(os.path.join(folder, f))]


def _contract_with_source():
    """(dossier, origine) : où le skill lit le contrat du Studio.

    Ordre : MINDSAY_CONTRACT_DIR (une copie plus récente), sinon la copie fournie avec mindsay-api.
    Origine : « choisi » ou « fourni ».
    """
    local = os.environ.get("MINDSAY_CONTRACT_DIR")
    if local:
        missing = _contract_missing(os.path.expanduser(local))
        if not missing:
            return os.path.expanduser(local), "choisi"
        print(f"MINDSAY_CONTRACT_DIR={local} est incomplet (manque {missing[0]}) : je cherche ailleurs.", file=sys.stderr)
    if not _contract_missing(BUNDLED_CONTRACT):
        return BUNDLED_CONTRACT, "fourni"
    sys.exit(
        "Le contrat du Studio est introuvable. Installez le skill mindsay-api à côté de celui-ci "
        "(il fournit le contrat : mindsay-api/references/contract)."
    )


def _contract_dir():
    """Le dossier qui contient les fichiers du contrat (voir _contract_with_source)."""
    return _contract_with_source()[0]


def _record(key, value):
    manifest = kb._load()
    manifest[key] = value
    with open(kb.MANIFEST_PATH, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)


def _publish(key, article_id, channels, locales):
    """DRAFT → IN_REVIEW → PUBLISHED dans chaque langue listée → canaux.

    La publication d'un article répond 207 avec un résultat par langue et n'est jamais
    tout-ou-rien : une langue peut revenir SKIPPED. Chaque langue SKIPPED dont la raison
    n'est pas NOTHING_TO_PUBLISH (déjà en ligne) est retentée sur sa propre route, après sa
    propre relecture. Les langues encore hors ligne sont rendues dans `offline` (code 1), jamais cachées.
    Journalisé seulement une fois complet : un plantage rejoue toute la séquence, et chaque
    appel de la séquence se répète sans risque.
    """
    done = kb._load().get(key)
    if done:
        return done
    status, art = kb.call("GET", f"/core/articles/{article_id}")
    if status != 200:
        sys.exit(f"ÉCHEC {key} : lecture de l'article HTTP {status}. L'article {article_id} existe-t-il dans cette organisation ?")
    source = art["sourceLocale"]
    wanted = [source] + [l for l in locales if l != source]

    # Already IN_REVIEW or PUBLISHED on a rerun → 400; the publish below decides.
    kb.call("PUT", f"/core/articles/{article_id}/submit-review")
    status, outcome = kb.call("PUT", f"/core/articles/{article_id}/publish", {"locales": wanted})
    if status not in (200, 204, 207):
        sys.exit(f"ÉCHEC {key} : publication HTTP {status} {json.dumps(outcome)[:400]}")
    results = {r["locale"]: r for r in (outcome or {}).get("results", []) if isinstance(r, dict)}

    live, offline = [], []
    for loc in wanted:
        res = results.get(loc, {})
        if res.get("status") == "PUBLISHED" or res.get("reason") == "NOTHING_TO_PUBLISH":
            live.append(loc)
            continue
        if res.get("reason") == "NO_CONTENT":
            offline.append({"locale": loc, "reason": "NO_CONTENT"})
            continue
        kb.call("PUT", f"/core/articles/{article_id}/translations/{loc}/submit-review")
        s, out = kb.call("PUT", f"/core/articles/{article_id}/translations/{loc}/publish")
        mine = [r for r in (out or {}).get("results", []) if isinstance(r, dict) and r.get("locale") == loc]
        if s in (200, 204) or (mine and mine[0].get("status") == "PUBLISHED"):
            live.append(loc)
        else:
            reason = mine[0].get("reason") if mine else f"HTTP {s}"
            offline.append({"locale": loc, "reason": reason})

    status, body = kb.call("PUT", f"/core/articles/{article_id}/channels", {"channels": channels})
    if status not in (200, 204):
        sys.exit(f"ÉCHEC {key} : canaux HTTP {status} {json.dumps(body)[:400]}")

    result = {"key": key, "id": article_id, "live": live, "offline": offline, "channels": channels}
    if not offline:
        _record(key, result)
    return result


def _upload_once(key, path, fields, source):
    manifest = kb._load()
    if key in manifest:
        return manifest[key]
    file_path, file_type = _local(source)
    status, payload = _post_file(path, fields, file_path, file_type)
    if status not in (200, 201):
        sys.exit(f"ÉCHEC {key} : HTTP {status} {json.dumps(payload)[:400]}. Relisez le schéma de la requête dans le contrat (core.yaml) : un 400 veut dire un champ faux.")
    manifest = kb._load()
    manifest[key] = payload
    with open(kb.MANIFEST_PATH, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
    return payload


def _key(*parts):
    return "upload:" + hashlib.sha1("|".join(parts).encode()).hexdigest()[:16]


def _read_body(raw):
    """Le corps JSON d'une commande : du JSON en ligne, ou @fichier.json."""
    if raw.startswith("@"):
        if not os.path.isfile(raw[1:]):
            sys.exit(f"fichier introuvable : {raw[1:]}. Écrivez le corps JSON dans ce fichier, puis relancez.")
        with open(raw[1:], encoding="utf-8") as fh:
            raw = fh.read()
    try:
        return json.loads(raw)
    except ValueError as err:
        sys.exit(f"corps JSON invalide ({err}). Vérifiez les guillemets, ou passez par @fichier.json.")


def _plan_only_active():
    return os.path.exists(PLAN_ONLY_FLAG)


def _refuse_write(what):
    """Verrou « plan-only » : une écriture dans Mindsay est refusée tant qu'il est posé."""
    if _plan_only_active():
        print(
            f"REFUSÉ ({what}) : le chantier « {SLUG} » est en lecture seule (plan-only). "
            f"Rien n'est écrit dans Mindsay. Pour lancer : python3 hc_clone.py --run {SLUG} plan-only off",
            file=sys.stderr,
        )
        sys.exit(3)


def _need_key():
    """Avant un appel réseau : une clé doit exister (profil ou variables), sans jamais l'afficher."""
    if os.environ.get("MINDSAY_KEY"):
        return
    sys.exit(
        "Aucune clé d'API Mindsay trouvée. Créez-la dans Mindsay (Paramètres › Intégrations › Clés API), puis écrivez vous-même "
        "MINDSAY_API_KEY=msk_… dans ~/.config/mindsay/.env, jamais dans la conversation. Contrôle complet : python3 scripts/preflight.py"
    )


def main():
    if not ARGS:
        print(__doc__)
        sys.exit(2)
    cmd, rest = ARGS[0], ARGS[1:]
    if cmd == "run-log":
        print(kb.MANIFEST_PATH)
        return
    if cmd == "contrat":
        folder, origin = _contract_with_source()
        print("Contrat lu dans : %s (%s)" % (folder, {"choisi": "MINDSAY_CONTRACT_DIR", "fourni": "copie fournie avec mindsay-api"}[origin]), file=sys.stderr)
        print(folder)
        return
    if cmd == "plan-only":
        mode = rest[0] if rest else "status"
        if mode == "on":
            open(PLAN_ONLY_FLAG, "w").close()
            print(f"plan-only ACTIF pour « {SLUG} » : aucune écriture dans Mindsay.")
        elif mode == "off":
            if os.path.exists(PLAN_ONLY_FLAG):
                os.remove(PLAN_ONLY_FLAG)
            print(f"plan-only RETIRÉ pour « {SLUG} » : les écritures sont permises.")
        elif mode == "status":
            print("plan-only actif" if _plan_only_active() else "plan-only inactif")
        else:
            sys.exit("usage : plan-only on|off|status")
        return
    if cmd == "step" and len(rest) >= 3:
        key, method, path = rest[0], rest[1].upper(), rest[2]
        if method != "GET":
            _refuse_write(f"step {key}")
        _need_key()
        body = _read_body(rest[3]) if len(rest) > 3 else None
        print(json.dumps({"key": key, "value": kb.step(key, method, path, body)}, ensure_ascii=False))
        return
    if cmd == "publish" and len(rest) == 4:
        # Pas `kb.py diffuse` depuis le shell : il ne publie que la langue d'écriture
        # et journalise ses étapes hors du journal de ce chantier.
        key, article_id, channels, locales = rest
        _refuse_write(f"publish {key}")
        _need_key()
        result = _publish(
            key,
            article_id,
            [c for c in channels.split(",") if c],
            [l for l in locales.split(",") if l],
        )
        print(json.dumps(result, ensure_ascii=False))
        sys.exit(0 if not result.get("offline") else 1)
    if cmd == "if-match" and len(rest) >= 3:
        method, path, revision = rest[0].upper(), rest[1], rest[2]
        if method != "GET":
            _refuse_write(f"if-match {method} {path}")
        _need_key()
        body = _read_body(rest[3]) if len(rest) > 3 else None
        status, payload = _call_if_match(method, path, revision, body)
        print(f"HTTP {status}")
        print(json.dumps(payload, indent=2, ensure_ascii=False) if not isinstance(payload, str) else payload)
        if status in (409, 412):
            print("Révision périmée : relisez le brouillon (GET …/draft), réappliquez vos changements, renvoyez.", file=sys.stderr)
        sys.exit(0 if 200 <= status < 300 else 1)
    if cmd == "article-image" and len(rest) == 2:
        article_id, source = rest
        _refuse_write(f"article-image {article_id}")
        _need_key()
        result = _upload_once(
            _key("article-image", article_id, source), f"/core/articles/{article_id}/images", {}, source
        )
        print(json.dumps(result, ensure_ascii=False))
        return
    if cmd == "centre-file" and len(rest) == 3:
        centre_id, kind, source = rest
        if kind not in ("image", "font", "icon"):
            sys.exit("kind doit valoir image, font ou icon")
        _refuse_write(f"centre-file {centre_id}")
        _need_key()
        result = _upload_once(
            _key("centre-file", centre_id, kind, source),
            f"/core/admin/help-centers/{centre_id}/files",
            {"kind": kind},
            source,
        )
        print(json.dumps(result, ensure_ascii=False))
        return
    print(f"commande inconnue ou arguments manquants : {cmd}\n", file=sys.stderr)
    print(__doc__)
    sys.exit(2)


if __name__ == "__main__":
    main()
