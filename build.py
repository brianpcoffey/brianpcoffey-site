#!/usr/bin/env python3
"""Makes brianpcoffey.com in docs/.

    python3 build.py            build
    python3 build.py --serve    build, then show it on http://localhost:8124

It needs nothing but the Python that comes with Xcode.
"""
import functools
import hashlib
import html
import http.server
import json
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
NAME = "Brian Coffey"
SITE = "https://brianpcoffey.com"
APPS = "https://apps.brianpcoffey.com"
GIS = "https://gis.brianpcoffey.com"
REPOSITORY = "https://github.com/brianpcoffey/brianpcoffey-site"
YEAR = 2026  # of the copyright line
esc = html.escape

# The apps on the first door. Their icons are small copies from the apps site. Add one here and in assets/icons/ when it's released:
# sips -Z 256 -m "/System/Library/ColorSync/Profiles/sRGB Profile.icc" icon.png --out small.png, then
# sips -s format avif -s formatOptions 60 small.png --out assets/icons/<name>.avif
ICONS = ["waterline", "halfmoon", "sandstep", "lilac", "cozymeadowfarms", "tallybird"]

# The GIS portfolio lived on this address until the end of 2026. Links to its pages go on to the same page there.
DEMOS = ["AddressStandardization", "BatchGeocoding", "CatRisk", "Change", "Clustering", "Fleet", "GeoStream", "Geometry", "HomeFinder",
         "Network", "Outage", "Overlay", "PlantOperationsDashboard", "Response", "ReverseGeocoding", "StateExplorer", "Terrain", "Viewshed"]
MOVED = (["Projects", "Projects/Index", "Accessibility", "Privacy", "Login", "Account/Profile", "scalar"]
         + [f"Projects/{demo}{page}" for demo in DEMOS for page in ("", "/Index", "/Details")])

SHAPES = {  # drawn for these sites, 24 × 24
    "back": '<path d="M15 4.5 7.5 12l7.5 7.5"/>',
    "out": '<path d="M7 17 17 7M8.500 7H17v8.500"/>',
    "auto": '<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 0 1 0 16Z" fill="currentColor"/>',
    "light": '<circle cx="12" cy="12" r="4"/><path d="M12 2.800v2M12 19.200v2M2.800 12h2M19.200 12h2M5.500 5.500l1.400 1.400M17.100 17.100l1.400 1.400M18.500 5.500l-1.400 1.400M6.900 17.100l-1.400 1.400"/>',
    "dark": '<path d="M19.500 14.200A8 8 0 0 1 9.800 4.500a8 8 0 1 0 9.700 9.700Z"/>',
}


def icon(name):
    return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true">{SHAPES[name]}</svg>'


MAP = """<div class="map" aria-hidden="true"><div class="stack">
<div class="layer land"><svg viewBox="0 0 400 400"><rect class="ground" width="400" height="400"/>
<path class="park" d="M0 0h168c10 44-18 72-52 88S26 122 0 164ZM400 218c-46-6-86 14-98 52s14 92-8 130h106Z"/>
<path class="line" d="M0 118c30-30 66-30 92-48S126 24 124 0M0 74c22-22 44-20 60-34S82 12 82 0M400 268c-34-2-54 14-56 42s8 56 0 90M400 318c-16 0-22 10-22 28s4 32 0 54"/>
<path class="water" d="M400 0v92c-52 4-74 40-122 52-62 16-98 2-140 44S88 300 74 330s-30 48-34 70H0v-48c30-20 38-58 52-94 18-46 34-92 92-116s96-10 138-38S338 34 336 0Z"/></svg></div>
<div class="layer streets"><svg viewBox="0 0 400 400"><rect class="sheet" width="400" height="400" rx="58"/>
<path class="lane" d="M26 96h348M26 176h348M26 330h348M70 26v348M156 26v348M328 26v348M112 176v154M286 176v154"/>
<path class="road" d="M26 252h348M242 26v348M26 356C120 300 190 210 374 60"/>
<path class="route" pathLength="1" d="M70 330V252h172V96h22"/></svg></div>
<div class="layer places"><svg viewBox="0 0 400 400"><rect class="sheet" x="1" y="1" width="398" height="398" rx="58"/>
<path class="zone" d="M58 214l74-30 62 40-10 82-78 24-58-44Z"/>
<circle class="dot" cx="110" cy="236" r="9"/><circle class="dot" cx="142" cy="272" r="9"/><circle class="dot" cx="98" cy="284" r="9"/><circle class="dot" cx="152" cy="226" r="9"/><circle class="dot" cx="296" cy="286" r="9"/><circle class="dot" cx="326" cy="236" r="9"/><circle class="dot" cx="106" cy="92" r="9"/></svg></div>
<div class="pin"><svg viewBox="0 0 54 70"><path class="body" d="M27 70C25 58 3 46 3 25a24 24 0 0 1 48 0c0 21-22 33-24 45Z"/><circle class="eye" cx="27" cy="25" r="9"/></svg></div>
</div></div>"""


