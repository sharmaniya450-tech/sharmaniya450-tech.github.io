#!/usr/bin/env python3
"""Mirror niyasharma.framer.website into a local folder."""
import os, re, sys, urllib.request, urllib.parse, concurrent.futures as cf

SITE = "https://exact-writers-550027.framer.app"
OUT = sys.argv[1]
ASSET = os.path.join(OUT, "_assets")
UA = {"User-Agent": "Mozilla/5.0 (Macintosh) site-mirror"}

ASSET_RE = re.compile(r'https://(framerusercontent\.com|fonts\.gstatic\.com|fonts\.googleapis\.com)/[^"\'`\s\)\\,<>]+')
REL_MJS_RE = re.compile(r'["\'`](\./[A-Za-z0-9_\-\.]+\.(?:mjs|js|json))["\'`]')

def fetch(url):
    req = urllib.request.Request(url, headers=UA)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        if e.code == 404 and url.endswith("/404"):
            return e.read()
        raise

def asset_local(url):
    """framerusercontent URL -> path relative to _assets (query dropped)."""
    p = urllib.parse.urlparse(url)
    host = "" if p.netloc == "framerusercontent.com" else p.netloc + "/"
    path = urllib.parse.unquote(p.path).lstrip("/")
    if p.netloc == "fonts.googleapis.com":  # css2?family=... -> make a filename
        path = "css/" + re.sub(r"[^A-Za-z0-9]+", "_", p.query)[:120] + ".css"
    return host + path

def page_file(path):
    path = path.strip("/")
    return "index.html" if path == "" else path + ".html"

# ---------- 1. pages ----------
sitemap = fetch(SITE + "/sitemap.xml").decode()
pages = [urllib.parse.urlparse(u).path for u in re.findall(r"<loc>([^<]+)</loc>", sitemap)]
print(len(pages), "pages")
html = {}
for pth in pages:
    html[pth] = fetch(SITE + pth).decode("utf-8")

# ---------- 2. assets (recursive through .mjs) ----------
seen, queue = set(), []
def enqueue(u):
    u = u.replace("&amp;", "&")
    base = u.split("?")[0] if "framerusercontent.com" in u else u
    if base.endswith("/"): return
    if base not in seen:
        seen.add(base); queue.append(base)

for h in html.values():
    for m in ASSET_RE.finditer(h):
        enqueue(m.group(0))

texts = {}
def download(u):
    dest = os.path.join(ASSET, asset_local(u))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    try:
        data = fetch(u)
    except Exception as e:
        return u, None, str(e)
    with open(dest, "wb") as f:
        f.write(data)
    return u, data, None

failed = []
with cf.ThreadPoolExecutor(16) as ex:
    while queue:
        batch, queue[:] = list(queue), []
        for u, data, err in ex.map(download, batch):
            if err:
                failed.append((u, err)); continue
            if u.endswith((".mjs", ".js", ".css", ".json")) or "fonts.googleapis.com" in u:
                t = data.decode("utf-8", "replace"); texts[u] = t
                for m in ASSET_RE.finditer(t):
                    enqueue(m.group(0))
                if u.endswith(".mjs"):
                    d = u.rsplit("/", 1)[0]
                    for m in REL_MJS_RE.finditer(t):
                        enqueue(d + "/" + m.group(1)[2:])
    # CMS data: new URL(`./X.framercms`, `https://framerusercontent.com/modules/A/B/C.js`) -> /cms/A/B/X.framercms
    cms = set()
    for t in texts.values():
        for rel, base in re.findall(r'new URL\(`\./([^`]+\.framercms)`,`(https://framerusercontent\.com/modules/[^`]+)`\)', t):
            cms.add(base.rsplit("/", 1)[0].replace("/modules/", "/cms/") + "/" + rel)
    cms_data = {}
    for u, data, err in ex.map(download, sorted(cms)):
        if err: failed.append((u, err))
        else: cms_data[u] = data
    print(len(cms), "CMS data files")
    # images referenced inside the binary CMS data
    cms_imgs = set()
    for data in cms_data.values():
        for m in re.finditer(rb'https://framerusercontent\.com/[A-Za-z0-9_./-]+', data):
            cms_imgs.add(m.group(0).decode())
    for u in sorted(cms_imgs - seen):
        seen.add(u)
    for u, data, err in ex.map(download, sorted(cms_imgs)):
        if err: failed.append((u, err))
    print(len(cms_imgs), "images referenced by CMS data")
    # Same-length rewrite (byte offsets inside the file must not move):
    # "https://framerusercontent.com" (29 bytes) -> "/_assets/./././././././././/" style path that
    # the browser normalises to /_assets//images/... which the local server resolves.
    OLD = b"https://framerusercontent.com"
    NEW = b"/_assets" + b"/." * 10 + b"/"
    assert len(OLD) == len(NEW)
    for u, data in cms_data.items():
        with open(os.path.join(ASSET, asset_local(u)), "wb") as f:
            f.write(data.replace(OLD, NEW))
