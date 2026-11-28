#!/usr/bin/env python3
"""Make the mirrored site work on a plain static host (GitHub Pages) as well as with serve.py.

Safe to run more than once. update_from_live.py runs it automatically.

    python3 prepare_for_hosting.py [site_folder]
"""
import glob, os, re, shutil, sys

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(__file__))
os.chdir(ROOT)

# 1. Framer's CMS asks for byte ranges via ?range=a-b,c-d. Static hosts ignore the query and send the
#    whole file, so slice the ranges out of the full file on the client when that happens.
OLD_CHECK = "if(l.length!==i)throw Error(`Request failed: Unexpected response length`);"
NEW_CHECK = ("if(l.length!==i){let z=new Uint8Array(i),q=0;for(let e of n){z.set(l.subarray(e.from,e.to),q);"
             "q+=e.to-e.from}l=z}")
for f in glob.glob("_assets/sites/*/*.mjs"):
    s = open(f, encoding="utf-8").read()
    if OLD_CHECK in s:
        open(f, "w", encoding="utf-8").write(s.replace(OLD_CHECK, NEW_CHECK))
        print("cms range fallback:", f)

# 2. Image URLs inside the binary CMS files were rewritten (same byte length) to a path that
#    normalises to /_assets//images/... — a double slash static hosts may not resolve.
#    Use one that normalises to /_assets/cm/images/... and put the images there too.
URL_29 = b"https://framerusercontent.com"
DOUBLE = b"/_assets" + b"/." * 10 + b"/"
SINGLE = b"/_assets" + b"/." * 9 + b"/cm"
assert len(URL_29) == len(DOUBLE) == len(SINGLE)
needed = set()
for f in glob.glob("_assets/cms/**/*.framercms", recursive=True):
    b = open(f, "rb").read()
    nb = b.replace(URL_29, SINGLE).replace(DOUBLE, SINGLE)
    for m in re.finditer(re.escape(SINGLE) + rb"/([A-Za-z0-9_./-]+)", nb):
        needed.add(m.group(1).decode())
    if nb != b:
        open(f, "wb").write(nb)
        print("cms image paths:", f)
for rel in sorted(needed):
    src, dst = os.path.join("_assets", rel), os.path.join("_assets", "cm", rel)
    if os.path.isfile(src) and not os.path.isfile(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
print(len(needed), "CMS images available under _assets/cm/")

# 3. Clean URLs (/about, /work/braven) like the live site; GitHub Pages maps them to the .html files.
def clean(m):
    q, v = m.group(1), m.group(2)
    path, sep, frag = v.partition("#")
    if path.endswith("index.html"):
        path = path[: -len("index.html")] or "./"
    elif path.endswith(".html"):
        path = path[:-5]
    if path in ("", "./") and not path.startswith("."):
        path = "./"
    return f"href={q}{path}{sep}{frag}{q}"

for f in glob.glob("**/*.html", recursive=True):
    s = open(f, encoding="utf-8").read()
    n = re.sub(r'href=(["\'])((?!https?:|mailto:|tel:|#|data:|javascript:)(?![^"\']*_assets/)[^"\']*\.html(?:#[^"\']*)?)\1',
               clean, s)
    if n != s:
        open(f, "w", encoding="utf-8").write(n)

# 4. GitHub Pages runs Jekyll by default, which skips folders starting with "_" (like _assets).
open(".nojekyll", "w").close()
print("done")