def home():
    icons = "".join(f'<img src="assets/icons/{slug}.avif" alt="" width="256" height="256">' for slug in ICONS)
    person = {"@context": "https://schema.org", "@type": "Person", "name": NAME, "url": SITE + "/",
              "sameAs": ["https://github.com/brianpcoffey", "https://linkedin.com/in/brianpatrickcoffey"]}
    body = f"""<div class="large-title"><h1>{NAME}</h1><p>I make apps and maps.</p></div>
<ul class="doors">
<li><a class="door apps" href="{APPS}/"><h2>Apps</h2><p>For iPhone, iPad, Mac and Apple Watch.</p><span class="button">See the apps</span><div class="icons" aria-hidden="true">{icons}</div></a></li>
<li><a class="door maps" href="{GIS}/"><h2>Maps</h2><p>A GIS portfolio with {len(DEMOS)} live demos.</p><span class="button">Explore the maps</span>{MAP}</a></li>
</ul>
<section class="who" aria-labelledby="about"><h2 class="hidden" id="about">About</h2>
<p>I’m a software developer. I build apps for Apple devices, and map tools with C#, C++ and JavaScript.</p>
<ul class="links"><li><a href="https://github.com/brianpcoffey">GitHub{icon("out")}</a></li><li><a href="https://linkedin.com/in/brianpatrickcoffey">LinkedIn{icon("out")}</a></li></ul>
</section>"""
    page("", NAME, "I make apps for iPhone, iPad, Mac and Apple Watch, and maps for the web.", body,
         extra=f'<script type="application/ld+json">{json.dumps(person)}</script>')


def website():
    page("website", "About This Website", "What brianpcoffey.com stores, and how to get help with it.", f"""<article class="text">
<h1>About This Website</h1>
<p class="when">Last updated: December 25, 2026</p>
<p>This page is about brianpcoffey.com. <a href="{APPS}/website/">The apps’ site</a> and <a href="{GIS}/Privacy">the maps’ site</a> have pages of their own.</p>
<h2>What it collects</h2>
<p>Nothing. There are no cookies, analytics, ads or forms, and no page loads anything from another company.</p>
<p>The site is hosted by GitHub Pages. GitHub may record visitors’ IP addresses for security, as <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">its privacy statement</a> explains. I never see them.</p>
<h2>Light or dark</h2>
<p>If you pick one with the buttons at the top, your browser remembers it and never sends it anywhere. “Same as your device” clears it.</p>
<h2>Old addresses</h2>
<p>The GIS portfolio used to be here. Links to its pages take you to the same page at <a href="{GIS}/">gis.brianpcoffey.com</a>.</p>
<h2>Accessibility</h2>
<p>Everyone should be able to use this site. It’s built to work with a keyboard, a screen reader, larger text, more contrast and reduced motion, and it aims to meet level AA of the <a href="https://www.w3.org/TR/WCAG22/">Web Content Accessibility Guidelines 2.2</a>. If something doesn’t work for you, please <a href="{REPOSITORY}/issues">tell me on GitHub</a>. I treat it as a bug.</p>
<h2>Pictures and names</h2>
<p>The text and drawings here are © {NAME}. Apple Watch, iPad, iPhone and Mac are trademarks of Apple Inc., which isn’t affiliated with this site.</p>
</article>""")


