#!/usr/bin/env python3
"""Builds the Showtime Suite website from site.json and icons.json.

    python3 build.py

Writes index.html and <app>/index.html. Screenshots are img/<app>-1.png,
img/<app>-2.png, ... in that order; their descriptions are the app's "shots"
in site.json. Downloads are not written into the pages: downloads.js reads the
releases of each app from GitHub in the browser, so a new release needs no new
build. Without an answer from GitHub the buttons open the release page.
"""

import glob
import html
import json
import os
import struct

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = json.load(open(os.path.join(ROOT, "site.json"), encoding="utf-8"))
ICONS = json.load(open(os.path.join(ROOT, "icons.json"), encoding="utf-8"))
APPS = {a["id"]: a for a in SITE["apps"]}
SYSTEMS = (("macos", "macOS"), ("windows", "Windows"), ("linux", "Linux"))


def E(text):
    return html.escape(text, quote=True)


def icon(name):
    """A symbol of the apps (ui_buttons.rs), drawn on a grid from -1 to 1."""
    return f'<svg class="i" viewBox="-1.1 -1.1 2.2 2.2" aria-hidden="true">{ICONS[name]}</svg>'


def block(name):
    return f'<span class="block">{icon(name)}</span>'


def own(app):
    """The app's colour and the ink on it, as in its theme.rs."""
    return f'--own: {app["color"]}; --on: {app["on"]}'


def picture(app, n, up, lazy=True):
    """The n-th screenshot (from 1) with its size and description."""
    name = f'img/{app["id"]}-{n}.png'
    with open(os.path.join(ROOT, name), "rb") as f:
        w, h = struct.unpack(">II", f.read(24)[16:24])
    alt = E(app["shots"][n - 1])
    load = ' loading="lazy"' if lazy else ""
    return f'<img src="{up}{name}" width="{w}" height="{h}" alt="{alt}"{load}>'


def check_shots(app):
    files = glob.glob(os.path.join(ROOT, "img", f'{app["id"]}-[0-9]*.png'))
    if len(files) != len(app["shots"]):
        raise SystemExit(f'{app["id"]}: {len(files)} pictures, {len(app["shots"])} descriptions')


def button(app, href, text, symbol, cls="", attrs=""):
    return (
        f'<a class="{("btn " + cls).strip()}" href="{href}"{attrs}>'
        f'{block(symbol)}<span class="word">{E(text)}</span></a>'
    )


def downloads(app):
    page = f'https://github.com/{app["releases"]}/{app.get("fallback", "releases/latest")}'

    def one(rule, label, cls="", attrs=""):
        rule = E(json.dumps(rule))
        return button(app, page, label, "Import", cls, f' data-rule="{rule}"{attrs}')

    main = "".join(
        one(app[key], name, "", f' data-os="{key}"') for key, name in SYSTEMS if app.get(key)
    )
    extra = ""
    if app.get("extra"):
        extra = (
            f'<p class="note">{E(app["extra_note"])}</p><div class="row">'
            + "".join(one(x, x["label"], "quiet") for x in app["extra"])
            + "</div>"
        )
    return (
        f'<div class="downloads" data-releases="{E(app["releases"])}">'
        f'<div class="row">{main}</div>'
        f'<p class="ver"><span role="status">The buttons open the release page.</span> '
        f'<a href="{page}">Releases on GitHub</a></p>{extra}</div>'
    )


def page(title, description, body, depth, app, here=None):
    up = "../" * depth
    nav = "".join(
        button(
            a,
            f'{up}{a["id"]}/index.html',
            a["name"],
            a["icon"],
            "quiet",
            f' style="{own(a)}"' + (' aria-current="page"' if a["id"] == here else ""),
        )
        for a in SITE["apps"]
    )
    home = ' aria-current="page"' if here is None else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(description)}">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#15181c">
<link rel="icon" href="{up}img/{app["id"]}.png">
<link rel="stylesheet" href="{up}style.css">
</head>
<body style="{own(app)}">
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
  <a class="brand" href="{up}index.html"{home}><img src="{up}img/showtime-suite.png" width="32" height="32" alt=""><span>Showtime Suite</span></a>
  <nav aria-label="Apps">{nav}</nav>
</div></header>
{body}
<footer><div class="wrap">
  <p>Showtime Suite: free tools for live shows. The files for Windows and Linux can come later than those for the Mac; the buttons always lead to the newest one there is for each system.</p>
  <p>NDI® is a registered trademark of Vizrt NDI AB. All other names belong to their owners.</p>
