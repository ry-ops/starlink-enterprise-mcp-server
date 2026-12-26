#!/usr/bin/env python3
"""Build this project's GitHub Pages site into a folder (_site by default).

    python site/build.py [folder]     build the site
    python site/build.py --og         redraw site/og.png (needs rsvg-convert)

content.py holds this project's words and art; everything here is the same in each ry-ops project
that uses this builder. The FAQ answers and setup steps must appear word for word in the project's
own docs, and the numbers come from its code, so the build fails rather than drift from either.
The bar every ry-ops site has to clear: https://github.com/ry-ops/k3s-mcp-server/blob/main/site/PLAYBOOK.md
"""

from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))

import content as C  # noqa: E402, N812
from kit import HERE, ROOT, blocks, inline, plain, read  # noqa: E402

OWNER, REPO_NAME = C.SLUG.split("/")
BASE = f"/{REPO_NAME}/"
SITE = f"https://{OWNER}.github.io{BASE}"
REPO = f"https://github.com/{C.SLUG}"
BLOB = f"{REPO}/blob/main/"
BRAND, BRAND_URL = "ry-ops", "https://ry-ops.dev"
ORG = SITE + "#ry-ops"
MARK_D = re.search(r' d="([^"]+)"', (HERE / "ry-ops.svg").read_text()).group(1)
STAR = (
    '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 3.2l2.7 5.6 6.1.8-4.5 '
    '4.2 1.1 6.1L12 17l-5.4 2.9 1.1-6.1L3.2 9.6l6.1-.8z"/></svg>'
)
SUN = (
    '<svg class="sun ico" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5"/>'
    '<path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8'
    'M17.3 6.7l1.8-1.8"/></svg>'
)
MOON = (
    '<svg class="moon ico" viewBox="0 0 24 24" aria-hidden="true">'
    '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg>'
)
KINDS = {"read": "read-only", "write": "can change things", "destructive": "destructive"}
KIND_SHORT = {"read": "read-only", "write": "write", "destructive": "destructive"}


def esc(s: str) -> str:
    return html.escape(s)


def md(s: str) -> str:
    return inline(s, BLOB)


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip()


def modified() -> str:
    """The last commit's date, so rebuilding a commit gives the same bytes."""
    try:
        cmd = ["git", "-C", str(ROOT), "log", "-1", "--format=%cs"]
        out = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout.strip()
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", out):
            return out
    except (OSError, subprocess.CalledProcessError):
        pass
    return date.today().isoformat()


def check_quotes() -> None:
    """Every FAQ answer and setup block is in the project's docs, word for word."""
    docs = norm("\n".join(read(f) for f in C.SOURCES)).lower()
    quoted = [a for _, a in C.FAQ] + [b for _, body in C.STEPS for b in body]
    for q in quoted:
        assert norm(q).lower() in docs, f"not in {', '.join(C.SOURCES)}: {q[:90]!r}"


def mark(label: str = "") -> str:
    a = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return (
        f'<svg class="mark" viewBox="0 0 163.493 180.469" {a} focusable="false">'
        f'<path fill="currentColor" d="{MARK_D}"/></svg>'
    )


# --- Page shell ------------------------------------------------------------------------------------