# ---- Pages ----------------------------------------------------------------------------------------

def head(root, title, description, address, extra=""):
    return f"""<!DOCTYPE html>
<html lang="en" data-gis="{GIS}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' data:; style-src 'self'; script-src 'self'; base-uri 'none'; form-action 'none'">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#F3F4F6">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0B0C0E">
{f'<link rel="canonical" href="{address}">' if address else ''}
<link rel="icon" href="{root}favicon.ico?v={versions['favicon.ico']}" sizes="32x32"><link rel="icon" href="{root}assets/icon.svg?v={versions['icon.svg']}" type="image/svg+xml"><link rel="apple-touch-icon" href="{root}assets/touch-icon.png?v={versions['touch-icon.png']}">
<link rel="stylesheet" href="{root}assets/site.css?v={versions['site.css']}">
<script src="{root}assets/theme.js?v={versions['theme.js']}"></script>
{extra}
</head>"""


def write(path, text):
    target = OUT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(re.sub(r"\n\n+", "\n", text), "utf-8")


def page(path, title, description, body, extra="", file=None):
    root = "../" * len(Path(path).parts) if file is None else "/"
    address = f"{SITE}/{path + '/' if path else ''}"
    back = f'<a class="back glass" href="{root}" aria-label="{NAME}">{icon("back")}<span>{NAME}</span></a>' if path or file else ""
    options = "".join(
        f'<label title="{text}"><input type="radio" name="theme" value="{value}" autocomplete="off"{" checked" if value == "auto" else ""}>{icon(value)}<span class="hidden">{text}</span></label>'
        for value, text in (("auto", "Same as your device"), ("light", "Light"), ("dark", "Dark")))
    social = "" if file else f"""<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{address}">
<meta property="og:image" content="{SITE}/assets/preview.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{NAME}. Apps and maps."><meta name="twitter:card" content="summary_large_image">"""
    here = " aria-current=page" if path == "website" else ""
    write(file or f"{path}/index.html".lstrip("/"), f"""{head(root, title, description, "" if file else address, social + chr(10) + extra + chr(10) + f'<script src="{root}assets/site.js?v={versions["site.js"]}" defer></script>')}
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="bar">{back}<span class="bar-title" aria-hidden="true">{esc(title)}</span><div class="theme glass"><fieldset class="segmented"><legend class="hidden">Appearance</legend>{options}</fieldset></div></header>
<main id="main" tabindex="-1">
{body}
</main>
<footer><div class="line"><p>Copyright © {YEAR} {NAME}. All rights reserved.</p><nav aria-label="Footer"><a href="{APPS}/">Apps</a><a href="{GIS}/">Maps</a><a href="{root}website/"{here}>About This Website</a></nav></div></footer>
</body>
</html>
""")


def moved(path):
    """One small page per old address. It works without JavaScript, and search engines read it as a permanent move."""
    root, target = "../" * len(Path(path).parts), f"{GIS}/{path.removesuffix('/Index')}"
    write(f"{path}/index.html", f"""{head(root, "This page has moved", "This page has moved to " + target, target,
          f'<script src="{root}assets/moved.js?v={versions["moved.js"]}"></script><meta http-equiv="refresh" content="0; url={target}">')}
<body><main id="main"><article class="text lost"><h1>This page has moved</h1><p><a href="{target}">{target.removeprefix("https://")}</a></p></article></main></body>
</html>
""")


# ---- Checks ---------------------------------------------------------------------------------------

