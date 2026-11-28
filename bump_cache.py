#!/usr/bin/env python3
"""Give every page script (.mjs) a new file name so browsers fetch the latest copy.

GitHub Pages lets browsers reuse a saved copy of a file for up to 10 minutes.
After editing any page script, run this once before pushing:

    python3 bump_cache.py

It renames e.g. `framer.DI-tZuf7.v3.mjs` -> `framer.DI-tZuf7.v4.mjs` (adding `.v1`
the first time) and rewrites every reference in the .html, .mjs and .json files.
"""
import os, re, glob

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)

scripts = [p for p in glob.glob("_assets/**/*.mjs", recursive=True)]
renames = {}
for p in scripts:
    d, name = os.path.split(p)
    m = re.match(r"^(.*?)(?:\.(?:v(\d+)|niya(\d+)))?\.mjs$", name)
    stem, v, legacy = m.group(1), m.group(2), m.group(3)
    n = int(v or legacy or 0) + 1
    renames[name] = f"{stem}.v{n}.mjs"

# One regex that matches any old name as a whole file name.
names = sorted(renames, key=len, reverse=True)
pattern = re.compile(r"(?<![A-Za-z0-9_.\-])(" + "|".join(map(re.escape, names)) + r")(?![A-Za-z0-9_\-])")

texts = [p for p in glob.glob("**/*", recursive=True)
         if p.endswith((".html", ".mjs", ".json")) and not p.startswith(".git")]
changed = 0
for p in texts:
    with open(p, encoding="utf-8") as f:
        s = f.read()
    n = pattern.sub(lambda m: renames[m.group(1)], s)
    if n != s:
        with open(p, "w", encoding="utf-8") as f:
            f.write(n)
        changed += 1

for p in scripts:
    d, name = os.path.split(p)
    os.rename(p, os.path.join(d, renames[name]))

print(f"Renamed {len(renames)} scripts; updated references in {changed} files.")