def head(title: str, desc: str, path: str, graph: list[dict], robots: str = "") -> str:
    up = "../" * path.count("/")
    url = SITE + path
    css = (HERE / "style.css").read_text() + (HERE / "art.css").read_text()
    css = css.replace("url(fonts/", f"url({up}fonts/")
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    ld = ld.replace("</", "<\\/")
    robots = robots or "index, follow, max-image-preview:large, max-snippet:-1"
    alt = esc(f"{C.NAME} by ry-ops: {C.TAGLINE}")
    ti, de = esc(title), esc(desc)
    js = (
        'try{var t=localStorage.getItem("theme");if(t)document.documentElement.dataset.theme=t;'
        'if(localStorage.getItem("motion")==="off")document.documentElement.classList.add("still")}'
        'catch(e){}document.documentElement.classList.add("js")'
    )
    tools = (
        f'<link rel="alternate" type="application/json" title="Every tool, as JSON" href="{up}tools.json">\n'
        if C.TOOLS
        else ""
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{ti}</title>
<meta name="description" content="{de}">
<link rel="canonical" href="{url}">
<meta name="robots" content="{robots}">
<meta name="author" content="{BRAND}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#f2f0e9">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#181715">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(C.NAME)} by {BRAND}">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{ti}">
<meta property="og:description" content="{de}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}og.png">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta property="article:author" content="{BRAND_URL}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{ti}">
<meta name="twitter:description" content="{de}">
<meta name="twitter:image" content="{SITE}og.png">
<meta name="twitter:image:alt" content="{alt}">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{up}ry-ops.png">
<link rel="author" href="{BRAND_URL}">
<link rel="alternate" type="text/plain" title="llms.txt" href="{up}llms.txt">
{tools}<link rel="preload" href="{up}fonts/schibsted-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<script>{js}</script>
<script type="application/ld+json">{ld}</script>
<style>{css}</style>
<script src="{up}site.js" defer></script>
</head>"""


def header(path: str) -> str:
    up = "../" * path.count("/")
    links = [("#ask", C.NAV_ASK, True), ("#how", "How it works", True), ("#safety", C.NAV_SAFETY, False)]
    if C.TOOLS:
        links.append(("tools/", "Tools", False))
    links += [("#setup", "Set up", False), ("#faq", "FAQ", True)]
    items = ""
    for href, label, opt in links:
        cur = ""
        if path:
            href, cur = ("./", ' aria-current="page"') if href == "tools/" else (up + href, "")
        items += f'<li{" class=opt" if opt else ""}><a href="{href}"{cur}>{label}</a></li>'
    return f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap">
<a class="by" href="{BRAND_URL}" title="ry-ops.dev">{mark("ry-ops")}</a>
<span class="sep" aria-hidden="true">/</span>
<a class="brand" href="{up or "./"}">{esc(C.NAME)}</a>
<nav aria-label="Main"><ul>{items}</ul></nav>
<a class="star" href="{REPO}" title="Star {esc(C.NAME)} on GitHub">{STAR}<span class="w">Star</span><span class="n" data-stars="{C.SLUG}"></span></a>
<button class="toggle" type="button" aria-label="Dark theme" aria-pressed="false">{SUN}{MOON}</button>
</div></header>"""


def share(url: str, text: str) -> str:
    """Plain share links: no third-party scripts, and nothing loads until someone clicks."""
    u, x = quote(url, safe=""), quote(text, safe="")
    links = [
        ("X", f"https://x.com/intent/tweet?text={x}&url={u}"),
        ("LinkedIn", f"https://www.linkedin.com/sharing/share-offsite/?url={u}"),
        ("Bluesky", f"https://bsky.app/intent/compose?text={x}%20{u}"),
        ("Hacker News", f"https://news.ycombinator.com/submitlink?u={u}&t={x}"),
        ("Reddit", f"https://www.reddit.com/submit?url={u}&title={x}"),
    ]
    a = "".join(
        f'<a href="{esc(h)}" target="_blank" rel="noopener noreferrer">{n}'
        '<span class="sr"> (opens in a new tab)</span></a>'
        for n, h in links
    )
    return (
        f'<aside class="share" aria-label="Share this page"><span class="lbl">Share</span>{a}'
        f'<button class="copylink" type="button" data-url="{url}">Copy link</button>'
        f'<button class="native" type="button" data-url="{url}">Share…</button>'
        f'<a class="star" href="{REPO}">{STAR}Star on GitHub<span class="n" data-stars="{C.SLUG}"></span></a></aside>'
    )


def footer(path: str, title: str) -> str:
    up = "../" * path.count("/")
    machine = [("llms.txt", up + "llms.txt"), ("llms-full.txt", up + "llms-full.txt")]
    if C.TOOLS:
        machine = [("Every tool", "./" if path else "tools/"), *machine, ("tools.json", up + "tools.json")]
    machine.append(("sitemap.xml", up + "sitemap.xml"))

    def col(name: str, links: list[tuple[str, str]]) -> str:
        lis = "".join(
            f'<li><a href="{h if h.startswith(("http", ".", "tools", "llms", "sitemap")) else BLOB + h}">{esc(n)}</a></li>'
            for n, h in links
        )
        return f"<div><h2>{name}</h2><ul>{lis}</ul></div>"

    project = [("Source on GitHub", REPO), ("Issues", REPO + "/issues"), *C.PROJECT_LINKS]
    ver = f" You're looking at version {C.VERSION}." if C.VERSION else ""
    return f"""<footer><div class="wrap">
{share(SITE + path, title)}
<div class="cols">
<div class="me">
<a class="by big" href="{BRAND_URL}">{mark()}<span>ry-ops</span></a>
<p>Hi, I'm Ryan, and ry-ops is the name I make things under. {C.ABOUT} You'll find more of my work at <a href="{BRAND_URL}">ry-ops.dev</a>.</p>
<p>This page rebuilds itself every time I make a change, so it always matches the latest version.{ver} It's free for anyone to use under the MIT license.</p>
</div>
{col("Docs", C.DOC_LINKS)}
{col("Project", project)}
{col("For machines", machine)}
</div>
<p class="legal"><a href="{BRAND_URL}">ry-ops.dev</a> · {md(C.LEGAL)}</p>
</div></footer>
</body>
</html>
"""


# --- Structured data -------------------------------------------------------------------------------


def nodes(desc: str) -> list[dict]:
    logo = {"@type": "ImageObject", "url": SITE + "ry-ops.png", "width": 512, "height": 512}
    return [
        {
            "@type": "WebSite",
            "@id": SITE + "#website",
            "url": SITE,
            "name": C.NAME,
            "description": desc,
            "inLanguage": "en",
            "publisher": {"@id": ORG},
        },
        {
            "@type": "Organization",
            "@id": ORG,
            "name": BRAND,
            "url": BRAND_URL,
            "logo": logo,
            "sameAs": ["https://github.com/ry-ops"],
        },
    ]


def crumbs(*items: tuple[str, str]) -> dict:
    els = [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(items, 1)]
    return {"@type": "BreadcrumbList", "itemListElement": els}


def landing_graph() -> list[dict]:
    me, lic = {"@id": ORG}, "https://opensource.org/licenses/MIT"
    app = {
        "@type": "SoftwareApplication",
        "@id": SITE + "#app",
        "name": C.NAME,
        "description": plain(C.LEDE),
        "url": SITE,
        "applicationCategory": "DeveloperApplication",
        "operatingSystem": C.OS,
        "softwareRequirements": C.REQUIRES,
        "license": lic,
        "isAccessibleForFree": True,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "installUrl": SITE + "#setup",
        "image": SITE + "og.png",
        "sameAs": [REPO],
        "author": me,
        "publisher": me,
        "featureList": [f"{n}: {plain(x)}" for n, x in C.CARDS],
        "keywords": C.KEYWORDS,
    }
    source = {
        "@type": "SoftwareSourceCode",
        "@id": SITE + "#source",
        "name": C.NAME,
        "codeRepository": REPO,
        "programmingLanguage": C.LANGUAGE,
        "license": lic,
        "targetProduct": {"@id": SITE + "#app"},
        "author": me,
    }
    if C.BASED_ON:
        source["isBasedOn"] = C.BASED_ON
    if C.VERSION:
        app["softwareVersion"] = source["version"] = C.VERSION
    page = {
        "@type": "WebPage",
        "@id": SITE + "#webpage",
        "url": SITE,
        "name": C.TITLE,
        "description": C.DESC,
        "inLanguage": "en",
        "isPartOf": {"@id": SITE + "#website"},
        "mainEntity": {"@id": SITE + "#app"},
        "author": me,
        "publisher": me,
        "dateModified": modified(),
        "primaryImageOfPage": {"@type": "ImageObject", "url": SITE + "og.png", "width": 1200, "height": 630},
        "speakable": {"@type": "SpeakableSpecification", "cssSelector": ["#top-h", ".hero .lede", ".faq p"]},
        "breadcrumb": crumbs((C.NAME, SITE)),
    }
    faq = {
        "@type": "FAQPage",
        "@id": SITE + "#faq",
        "isPartOf": {"@id": SITE + "#webpage"},
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
            for q, a in C.FAQ
        ],
    }
    howto = {
        "@type": "HowTo",
        "@id": SITE + "#setup",
        "name": C.SETUP_H,
        "step": [
            {
                "@type": "HowToStep",
                "position": i,
                "name": n,
                "text": plain(" ".join(body)) or n,
                "url": f"{SITE}#step-{i}",
            }
            for i, (n, body) in enumerate(C.STEPS, 1)
        ],
    }
    return [*nodes(C.DESC), page, app, source, faq, howto]