</div></footer>
<script src="{up}downloads.js" defer></script>
</body>
</html>
"""


def section(title, body, cls="", ident=""):
    ident = f' id="{ident}"' if ident else ""
    return f'<section class="{("wrap " + cls).strip()}"{ident}><h2>{E(title)}</h2>{body}</section>'


def tiles(features):
    return (
        '<div class="tiles">'
        + "".join(
            f'<div class="tile">{block(i)}<div><h3>{E(t)}</h3><p>{E(d)}</p></div></div>'
            for i, t, d in features
        )
        + "</div>"
    )


def index():
    s = SITE["suite"]
    rows = "".join(
        f'<li><a class="cue" href="{a["id"]}/index.html" style="{own(a)}">{block(a["icon"])}'
        f'<span class="text"><strong>{E(a["name"])}</strong><span>{E(a["tagline"])}</span></span>'
        f'<span class="peek" aria-hidden="true"><img src="img/{a["id"]}-1.png" alt="" loading="lazy"></span></a></li>'
        for a in SITE["apps"]
    )

    def mark(app_id):
        a = APPS[app_id]
        return f'<span class="mark" style="{own(a)}">{block(a["icon"])}<span class="word">{E(a["name"])}</span></span>'

    links = "".join(
        f'<li><span class="pair">{mark(a)}<span class="to">{icon("Right")}<span class="hidden">to</span></span>{mark(b)}</span>'
        f"<p>{E(text)}</p></li>"
        for a, b, text in s["links"]
    )
    install = "".join(f"<dt>{E(k)}</dt><dd>{E(v)}</dd>" for k, v in s["install"])
    body = f"""<main id="main">
<section class="wrap hero">
  <div>
    <h1>Showtime Suite</h1>
    <p class="lead">{E(s["tagline"])}</p>
    {downloads(s)}
  </div>
  <figure class="shot"><a href="img/{s["id"]}-1.png">{picture(s, 1, "", lazy=False)}</a></figure>
</section>
{section("The apps", f'<ul class="cues">{rows}</ul>')}
{section("How they work together", f'<ul class="links">{links}</ul>')}
{section("The launcher", f'<p class="intro">{E(s["launcher"])}</p>' + tiles(s["features"]))}
{section("Systems and first start", f'<dl class="facts">{install}</dl>', ident="install")}
</main>"""
    return page("Showtime Suite – tools for live shows", s["tagline"], body, 0, s)


def app_page(a):
    shots = "".join(
        f'<figure class="shot"><a href="../img/{a["id"]}-{n}.png">{picture(a, n, "../", lazy=n > 1)}</a>'
        f"<figcaption>{E(text)}</figcaption></figure>"
        for n, text in enumerate(a["shots"], 1)
    )
    names = [name for key, name in SYSTEMS if a.get(key)]
    systems = " and ".join([", ".join(names[:-1]), names[-1]])
    if not a.get("linux"):
        systems += ". There is no Linux version yet"
    needs = "".join(f"<li>{E(n)}</li>" for n in a["needs"])
    body = f"""<main id="main">
<section class="wrap hero app">
  <div class="title"><img src="../img/{a["id"]}.png" width="96" height="96" alt=""><h1>{E(a["name"])}</h1></div>
  <p class="lead">{E(a["intro"])}</p>
  {downloads(a)}
</section>
<section class="wrap gallery n{len(a["shots"])}" aria-label="Screenshots">{shots}</section>
{section("What it does", tiles(a["features"]))}
{section("What it needs", f'''<ul class="needs"><li>{systems}. <a href="../index.html#install">Versions and the first start</a>.</li>{needs}
<li>The easiest way to install it is <a href="../index.html">Showtime Suite</a>, which also keeps it up to date.</li></ul>''')}
</main>"""
    return page(f"{a['name']} – Showtime Suite", a["tagline"], body, 1, a, a["id"])


def main():
    for app in [SITE["suite"], *SITE["apps"]]:
        check_shots(app)
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(index())
    for a in SITE["apps"]:
        os.makedirs(os.path.join(ROOT, a["id"]), exist_ok=True)
        with open(os.path.join(ROOT, a["id"], "index.html"), "w", encoding="utf-8") as f:
            f.write(app_page(a))
    print("built", 1 + len(SITE["apps"]), "pages")


if __name__ == "__main__":
    main()
