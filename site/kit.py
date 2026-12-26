"""Small SVG and Markdown helpers shared by build.py and content.py. Standard library only."""

from __future__ import annotations

import html
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
MONO = 0.6  # JetBrains Mono advance width, in em


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


# --- SVG -----------------------------------------------------------------------------------------


def t(x: float, y: float, s: str, cls: str = "", size: float = 14, anchor: str = "") -> str:
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text x="{x}" y="{y}" class="{cls}" style="font-size:{size}px"{a}>{html.escape(s)}</text>'


def r(x: float, y: float, w: float, h: float, cls: str, rx: float = 8) -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" class="{cls}"/>'


def p(d: str, cls: str) -> str:
    return f'<path d="{d}" class="{cls}"/>'


def c(x: float, y: float, rad: float, cls: str) -> str:
    return f'<circle cx="{x}" cy="{y}" r="{rad}" class="{cls}"/>'


def g(cls: str, *parts: str) -> str:
    return f'<g class="{cls}">{"".join(parts)}</g>'


def tag(x: float, y: float, s: str, cls: str = "inkf", txt: str = "inv", size: float = 12) -> str:
    """A rounded label in monospace, sized to its text. x is its left edge, y its middle."""
    w = round(len(s) * size * MONO + 20, 1)
    return r(x, y - 13, w, 26, cls, 13) + t(x + 10, y + size * 0.35, s, "mono " + txt, size)


def tick(x: float, y: float, cls: str = "okline") -> str:
    return p(f"M{x - 5} {y}l4 4 7-9", cls)


def bubble(x: float, y: float, w: float, lines: list[str], size: float = 15) -> str:
    h = 22 + len(lines) * 21
    body = "".join(t(x + 16, y + 28 + i * 21, s, "", size) for i, s in enumerate(lines))
    return r(x, y, w, h, "soft", 14) + body


def svg(w: int, h: int, cls: str, title: str, desc: str, body: str) -> str:
    i = cls.replace(" ", "-")
    return (
        f'<svg class="art {cls}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="{i}-t {i}-d" '
        f'xmlns="http://www.w3.org/2000/svg"><title id="{i}-t">{html.escape(title)}</title>'
        f'<desc id="{i}-d">{html.escape(desc)}</desc>{body}</svg>'
    )


# --- Markdown: the parts these READMEs use ---------------------------------------------------------

ITALIC = r"(?<![*\w])\*(?![\s*])(.+?)(?<![\s*])\*(?![*\w])"


def section(md: str, heading: str) -> str:
    """The body of the ## or ### section whose heading contains heading."""
    m = re.search(rf"^(##+) [^\n]*{re.escape(heading)}[^\n]*\n", md, re.M)
    assert m, f"no section {heading!r}"
    rest = md[m.end() :]
    end = re.search(rf"^#{{2,{len(m.group(1))}}} ", rest, re.M)
    return rest[: end.start()] if end else rest


def table(md: str) -> list[list[str]]:
    """The rows of the first table in md, header row first, separator dropped."""
    rows: list[list[str]] = []
    for line in md.splitlines():
        if not line.startswith("|"):
            if rows:
                break
            continue
        cells = [x.strip() for x in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if not all(re.fullmatch(r":?-+:?", x) for x in cells):
            rows.append(cells)
    assert len(rows) > 1, "no table found"
    return rows


def asks(md: str) -> list[str]:
    out = re.findall(r'^> \*"(.+?)"\*', md, re.M)
    assert out, "no example questions found"
    return out


def inline(md: str, blob: str = "") -> str:
    """Inline Markdown to HTML. Relative links go to blob; everything else is escaped."""
    codes: list[str] = []

    def stash(m: re.Match) -> str:
        codes.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00{len(codes) - 1}\x00"

    def link(m: re.Match) -> str:
        url = html.unescape(m.group(2))
        if not url.startswith(("http://", "https://", "#")):
            url = blob + url
        return f'<a href="{html.escape(url)}">{m.group(1)}</a>'

    s = re.sub(r"`([^`]+)`", stash, md)
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(ITALIC, r"<em>\1</em>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


def plain(md: str) -> str:
    """Markdown to plain text, for JSON-LD, llms.txt and meta tags."""
    s = re.sub(r"```.*?```", "", md, flags=re.S)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s).replace("**", "").replace("`", "")
    s = re.sub(ITALIC, r"\1", s)
    s = re.sub(r"^(- |\d+\. |> )", "", s, flags=re.M)
    return re.sub(r"\s+", " ", s).strip()


def blocks(md: str, blob: str = "") -> str:
    """Block Markdown to HTML: paragraphs, lists, fenced code and tables."""
    out = []
    parts = re.split(r"(^```.*?^```$)", md.strip(), flags=re.M | re.S)
    for part in parts:
        if part.startswith("```"):
            first, *body = part.split("\n")[:-1]
            code = html.escape("\n".join(body))
            out.append(f'<pre tabindex="0"><code class="language-{first[3:].strip()}">{code}</code></pre>')
            continue
        for chunk in filter(str.strip, re.split(r"\n\s*\n", part)):
            chunk = chunk.strip()
            if chunk.startswith("|"):
                rows = table(chunk)
                th = "".join(f'<th scope="col">{inline(x, blob)}</th>' for x in rows[0])
                trs = "".join(
                    f'<tr><th scope="row">{inline(row[0], blob)}</th>'
                    + "".join(f"<td>{inline(x, blob)}</td>" for x in row[1:])
                    + "</tr>"
                    for row in rows[1:]
                )
                out.append(
                    f'<table class="tbl stack"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'
                )
            elif re.match(r"(- |\d+\. )", chunk):
                kind = "ul" if chunk.startswith("- ") else "ol"
                cls = "dots" if kind == "ul" else "nums"
                items = re.split(r"^(?:- |\d+\. )", chunk, flags=re.M)[1:]
                lis = "".join(f"<li>{inline(' '.join(x.split()), blob)}</li>" for x in items)
                out.append(f'<{kind} class="{cls}">{lis}</{kind}>')
            else:
                text = re.sub(r"^> ", "", chunk, flags=re.M)
                out.append(f"<p>{inline(' '.join(text.split()), blob)}</p>")
    return "\n".join(out)