# --- Landing page ------------------------------------------------------------------------------------


def run(i: int, label: str) -> str:
    return f'<span class="run"><b>{i:03d}</b> / {label}</span>'


def band(i: int, id_: str, label: str, h: str, intro: str, body: str) -> str:
    alt = " alt" if i % 2 == 0 else ""
    intro = f'<p class="intro">{md(intro)}</p>\n' if intro else ""
    return f"""<section class="band{alt}" id="{id_}" aria-labelledby="{id_}-h"><div class="wrap">
{run(i, label)}
<h2 id="{id_}-h">{h}</h2>
{intro}{body}
</div></section>
"""


def cards(items: list[tuple[str, str]], cls: str) -> str:
    lis = "".join(
        f'<li><span class="n">{i:02d}</span><h3>{esc(n)}</h3><p>{md(x)}</p></li>'
        for i, (n, x) in enumerate(items, 1)
    )
    return f'<ul class="cards layers {cls}" data-reveal>{lis}</ul>'


def fact(n: str, what: str) -> str:
    digits = n.replace(",", "")
    count = f' data-count="{digits}"' if digits.isdigit() and digits != "0" else ""
    return f"<li><b{count}>{n}</b><span>{esc(what)}</span></li>"


def chat() -> str:
    kinds = {x["name"]: x["kind"] for x in C.TOOLS}
    out = ""
    for q, calls, a in C.CHAT:
        chips = ""
        for name in calls:
            k = f'<span class="k {kinds[name]}">{KIND_SHORT[kinds[name]]}</span>' if C.TOOLS else ""
            chips += f'<span class="call"><code>{esc(name)}</code>{k}</span>'
        out += f'<li><p class="q">{md(q)}</p><div class="calls">{chips}</div><p class="a">{md(a)}</p></li>'
    return f'<ol class="chat" data-reveal aria-label="{esc(C.CHAT_LABEL)}">{out}</ol>'