class Links(HTMLParser):
    """Collects the links, and what a screen reader would stumble over."""

    def __init__(self):
        super().__init__()
        self.links, self.ids, self.faults, self.headings, self.open = [], set(), [], [], []

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        if attributes.get("id") in self.ids and attributes.get("id"):
            self.faults.append(f"#{attributes['id']} twice")
        self.ids.add(attributes.get("id"))
        if tag == "img" and "alt" not in attributes:
            self.faults.append(f"a picture without alt text: {attributes.get('src')}")
        if tag in ("form", "iframe", "video", "audio", "embed", "object"):
            self.faults.append(f"<{tag}>: the page about this site says there are none")
        if re.fullmatch("h[1-6]", tag):
            level = int(tag[1])
            if level > (self.headings[-1] if self.headings else 0) + 1:
                self.faults.append(f"<{tag}> skips a level")
            self.headings.append(level)
        if tag in ("a", "button", "label", "legend", "h1", "h2", "h3"):
            self.open.append([tag, bool(attributes.get("aria-label")), attributes.get("href", "")])
        for key in ("href", "src"):
            if key in attributes and attributes.get("rel") != "canonical":
                self.links.append((tag, attributes[key]))

    def handle_data(self, text):
        if text.strip():
            for item in self.open:
                item[1] = True

    def handle_endtag(self, tag):
        if self.open and self.open[-1][0] == tag:
            _, name, link = self.open.pop()
            if not name:
                self.faults.append(f"<{tag}> {link} has no words")


def check():
    """Every link must lead somewhere, and no page may load anything from another server."""
    for file in sorted(OUT.rglob("*.html")):
        name, parser = file.relative_to(OUT), Links()
        parser.feed(file.read_text("utf-8"))
        yield from (f"{name}: {fault}" for fault in parser.faults)
        if parser.headings.count(1) != 1:
            yield f"{name} has {parser.headings.count(1)} <h1>, and needs one"
        for tag, link in parser.links:
            parts = urlsplit(link)
            if parts.scheme or parts.netloc:
                if tag != "a":
                    yield f"{name} loads {link}"
                continue
            if not parts.path:
                if parts.fragment not in parser.ids:
                    yield f"{name}: no #{parts.fragment}"
                continue
            target = OUT / parts.path.lstrip("/") if parts.path.startswith("/") else file.parent / parts.path
            if not (target / "index.html" if target.is_dir() else target).exists():
                yield f"{name}: {link} doesn't exist"


# ---- Build ----------------------------------------------------------------------------------------

if OUT.exists():
    shutil.rmtree(OUT)
shutil.copytree(ROOT / "assets", OUT / "assets", ignore=shutil.ignore_patterns(".*"))
versions = {file.name: hashlib.sha256(file.read_bytes()).hexdigest()[:8] for file in (OUT / "assets").iterdir() if file.is_file()}
shutil.move(OUT / "assets" / "favicon.ico", OUT / "favicon.ico")  # Where browsers and search engines look by themselves.

home()
website()
page("", "Page not found", "There’s no page at this address.", f"""<article class="text lost"><h1>Page not found</h1><p><a href="/">Back to {NAME}</a></p></article>""",
     extra=f'<script src="/assets/moved.js?v={versions["moved.js"]}"></script>', file="404.html")
for path in MOVED:
    moved(path)

write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
      + "".join(f"<url><loc>{SITE}/{path}</loc></url>" for path in ("", "website/")) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
write(".nojekyll", "")  # For GitHub Pages: serve the files as they are, under this domain.
write("CNAME", urlsplit(SITE).netloc + "\n")

problems = list(check())
for problem in problems:
    print("Problem:", problem)
print(f"{len(list(OUT.rglob('*.html')))} pages in {OUT}")
if problems:
    sys.exit(1)


class Handler(http.server.SimpleHTTPRequestHandler):
    """Like GitHub Pages: an unknown address shows 404.html."""

    def send_error(self, code, message=None, explain=None):
        if code != 404:
            return super().send_error(code, message, explain)
        body = (OUT / "404.html").read_bytes()
        self.send_response(404)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def log_message(self, *arguments):
        pass


if "--serve" in sys.argv:
    print("http://localhost:8124 (Control-C stops it)", flush=True)
    http.server.ThreadingHTTPServer(("127.0.0.1", 8124), functools.partial(Handler, directory=str(OUT))).serve_forever()