print(len(seen), "assets,", len(failed), "failed")
for u, e in failed: print("  FAIL", u, e)

# ---------- 3. rewrite JS/CSS (served from site root) ----------
def rewrite_abs(t, prefix):
    def sub(m):
        u = m.group(0)
        q = ""
        if "framerusercontent.com" in u and "?" in u:
            q = ""  # local copy is the original size; drop resize params
        return prefix + asset_local(u.split("?")[0] if "framerusercontent.com" in u else u) + q
    return ASSET_RE.sub(sub, t)

for u, t in texts.items():
    dest = os.path.join(ASSET, asset_local(u))
    with open(dest, "w", encoding="utf-8") as f:
        # css url() relative to its own file is awkward; root-absolute works on a server
        t = t.replace("let{createEditorBar:e}=await import(`https://framer.com/edit/init.mjs`);return{default:e()}", "return{default:()=>null}")  # no Framer editor bar
        # no "Made in Framer" badge
        t = re.sub(r'\w+&&(\w+\(\(\)=>\{\w+\(document\.getElementById\(`__framer-badge-container`\))', r'!1&&\1', t)
        f.write(rewrite_abs(t, "/_assets/"))

# ---------- 4. rewrite HTML ----------
DROP = [
    r'<script[^>]*src="https://events\.framer\.com[^>]*></script>',
    r'<link[^>]*href="https://framer\.com/edit/init\.mjs"[^>]*>',
    r'<script[^>]*framer\.com/edit[^<]*</script>',
]
for pth, h in html.items():
    fname = page_file(pth)
    depth = fname.count("/")
    up = "../" * depth
    for d in DROP:
        h = re.sub(d, "", h)
    # editor bar loader is an inline script referencing framer.com/edit
    h = re.sub(r'<script>[^<]*framer\.com/edit/init\.mjs[^<]*</script>', "", h)
    h = rewrite_abs(h, up + "_assets/")
    # Framer's runtime calls new URL(rel, base) with bases that are now root-relative; make them absolute
    shim = ("<script>(function(){var U=URL;window.URL=class extends U{constructor(u,b){"
            "if(typeof b==='string'&&b.charAt(0)==='/')b=location.origin+b;super(u,b)}}})();</script>")
    h = h.replace("<head>", "<head>" + shim, 1)
    h = h.replace("</head>", "<style>#__framer-badge-container{display:none!important}</style></head>", 1)
    # absolute links to the site -> relative
    h = h.replace(SITE + "/", up if up else "./")
    h = h.replace(SITE, up if up else "./")

    # internal page links: ./about, ../work/x, ./#top  ->  .html files
    def fix_href(m):
        attr, q, v = m.group(1), m.group(2), m.group(3)
        if re.match(r"^(https?:|mailto:|tel:|#|data:|javascript:)", v): return m.group(0)
        if "_assets/" in v: return m.group(0)
        absu = urllib.parse.urljoin(SITE + pth, v)
        pu = urllib.parse.urlparse(absu)
        frag = "#" + pu.fragment if pu.fragment else ""
        tf = page_file(pu.path)
        rel = os.path.relpath(tf, os.path.dirname(fname) or ".")
        return f"{attr}={q}{rel}{frag}{q}"
    h = re.sub(r'(href)=(["\'])(\.{1,2}/[^"\']*|\./)\2', fix_href, h)
    dest = os.path.join(OUT, fname)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(h)
print("wrote", len(html), "pages to", OUT)

# ---------- 5. make it work on static hosts (GitHub Pages / Cloudflare Pages) ----------
import subprocess
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, "-I", os.path.join(here, "prepare_for_hosting.py"), OUT], check=True)
