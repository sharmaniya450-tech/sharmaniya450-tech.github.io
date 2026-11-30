#!/usr/bin/env python3
"""Re-apply this site's customisations on top of a fresh Framer mirror.

    python3 update_from_live.py "$PWD/fresh"         # mirror https://exact-writers-550027.framer.app
    python3 apply_customisations.py fresh .          # landing page + Works tweaks + home links

Customisations:
  1. index.html is the hand-built "Narratives by Niya" landing page (index.html, css/, js/, public/
     from SOURCE) instead of Framer's home page; 404.html is the matching hand-built "page not found".
  2. Works page: "Start a Project" uses the landing page's crimson gradient and is centred under the
     project grid; footer "niya" sits bottom-left with "Back to top" centred.
  3. Every Framer page: links to "/" do a real page load, so they reach the landing page instead of
     Framer switching to its own home in place.
  4. Niya's name, email and n® tab icon instead of the template's; every link opens in the same tab;
     the header logo "niya ®" reads "Home", sized like the other header links.
     (needs _assets/images/niya-favicon-black.png and niya-favicon-white.png in the site folder)
"""
import os, shutil, sys

WORKS_CSS = '<style id="niya-works-overrides">\n/* ---- Works page tweaks (layered over the Framer export) ---------------------------------- */\n\n/* "Start a Project": the landing page\'s background (crimson → oxblood → obsidian),\n   centred under the project grid */\n.framer-1j7yz38 { position: relative; min-height: 38px; }\n.framer-1j7yz38 .framer-7nll4z-container {\n  position: absolute !important;\n  left: 50%;\n  top: 50%;\n  transform: translate(-50%, -50%);\n  z-index: 1;\n}\n.framer-1l7i6r3, .framer-1l7i6r3 .framer-xg0jle {\n  background-image: linear-gradient(180deg, #5A080D 0%, #1A0204 62%, #080808 100%) !important;\n}\n.framer-1l7i6r3 .framer-text { color: #F5F0EB !important; }\n\n/* Footer: "niya ®" in the bottom-left corner; "Back to top" moves to the bottom centre\n   (desktop + tablet layouts; the phone layout stacks and is left as designed) */\n.framer-1aqeehi:not(.framer-v-17un3n4) .framer-uax2wp {   /* same height as Framer placed it, moved to the left edge */\n  left: 0 !important;\n  right: auto !important;\n  transform: translateY(-50%) !important;   /* Framer centres it with translate(-50%, -50%) */\n}\n.framer-1aqeehi:not(.framer-v-17un3n4) .framer-18xnluq { justify-content: center !important; }   /* Back to top: centred, still in flow */\n\n/* Left "About me" column scrolls on its own: show a slim, always-visible scrollbar so that reads.\n   (scrollbar-width must not be "none"/"thin" or Chrome ignores the ::-webkit-scrollbar styling) */\nsection.framer-m9zj5a[data-framer-name="Left"] { scrollbar-width: auto !important; scrollbar-color: auto !important; }\nsection.framer-m9zj5a[data-framer-name="Left"]::-webkit-scrollbar { width: 6px !important; height: 0 !important; }\nsection.framer-m9zj5a[data-framer-name="Left"]::-webkit-scrollbar-track { background: rgba(18, 18, 18, .06); border-radius: 3px; }\n@media (min-width: 1200px) {\n  /* Desktop: the inner content block does the scrolling instead of the column, so the bar can sit\n     right beside the text. The column\'s own box is untouched, so the Works grid doesn\'t move:\n     the content block gives up 28px on its right and its right padding drops by the same 28px,\n     which keeps the text exactly as wide as before and leaves the bar 12px from it. */\n  section.framer-m9zj5a[data-framer-name="Left"] { overflow: hidden !important; }\n  section.framer-m9zj5a[data-framer-name="Left"] > .framer-74adsv {\n    height: 100%;\n    overflow-y: auto;\n    width: calc(100% - 28px) !important;\n    align-self: flex-start;\n    justify-content: flex-start !important;   /* Framer centres the children; capped height would push the top out of reach */\n    margin-right: 28px;\n    padding-right: 12px !important;\n    scrollbar-width: auto;\n    scrollbar-color: auto;\n  }\n  section.framer-m9zj5a[data-framer-name="Left"] > .framer-74adsv > * { flex-shrink: 0; }\n  section.framer-m9zj5a[data-framer-name="Left"] > .framer-74adsv::-webkit-scrollbar { width: 6px; }\n  /* the track starts level with "About me." (below the client-logo carousel) */\n  section.framer-m9zj5a[data-framer-name="Left"] > .framer-74adsv::-webkit-scrollbar-track { background: rgba(18, 18, 18, .06); border-radius: 3px; margin-top: 231px; margin-bottom: 24px; }\n  section.framer-m9zj5a[data-framer-name="Left"] > .framer-74adsv::-webkit-scrollbar-thumb { background: rgba(18, 18, 18, .34); border-radius: 3px; }\n  section.framer-m9zj5a[data-framer-name="Left"] > .framer-74adsv::-webkit-scrollbar-thumb:hover { background: rgba(18, 18, 18, .55); }\n  /* the client-logo carousel stays put; only the part beside the scrollbar (About me onward) scrolls.\n     White shadows above and below it hide the text scrolling underneath, down to where the track starts. */\n  section.framer-m9zj5a[data-framer-name="Left"] > .framer-74adsv > [data-framer-name="Clients"] {\n    position: sticky !important;\n    top: 0;   /* sticky offsets start inside the scroller 64px top padding */\n    z-index: 2;\n    background: #FFFFFF;\n    box-shadow: 0 -67px 0 0 #FFFFFF, 0 60px 0 0 #FFFFFF;\n  }\n}\nsection.framer-m9zj5a[data-framer-name="Left"]::-webkit-scrollbar-thumb { background: rgba(18, 18, 18, .34) !important; border-radius: 3px; }\nsection.framer-m9zj5a[data-framer-name="Left"]::-webkit-scrollbar-thumb:hover { background: rgba(18, 18, 18, .55) !important; }\n</style>\n'
HOME_LINK_JS = '<script id="niya-home-link">\n/* The home page is the hand-built "Narratives by Niya" landing page, not a Framer page.\n   Framer would otherwise switch to its own home in place, so links to "/" do a real load. */\n(function () {\n  function isHome(href) {\n    try { var u = new URL(href, location.href); return u.origin === location.origin && /^\\/(index(\\.html)?)?$/.test(u.pathname); }\n    catch (e) { return false; }\n  }\n  document.addEventListener("click", function (e) {\n    var a = e.target.closest && e.target.closest("a[href]");\n    if (!a || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || a.target === "_blank") return;\n    if (isHome(a.href)) { e.preventDefault(); e.stopImmediatePropagation(); location.assign(a.href); }\n  }, true);\n  addEventListener("popstate", function () { if (isHome(location.href)) location.reload(); });\n})();\n</script>\n'