def ticker() -> str:
    if not C.ASKS:
        return ""
    once = "".join(f"<li>{md(a)}</li>" for a in C.ASKS)
    again = "".join(f'<li aria-hidden="true">{md(a)}</li>' for a in C.ASKS)
    return f'<div class="ticker"><ul aria-label="More things to ask">{once}{again}</ul></div>'


def landing() -> str:
    pipe = "".join(
        f"<li{' class=gate' if gate else ''}><h3>{esc(n)}</h3><p>{md(x)}</p></li>" for n, x, gate in C.PIPE
    )
    n = 0

    def nxt() -> int:
        nonlocal n
        n += 1
        return n

    sections = f"""<section class="band" id="ask" aria-labelledby="ask-h"><div class="wrap">
{run(nxt(), C.ASK_RUN)}
<div class="split"><div>
<h2 id="ask-h">{C.ASK_H}</h2>
<p class="intro">{md(C.ASK_INTRO)}</p>
</div>
{chat()}
</div></div>
{ticker()}
</section>
"""
    sections += band(
        nxt(), "how", "How it works", C.PIPE_H, C.PIPE_INTRO,
        f'<div class="pipebox"><ol class="pipe n{len(C.PIPE)}">{pipe}</ol><span class="packet" aria-hidden="true"></span></div>',
    )  # fmt: skip
    sections += band(nxt(), "why", "What it does", C.CARDS_H, C.CARDS_INTRO, cards(C.CARDS, "three"))
    if C.GROUPS:
        body = blocks(C.GROUPS, BLOB)
        if C.TOOLS:
            body += f'<p style="margin-top:28px"><a class="btn" href="tools/">Search all {len(C.TOOLS)} tools</a></p>'
        sections += band(nxt(), "tools", C.GROUPS_RUN, C.GROUPS_H, C.GROUPS_INTRO, body)
    warn = f'<div class="warn"><p>{md(C.WARN)}</p></div>' if C.WARN else ""
    sections += band(
        nxt(), "safety", C.NAV_SAFETY, C.SAFETY_H, C.SAFETY_INTRO, cards(C.SAFETY, "three") + warn
    )
    steps = "".join(
        f'<li id="step-{i}"><div><h3>{esc(name)}</h3>{blocks((chr(10) * 2).join(body), BLOB)}</div></li>'
        for i, (name, body) in enumerate(C.STEPS, 1)
    )
    sections += band(nxt(), "setup", "Set up", C.SETUP_H, C.SETUP_INTRO, f'<ol class="steps">{steps}</ol>')
    faq = "".join(
        f'<div id="faq-{i}"><h3>{esc(q)}</h3>{blocks(a, BLOB)}</div>' for i, (q, a) in enumerate(C.FAQ, 1)
    )
    sections += band(
        nxt(), "faq", "FAQ", "Questions people ask",
        "Every answer here is quoted from the project's own docs.", f'<div class="faq">{faq}</div>',
    )  # fmt: skip
    ver = f" / v{C.VERSION}" if C.VERSION else ""
    second = (
        f'<li><a class="btn" href="tools/">Browse all {len(C.TOOLS)} tools</a></li>'
        if C.TOOLS
        else '<li><a class="btn" href="#how">See how it works</a></li>'
    )
    star = f'{STAR}Star on GitHub<span class="n" data-stars="{C.SLUG}"></span>'
    facts = "".join(fact(*f) for f in C.FACTS)
    return f"""{head(C.TITLE, C.DESC, "", landing_graph())}
{header("")}
<main id="main">
<section class="hero" aria-labelledby="top-h"><div class="wrap">
<span class="run"><b>000</b> / <a href="{BRAND_URL}">ry-ops</a> / {esc(C.NAME)}{ver}</span>
<h1 id="top-h">{C.H1}</h1>
<p class="lede">{md(C.LEDE)}</p>
<ul class="cta">
<li><a class="btn on" href="#setup">Set it up</a></li>
<li><a class="btn" href="{REPO}">{star}</a></li>
{second}
</ul>
<figure class="heroart">
{C.hero_wide()}
{C.hero_narrow()}
<button class="motion" type="button" aria-pressed="false">Pause motion</button>
</figure>
<ul class="facts n{len(C.FACTS)}">{facts}</ul>
</div></section>
{sections}</main>
{footer("", C.TITLE)}"""


