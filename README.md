# Niya Sharma portfolio: local copy

A full offline mirror of https://niyasharma.framer.website: 16 pages, plus every script, font, image and CMS data file it uses (about 26 MB).

## Run it

```bash
cd niya-website
python3 serve.py
```

Open http://localhost:8000 (or `python3 serve.py 3000` for another port).

Use the server rather than double-clicking `index.html`. Framer's runtime (animations, smooth scroll, the Work/Blog CMS lists, client-side navigation) only runs over http. If you open the files directly, the pages show their server-rendered HTML and the links still go between local `.html` files, but nothing is interactive.

## Pages

| URL | File |
|---|---|
| `/` | `index.html` |
| `/contact`, `/work`, `/blog`, `/404` | `contact.html`, … |
| `/work/{braven,lumina,goldie,sophia,zolly,flora}` | `work/*.html` |
| `/blog/<slug>` (4 posts) | `blog/*.html` |

External links (Behance, LinkedIn, Resume on Google Drive, mailto) go to the live sites as before.

## What was changed from the live site

- All `framerusercontent.com` assets now point at the local `_assets/` folder.
- Internal links point at the local `.html` files.
- Framer's analytics script and its on-page editor bar are removed.
- A small inline script in each page's `<head>` lets Framer's runtime resolve local asset paths.

## Working on this site (read first)

- **Live site:** https://sharmaniya450-tech.github.io, published by GitHub Pages from the `main` branch of `sharmaniya450-tech/sharmaniya450-tech.github.io`. A push goes live in about a minute; browsers may keep showing the old version for up to 10 minutes (hard refresh: Cmd+Shift+R).
- **GitHub is the master copy.** Pull before you edit and push when you're done, so every computer and every helper works from the same version.
- **After changing any page script (`.mjs`), run `python3 bump_cache.py` before pushing.** It gives the scripts new file names so returning visitors get the update straight away instead of a saved old copy.
- **The About page was removed on purpose** (no `about.html`, and its route renamed to `/__about-removed` in `script_main`), so `/about` shows the 404 page. A Framer refresh brings it back unless it is deleted in Framer too.
- **Push as `sharmaniya450-tech`.** Pushes from another GitHub account (e.g. `chaitanyasagardesign-dev`) are rejected unless that account has been added under Settings → Collaborators.
- **Changes made here are not in Framer.** The "Curious about people" portrait on the home page was replaced here with a cropped (2:3), upscaled 1280×1920 version. Running the refresh below copies everything from Framer again and brings the old photo back, so either make the same change in Framer first or put it back after refreshing.
- **The refresh needs a computer.** `update_from_live.py` downloads from Framer's servers, so run it on a computer with Python 3, not from a restricted cloud environment.

## Refresh from the live site

After you republish in Framer:

```bash
rm -rf niya-website.bak && mv niya-website niya-website.bak
python3 niya-website.bak/update_from_live.py "$PWD/niya-website"
cp niya-website.bak/serve.py niya-website.bak/README.md niya-website/
```