# 4. Niya's details instead of the Framer template's (titles, descriptions, email, tab icon),
#    and every link opens in the same tab — same as the earlier fixes on the previous site
TEXT_FIXES = [
    ("Taylor — Thoughtful Digital Design &amp; Creative Experiences", "Niya Sharma Portfolio"),
    ("Taylor — Thoughtful Digital Design & Creative Experiences", "Niya Sharma Portfolio"),
    (" - Taylor", " - Niya Sharma Portfolio"),
    ("Taylor is a multidisciplinary designer", "Niya Sharma is a multidisciplinary designer"),
    ("Taylor ®", "niya ®"),
    ("hello@kimadavidson.com", "sharmaniya450@gmail.com"),
    ("openInNewTab:!0", "openInNewTab:!1"),
    ("placeholder:`taylor`", "placeholder:`Niya`"),                    # contact form placeholders
    ("placeholder:`barbara`", "placeholder:`Sharma`"),
    ("placeholder:`taylor@gmail.com`", "placeholder:`sharmaniya450@gmail.com`"),
    ('placeholder="taylor"', 'placeholder="Niya"'),
    ('placeholder="barbara"', 'placeholder="Sharma"'),
    ('placeholder="taylor@gmail.com"', 'placeholder="sharmaniya450@gmail.com"'),
    ("href:`https://www.behance.net/`", "href:`https://www.behance.net/c9276ac3`"),   # placeholder socials in the menu → Niya's
    ("href:`https://www.linkedin.com/`", "href:`https://www.linkedin.com/in/niya-sharma-326697139/`"),
    ('"data-styles-preset":`DzRUycpY7`,children:`niya ®`', '"data-styles-preset":`DzRUycpY7`,children:`Home`'),   # header logo → Home
    ("_assets/assets/HY9RFrO8Ge48685IeHZvaMJUVG8.png", "_assets/images/niya-favicon-black.png"),   # favicon Framer sets on page change
    ("_assets/assets/O85MjnkhMQXd7ZLBRLasJAIKxhg.png", "_assets/images/niya-favicon-white.png"),
]
ICON_FIXES = [
    ("_assets/images/HY9RFrO8Ge48685IeHZvaMJUVG8.png", "_assets/images/niya-favicon-black.png"),
    ("_assets/images/O85MjnkhMQXd7ZLBRLasJAIKxhg.png", "_assets/images/niya-favicon-white.png"),
]
import re as _re
HEADER_HOME_CSS = r"""<style id="niya-header-home">
/* header: "Home" in place of the niya logo, same size and weight as Works / Resume / Contact */
[data-framer-name="Logo"] .framer-text { font-size: 16px !important; font-weight: 600 !important; letter-spacing: -0.03em !important; line-height: 1.2 !important; }
/* see-through header variants get a solid white bar so the page doesn't clash with the links when scrolling under them.
   ("... Fill" variants already have their own background.) "Mobile - White" sits on the all-white Works page, so it
   switches to black text on that bar. */
[data-framer-name$=" - Black"]:has(> [data-framer-name="Menu"]),
[data-framer-name="Mobile - White"]:has(> [data-framer-name="Menu"]) { background-color: #FFFFFF !important; }
[data-framer-name="Mobile - White"]:has(> [data-framer-name="Menu"]) .framer-text { color: #000000 !important; --framer-text-color: #000000 !important; }
/* phone menu (open): no duplicate "Close" in the middle (it's the Resume link relabelled), no Blog, no X (Twitter) */
[data-framer-name^="Mobile Open"] .framer-jl7n5c-container,
[data-framer-name="Mobile Menu"] .framer-605ga8-container,
[data-framer-name="Mobile Menu"] .framer-605ga8-container + [data-framer-name="Line"],
[data-framer-name="Mobile Menu"] [data-framer-name="X (Twitter)"] { display: none !important; }
/* footer "Back to top": only its own label is clickable, and it sits above the "niya" mark and the link
   column that overlap its row on tablet and phone layouts */
.framer-18xnluq { position: relative; z-index: 3; pointer-events: none; }
.framer-18xnluq > * { width: fit-content !important; max-width: 100%; pointer-events: auto; }
.framer-18xnluq a { width: fit-content !important; }
.framer-uax2wp, .framer-1aqeehi [data-framer-name^="Links"] { pointer-events: none !important; }   /* their empty boxes overlap it */
.framer-1aqeehi [data-framer-name^="Links"] a { pointer-events: auto !important; }
.framer-1aqeehi.framer-v-17un3n4 .framer-18xnluq { justify-content: flex-start !important; align-items: flex-start !important; }   /* phone: left, clear of the centred "niya" mark */
.framer-1aqeehi.framer-v-17un3n4 .framer-18xnluq > * { margin-right: auto !important; margin-left: 0 !important; }
/* the page you're on: a solid 2px line under its header link. Drawn as its own element (not text-decoration)
   so every browser shows it. Framer flags the current link; the script below also marks Works on project pages
   and keeps the mark right after Framer's in-page navigation. */
[data-framer-name="Menu"] a[data-framer-page-link-current="true"] p.framer-text,
[data-framer-name="Menu"] a.niya-current p.framer-text { position: relative !important; overflow: visible !important; }
[data-framer-name="Menu"] a[data-framer-page-link-current="true"] p.framer-text::after,
[data-framer-name="Menu"] a.niya-current p.framer-text::after {
  content: ""; position: absolute; left: 0; right: 0; bottom: -6px; height: 2px; background: currentColor; pointer-events: none;
}
</style>
<script id="niya-header-current">
(function () {
  function section(path) {
    path = path.replace(/\.html$/, "").replace(/\/+$/, "");
    if (/(^|\/)work(\/|$)/.test(path)) return "/work";
    if (/(^|\/)contact$/.test(path)) return "/contact";
    return null;
  }
  var queued = false;
  function mark() {
    queued = false;
    var cur = section(location.pathname);
    document.querySelectorAll('[data-framer-name="Menu"] a[href]').forEach(function (a) {
      var on = false;
      try { var u = new URL(a.getAttribute("href"), location.href); on = !!cur && u.origin === location.origin && section(u.pathname) === cur && !/\/work\/./.test(u.pathname); } catch (e) {}
      if (a.classList.contains("niya-current") !== on) a.classList.toggle("niya-current", on);
    });
  }
  function queue() { if (!queued) { queued = true; requestAnimationFrame(mark); } }
  new MutationObserver(queue).observe(document.documentElement, { subtree: true, childList: true, attributes: true, attributeFilter: ["class", "href"] });
  addEventListener("popstate", queue);
  queue();
})();
</script>
"""
# The contact form: Framer's own form backend doesn't serve this copy, so messages go to Niya's inbox through
# FormSubmit (formsubmit.co). The first message ever sent triggers a one-time "Activate form" email to her.
FORM_JS = r"""<script id="niya-contact-form">
(function () {
  var TO = "https://formsubmit.co/ajax/sharmaniya450@gmail.com";
  var FIELDS = ["First Name", "Last Name", "Email", "Message"];
  function label(form, text) {
    var p = form.querySelector('button[type="submit"] p.framer-text');
    if (!p) return;
    if (!p.dataset.niyaLabel) p.dataset.niyaLabel = p.textContent;
    p.textContent = text || p.dataset.niyaLabel;
  }
  function field(form, name) { return form.querySelector('[name="' + name + '"]'); }
  async function send(form) {
    if (form.dataset.niyaSending) return;
    var email = field(form, "Email"), msg = field(form, "Message");
    if (email && !email.value.trim()) { email.focus(); return; }
    if (email && !email.checkValidity()) { email.reportValidity(); return; }
    if (msg && !msg.value.trim()) { msg.focus(); return; }
    var data = {};
    FIELDS.forEach(function (n) { var el = field(form, n); if (el) data[n] = el.value.trim(); });
    var who = [data["First Name"], data["Last Name"]].filter(Boolean).join(" ") || data["Email"];
    data._subject = "New message from your portfolio: " + who;
    data._replyto = data["Email"];
    data._template = "table";
    data._captcha = "false";
    data._honey = "";
    form.dataset.niyaSending = "1";
    label(form, "SENDING…");
    try {
      var r = await fetch(TO, { method: "POST", headers: { "Content-Type": "application/json", "Accept": "application/json" }, body: JSON.stringify(data) });
      var j = await r.json().catch(function () { return {}; });
      if (!r.ok || String(j.success) !== "true") throw new Error(j.message || "send failed");
      form.reset();
      FIELDS.forEach(function (n) {   // native setter: Framer wraps the inputs' value property
        var el = field(form, n); if (!el) return;
        var proto = el instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
        Object.getOwnPropertyDescriptor(proto, "value").set.call(el, "");
        el.dispatchEvent(new Event("input", { bubbles: true }));
      });
      label(form, "SENT ✓");
    } catch (e) {
      console.error("contact form:", e);
      label(form, "COULDN'T SEND, TRY AGAIN");
    }
    delete form.dataset.niyaSending;
    setTimeout(function () { label(form); }, 5000);
  }
  // "Back to top": Framer only scrolls the window, but the Works page scrolls inside its columns too
  addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a, [data-highlight]");
    if (!a || !/^\s*back to top/i.test(a.textContent || "")) return;
    e.preventDefault(); e.stopImmediatePropagation();
    var smooth = { top: 0, behavior: "smooth" };
    window.scrollTo(smooth);
    document.querySelectorAll("*").forEach(function (el) {
      if (el.scrollTop > 0 && /(auto|scroll)/.test(getComputedStyle(el).overflowY)) el.scrollTo(smooth);
    });
  }, true);
  // capture phase: runs before Framer's own handlers, which would post to Framer's backend
  addEventListener("submit", function (e) {
    var form = e.target;
    if (!form.matches || !form.matches("form[data-framer-form]")) return;
    e.preventDefault(); e.stopImmediatePropagation();
    send(form);
  }, true);
  addEventListener("keydown", function (e) {
    var t = e.target;
    if (e.key !== "Enter" || !t.closest || t instanceof HTMLTextAreaElement) return;
    var form = t.closest("form[data-framer-form]");
    if (!form) return;
    e.preventDefault(); e.stopImmediatePropagation();
    send(form);
  }, true);
})();
</script>
"""
def brand_fixes(site):
    n = 0
    for root, _, files in os.walk(site):
        if "/.git" in root:
            continue
        for f in files:
            if not f.endswith((".html", ".mjs", ".json")):
                continue
            path = os.path.join(root, f)
            s = open(path, encoding="utf-8").read()
            t = s
            for a, b in TEXT_FIXES:
                t = t.replace(a, b)
            if f.endswith(".html"):
                for a, b in ICON_FIXES:
                    t = t.replace(a, b)
                t = _re.sub(r'\s+target="_blank"', "", t)          # same tab for every link
                # header logo "niya ®" → "Home", sized like the other header links
                t = _re.sub(r'(data-styles-preset="DzRUycpY7"[^>]*>)niya ®(</a>)', r"\1Home\2", t)
                t = _re.sub(r'<style id="niya-header-home">.*?</style>\n(<script id="niya-header-current">.*?</script>\n)?', lambda m: HEADER_HOME_CSS, t, flags=_re.S)   # refresh an older copy
                t = _re.sub(r'<style id="niya-header-works">.*?</style>\n', "", t, flags=_re.S)   # superseded by the script
                t = _re.sub(r'<script id="niya-contact-form">.*?</script>\n', "", t, flags=_re.S)
                if os.path.basename(path) not in ("index.html", "404.html"):
                    t = t.replace("</head>", FORM_JS + "</head>", 1)
                if 'id="niya-header-home"' not in t and os.path.basename(path) not in ("index.html", "404.html"):
                    t = t.replace("</head>", HEADER_HOME_CSS + "</head>", 1)
            if t != s:
                open(path, "w", encoding="utf-8").write(t)
                n += 1
    print(f"brand fixes applied to {n} files")