# --- Tools page ----------------------------------------------------------------------------------------


def tools_page() -> str:
    total = len(C.TOOLS)
    title = f"All {total} {C.NAME} tools, searchable"
    kinds = [k for k in KINDS if any(x["kind"] == k for x in C.TOOLS)]
    names = f"{sum(x['kind'] == 'read' for x in C.TOOLS)} only read"
    desc = f"Every tool in {C.NAME}: {total} tools, {names}. Search by name or by what it does."
    groups: dict[str, list[dict]] = {}
    for x in C.TOOLS:
        groups.setdefault(x["group"], []).append(x)
    slug = {name: "group-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") for name in groups}
    areas = ""
    for name, rows in groups.items():
        trs = "".join(
            f'<tr id="{x["name"]}" data-k="{x["kind"]}" data-text="{esc((x["name"] + " " + x["name"].replace("_", " ") + " " + plain(x["description"]) + " " + name).lower())}">'
            f'<th scope="row"><a href="#{x["name"]}"><code>{x["name"]}</code></a></th>'
            f'<td>{md(x["description"])}</td><td><span class="k {x["kind"]}">{KIND_SHORT[x["kind"]]}</span></td></tr>'
            for x in rows
        )
        areas += (
            f'<section class="area" id="{slug[name]}"><h2>{esc(name)} <small>{len(rows)}</small></h2>'
            '<table class="tbl stack tools"><thead><tr><th scope="col">Tool</th><th scope="col">What it does</th>'
            f'<th scope="col">Kind</th></tr></thead><tbody>{trs}</tbody></table></section>'
        )
    idx = "".join(
        f'<li><a href="#{slug[k]}">{esc(k)}<span>{len(v)}</span></a></li>' for k, v in groups.items()
    )
    chips = ""
    if len(kinds) > 1:
        chips = '<button class="chip" type="button" data-kind="" aria-pressed="true">All</button>' + "".join(
            f'<button class="chip" type="button" data-kind="{k}" aria-pressed="false">{KINDS[k]}</button>'
            for k in kinds
        )
    url = SITE + "tools/"
    items = [
        {"@type": "ListItem", "position": i, "name": x["name"], "url": f"{url}#{x['name']}", "description": plain(x["description"])}
        for i, x in enumerate(C.TOOLS, 1)
    ]  # fmt: skip
    page = {
        "@type": "CollectionPage",
        "@id": url + "#webpage",
        "url": url,
        "name": title,
        "description": desc,
        "isPartOf": {"@id": SITE + "#website"},
        "author": {"@id": ORG},
        "publisher": {"@id": ORG},
        "dateModified": modified(),
        "breadcrumb": crumbs((C.NAME, SITE), ("Tools", url)),
        "mainEntity": {"@type": "ItemList", "numberOfItems": total, "itemListElement": items},
    }
    return f"""{head(title, desc, "tools/", [*nodes(C.DESC), page])}
{header("tools/")}
<main id="main">
<section class="hero slim" aria-labelledby="top-h"><div class="wrap">
<span class="run"><b>000</b> / <a href="../">{esc(C.NAME)}</a> / tools</span>
<h1 id="top-h">All {total} <em>tools.</em></h1>
<p class="lede">{md(C.TOOLS_LEDE)}</p>
<ul class="areaidx">{idx}</ul>
</div></section>
<div class="wrap" style="padding-bottom:80px">
<div class="filters"><label class="sr" for="q">Search the tools</label><input id="q" type="search" placeholder="Search by name or what it does" autocomplete="off"><div class="kinds">{chips}</div><span class="count" role="status">{total} tools</span></div>
{areas}
<p class="none">No tool matches that. Try fewer words.</p>
</div>
</main>
{footer("tools/", title)}"""


