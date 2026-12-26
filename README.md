# brianpcoffey.com

One page that says who Brian Coffey is and leads to two more sites: [apps](https://apps.brianpcoffey.com) and [maps](https://gis.brianpcoffey.com). Plain files: no server code, no packages, no cookies, nothing loaded from elsewhere.

```bash
python3 build.py --serve
```

builds the site into `docs/` and shows it on http://localhost:8124. `docs/` is what goes online, through GitHub Pages. Never edit it by hand: the next build replaces it.

## Where things are

| What | Where |
|---|---|
| Texts, links, and the drawing of the map | `build.py` |
| Look and motion | `assets/site.css` |
| Light and dark, and drawings that follow the pointer | `assets/site.js`, `assets/theme.js` |
| Presses while a page or its look changes: they end the change and count | `pressThrough()` in `assets/theme.js` |
| App icons, small copies from the apps site | `assets/icons/`, listed in `ICONS` in `build.py` |
| The icon in browser tabs | `assets/icon.svg` and `favicon.ico` |
| The picture shown when someone shares the page, and the icon for a Home Screen | `assets/preview.png` and `touch-icon.png`, made by `swift tools/pictures.swift` |

Colors, springs and glass are the same as on the apps site.

## Old addresses

The GIS portfolio was on this domain until it moved to gis.brianpcoffey.com. `MOVED` in `build.py` lists its pages, and each gets a small page that goes on to the same path there, also without JavaScript. For anything else under the portfolio's folders, `404.html` and `assets/moved.js` do it. Keep them: other sites link to the old addresses.

GitHub Pages can't receive form posts, so programs that used the API need the new address.

## Before you change something

- The page about the site promises: no cookies, analytics, ads or forms, and nothing loaded from another company. `build.py` stops when a page loads something from elsewhere, a link leads nowhere, or a picture has no alt text.
- `YEAR` in `build.py` is the year of the copyright line.
- `docs/CNAME` holds the domain. GitHub Pages renews the certificate by itself, and *Enforce HTTPS* is on in the repository's settings.