def main(site, source):
    site, source = os.path.abspath(site), os.path.abspath(source)
    # 1. landing page
    if site != source:
        shutil.copyfile(os.path.join(source, "index.html"), os.path.join(site, "index.html"))
        shutil.copyfile(os.path.join(source, "404.html"), os.path.join(site, "404.html"))   # custom 404 too
        for d in ("css", "js", "public"):
            shutil.rmtree(os.path.join(site, d), ignore_errors=True)
            shutil.copytree(os.path.join(source, d), os.path.join(site, d))
    # 2 + 3. Framer pages
    n = 0
    for root, _, files in os.walk(site):
        if "_assets" in root or "/.git" in root:
            continue
        for f in files:
            if not f.endswith(".html"):
                continue
            path = os.path.join(root, f)
            if os.path.relpath(path, site) in ("index.html", "404.html"):   # hand-built pages, not Framer
                continue
            h = open(path, encoding="utf-8").read()
            if 'id="niya-home-link"' not in h:
                h = h.replace("<head>", "<head>" + HOME_LINK_JS, 1)
            if os.path.relpath(path, site) == "work.html":
                h = _re.sub(r'<style id="niya-works-overrides">.*?</style>\n', "", h, flags=_re.S)   # refresh an older copy
                h = h.replace("</head>", WORKS_CSS + "</head>", 1)
            open(path, "w", encoding="utf-8").write(h)
            n += 1
    print(f"landing page installed, {n} Framer pages patched")
    brand_fixes(site)

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: apply_customisations.py <site_folder> <landing_source_folder>")
    main(sys.argv[1], sys.argv[2])