# --- Everything else ---------------------------------------------------------------------------------


def llms() -> str:
    tools = (
        f"- [Every tool]({SITE}tools/): {len(C.TOOLS)} tools, also as [JSON]({SITE}tools.json)\n"
        if C.TOOLS
        else ""
    )
    docs = "".join(f"- [{n}]({h if h.startswith('http') else BLOB + h})\n" for n, h in C.DOC_LINKS)
    return f"""# {C.NAME}

> {plain(C.LEDE)}

{C.NAME} is made by [{BRAND}]({BRAND_URL}) and is open source under the MIT license. Source: {REPO}

## Pages

- [Home]({SITE}): what it does, how it works, setup and FAQ
{tools}- [Everything in one file]({SITE}llms-full.txt)

## Docs

{docs}"""


def llms_full() -> str:
    out = [llms().rstrip(), "", "## What it does", ""]
    out += [f"- {n}: {plain(x)}" for n, x in C.CARDS]
    out += ["", f"## {C.PIPE_H}", "", plain(C.PIPE_INTRO), ""]
    out += [f"{i}. {n}: {plain(x)}" for i, (n, x, _) in enumerate(C.PIPE, 1)]
    out += ["", f"## {C.SAFETY_H}", "", plain(C.SAFETY_INTRO), ""]
    out += [f"- {n}: {plain(x)}" for n, x in C.SAFETY]
    if C.WARN:
        out += ["", plain(C.WARN)]
    out += ["", f"## {C.SETUP_H}"]
    for i, (n, body) in enumerate(C.STEPS, 1):
        out += ["", f"### {i}. {n}", "", "\n\n".join(body)]
    out += ["", "## FAQ"]
    for q, a in C.FAQ:
        out += ["", f"### {q}", "", a]
    if C.TOOLS:
        out += ["", "## Tools", ""]
        out += [f"- {x['name']} ({KIND_SHORT[x['kind']]}): {plain(x['description'])}" for x in C.TOOLS]
    return "\n".join(out) + "\n"


def page_404() -> str:
    top = head(f"Not found · {C.NAME}", "This page doesn't exist.", "404.html", nodes(C.DESC), "noindex")
    # GitHub serves this for any missing path, so its links can't be relative.
    top = re.sub(r'(href|src)="(?!https?:|#|/)([^"]+)"', rf'\1="{BASE}\2"', top)
    top = top.replace("url(fonts/", f"url({BASE}fonts/")
    return f"""{top}
<body><main id="main" class="hero"><div class="wrap">
<span class="run"><b>404</b> / <a href="{BRAND_URL}">ry-ops</a> / {esc(C.NAME)}</span>
<h1>{C.LOST}</h1>
<p class="lede">Try the <a href="{BASE}">home page</a> or the <a href="{REPO}">project on GitHub</a>.</p>
</div></main></body>
</html>
"""


