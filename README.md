# Niya Sharma — portfolio

Live at https://sharmaniya450-tech.github.io

- **Home page:** the hand-built "Narratives by Niya" landing page, in `index.html` plus `css/`, `js/` and `public/`. It's plain HTML/CSS/JS.
- **Everything else:** Works, Blog, Contact and the project and blog pages are an offline mirror of the Framer site https://exact-writers-550027.framer.app.

## Run locally

```bash
python3 serve.py 8000
```

Open http://localhost:8000. The server gives clean URLs like the live site (`/work`, `/work/braven`).

## Customisations on top of the Framer mirror

1. **Home page:** the Narratives by Niya landing page (animated N monogram, golden-ratio layout). `404.html` is a matching hand-built "page not found": the N with its middle stroke missing.
2. **Works page:**
   - "Start a Project" uses the landing page's crimson → oxblood → obsidian gradient and is centred under the project grid.
   - In the footer, "niya ®" sits bottom-left and "Back to top" is centred.
3. **Home links:** every Framer page sends links to `/` through a real page load, so they reach the landing page. Otherwise Framer would switch to its old home page in place.

4. **Header:** the first header item on every page reads "Home" (instead of the "niya ®" logo) and links to the landing page. The footer keeps "niya ®". The header link for the page you're on (Home, Works — including project pages — or Contact) has a solid 2px underline.

All four live in `apply_customisations.py`.

## Updating after you change the Framer site

```bash
python3 update_from_live.py "$PWD/../fresh"      # mirror exact-writers-550027.framer.app
python3 apply_customisations.py ../fresh .         # copy in the landing page, re-apply tweaks
```

Then copy `../fresh` over this folder, keeping `.git`, `README.md` and the scripts. Commit and push. The site updates within a minute.
