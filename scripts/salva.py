#!/usr/bin/env python3
"""Salva nel repository i dati prodotti da una Action senza pestare quelli delle altre.

Più Action scrivono in site/data/ (e tutte in meta.json). Invece di un rebase, che va in
conflitto su meta.json, si riparte dall'ultima versione di main, si ricopiano solo i file
"propri" della Action e si uniscono in meta.json solo le chiavi proprie.

Uso: python3 scripts/salva.py "messaggio" --file a.csv b.csv --chiavi k1 k2
(i percorsi dei file sono relativi a site/data)
"""
import argparse, json, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "data"


def git(*a, check=True):
    return subprocess.run(["git", *a], cwd=ROOT, check=check, text=True, capture_output=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("msg")
    ap.add_argument("--file", nargs="*", default=[])
    ap.add_argument("--chiavi", nargs="*", default=[])
    a = ap.parse_args()
    tmp = Path(tempfile.mkdtemp())
    files = [f for f in a.file if (DATA / f).exists()]
    for f in files:
        (tmp / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(DATA / f, tmp / f)
    mine = json.loads((DATA / "meta.json").read_text())
    git("config", "user.name", "github-actions[bot]")
    git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
    for tentativo in range(4):
        git("fetch", "-q", "origin", "main")
        git("reset", "-q", "--hard", "origin/main")
        for f in files:
            shutil.copy2(tmp / f, DATA / f)
        meta = json.loads((DATA / "meta.json").read_text())
        for k in a.chiavi:
            if k in mine:
                meta[k] = mine[k]
        (DATA / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n")
        git("add", "site/data")
        if git("diff", "--cached", "--quiet", check=False).returncode == 0:
            print("Nessuna novità da salvare")
            return
        git("commit", "-q", "-m", a.msg)
        if git("push", "-q", "origin", "HEAD:main", check=False).returncode == 0:
            print("Salvato:", ", ".join(files), "| chiavi:", ", ".join(a.chiavi))
            return
        print(f"push respinto (tentativo {tentativo + 1}), riprovo sull'ultima versione")
    sys.exit("impossibile salvare dopo 4 tentativi")


if __name__ == "__main__":
    main()