LIGHT = {
    "bg": "#f2f0e9", "panel": "#faf9f5", "clay": "#e6dfd2", "clay2": "#d8cfbf", "ink": "#161514",
    "ink2": "#3d3c39", "stone": "#5f5d57", "rule": "#d8d4c9", "accent": "#d9442a", "accent-wash": "#f6ddd3",
    "ok": "#3f6b4a", "ok-wash": "#dde9df", "sans": "'Schibsted Grotesk',sans-serif",
    "mono": "'JetBrains Mono',monospace",
}  # fmt: skip


def og_stamp() -> dict:
    return {"name": C.NAME, "tagline": C.TAGLINE, "facts": [list(f) for f in C.FACTS[:3]]}


def draw_og() -> None:
    """The social card, from the hero art's last frame. It carries no version, so it stays right longer."""
    rsvg = shutil.which("rsvg-convert")
    assert rsvg, "install rsvg-convert (librsvg) to draw the social card"
    css = (HERE / "art.css").read_text().split("/* motion")[0].replace(".art ", "")
    art = C.hero_wide()
    inner = art[art.index("</desc>") + 7 : art.rindex("</svg>")]
    size = 66 if len(C.NAME) < 18 else 48
    left = "".join(
        f'<text x="62" y="{330 + i * 84}" style="font-size:54px;font-weight:700;letter-spacing:-2px">{n}</text>'
        f'<text x="{62 + len(n) * 32 + 18}" y="{322 + i * 84}" class="dim" style="font-size:21px">{esc(w)}</text>'
        f'<path d="M64 {352 + i * 84}H480" class="hair"/>'
        for i, (n, w) in enumerate(C.FACTS[:3])
    )
    body = f"""<style>{css}</style><rect width="1200" height="630" fill="var(--bg)"/>
<rect width="1200" height="8" fill="var(--accent)"/>
<g transform="translate(1088 42) scale(.3)"><path fill="var(--ink)" d="{MARK_D}"/></g>
<text x="1070" y="80" text-anchor="end" class="mono" style="font-size:18px">ry-ops.dev</text>
<text x="64" y="80" class="mono dim" style="font-size:18px;letter-spacing:1.4px">000 / RY-OPS / OPEN SOURCE / MIT</text>
<text x="61" y="160" style="font-size:{size}px;font-weight:700;letter-spacing:-2px">{esc(C.NAME)}</text>
<text x="64" y="210" class="dim" style="font-size:28px">{esc(C.TAGLINE)}</text>
<path d="M64 254H480" stroke="var(--ink)"/>{left}
<g transform="translate(516 262) scale(.67)"><rect width="960" height="440" rx="24" class="card" style="stroke:var(--rule)"/>{inner}</g>"""
    body = re.sub(r"var\(--([a-z0-9-]+)\)", lambda m: LIGHT[m.group(1)], body)
    doc = f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">{body}</svg>'
    subprocess.run([rsvg, "-o", str(HERE / "og.png")], input=doc.encode(), check=True)
    (HERE / "og.json").write_text(json.dumps(og_stamp(), ensure_ascii=False) + "\n")


def build(out: Path) -> None:
    check_quotes()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    shutil.copytree(HERE / "fonts", out / "fonts")
    for name in ("site.js", "og.png", "ry-ops.png"):
        shutil.copy(HERE / name, out / name)
    shutil.copy(HERE / "ry-ops.svg", out / "favicon.svg")
    pages = [""]
    files = {
        "index.html": landing(),
        "404.html": page_404(),
        "llms.txt": llms(),
        "llms-full.txt": llms_full(),
        "robots.txt": f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n",
        ".nojekyll": "",
    }
    if C.TOOLS:
        pages.append("tools/")
        (out / "tools").mkdir()
        files["tools/index.html"] = tools_page()
        data = {"name": C.NAME, "version": C.VERSION, "site": SITE, "tools": C.TOOLS}
        files["tools.json"] = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    day = modified()
    urls = "".join(f"  <url><loc>{SITE + x}</loc><lastmod>{day}</lastmod></url>\n" for x in pages)
    files["sitemap.xml"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'
    )
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")


if __name__ == "__main__":
    if sys.argv[1:] == ["--og"]:
        draw_og()
        print("drew", HERE / "og.png")
    else:
        target = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site"
        build(target)
        print("built", target)
