"""starlink-enterprise-mcp-server's words and art for site/build.py."""

import re

from kit import asks, bubble, g, p, r, read, section, svg, t, table, tag

SLUG = "ry-ops/starlink-enterprise-mcp-server"
NAME = "starlink-enterprise-mcp-server"
TITLE = "Starlink Enterprise MCP server: ask Claude about your terminals"
TAGLINE = "Your Starlink fleet, one question away."
SOURCES = ["README.md"]
README = read("README.md")
VERSION = re.search(r'^version = "(.+?)"', read("pyproject.toml"), re.M).group(1)

_GROUP = {}
for _g, _names in table(section(README, "How it works"))[1:]:
    for _n in re.findall(r"`(\w+)`", _names):
        _GROUP[_n] = re.search(r"\*\*(.+?)\*\*", _g).group(1)
_CODE = read("starlink-mcp-server.py")
_FOUND = dict(re.findall(r'name="(\w+)",\s*description="(.+?)"', _CODE))
assert set(_FOUND) == set(_GROUP), "README's tool table and the server disagree"
assert set(re.findall(r'starlink_api_request\(\s*"([A-Z]+)"', _CODE)) == {"GET"}, (
    "a tool no longer only reads"
)
TOOLS = [{"name": n, "group": gr, "kind": "read", "description": _FOUND[n]} for n, gr in _GROUP.items()]
TOOLS_LEDE = "All of them only read. Nothing here can change your account or your terminals."

DESC = (
    f"Open-source MCP server for the Starlink Enterprise API. Ask Claude about terminal status, signal, obstructions, data "
    f"usage and coverage across your whole fleet. {len(TOOLS)} tools, all read-only."
)
H1 = "Your whole Starlink fleet, <em>one question away.</em>"
LEDE = (
    "An MCP server for the Starlink Enterprise API. Ask Claude about terminals, signal and obstructions, service lines "
    "and data usage, addresses and coverage, in plain English."
)
FACTS = [
    (str(len(TOOLS)), "tools, all of them read-only"),
    ("1", "file of Python to read"),
    ("2", "dependencies"),
    ("0", "ways to change your account"),
]
NAV_ASK, NAV_SAFETY = "Ask it", "Safety"
ASK_RUN, ASK_H = "What you can ask", "What can you ask it?"
ASK_INTRO = "The questions you'd otherwise answer by clicking through a dashboard, one terminal at a time."
CHAT_LABEL = "Four questions and the tools that answer them"
CHAT = [
    (
        "Give me this morning's fleet status.",
        ["get_account_overview"],
        "Terminals, service lines and totals in one go.",
    ),
    (
        "Which terminals had obstructions today?",
        ["list_user_terminals", "get_terminal_telemetry"],
        "Checks each terminal's uptime, signal quality and obstructions.",
    ),
    (
        "How much data did the North Sea vessel use in September?",
        ["list_service_lines", "get_data_usage"],
        "Finds the service line, then its usage for those dates.",
    ),
    (
        "Is Starlink available at this address before we ship a kit there?",
        ["check_service_availability"],
        "Checks a location by its coordinates.",
    ),
]
ASKS = asks(section(README, "Ask things like"))
PIPE_H = "How does it reach your terminals?"
PIPE_INTRO = "It doesn't talk to them directly. It asks the Starlink Enterprise API, using a service account you create."
PIPE = [
    ("You ask", "In plain English, in Claude Desktop or any MCP client.", False),
    (
        "It signs in",
        "Your client ID and secret are exchanged for a short-lived token, which it refreshes itself.",
        True,
    ),
    ("It reads", "The matching tool calls the Starlink Enterprise API. Every call is a read.", False),
    (
        "You get an answer",
        "The assistant puts the numbers together, across as many terminals as you asked about.",
        False,
    ),
]
CARDS_H = "Who is it for?"
CARDS_INTRO = "Teams with many terminals: fleet operators, IT teams watching uptime, and operations managers tracking usage."
CARDS = [
    ("Fleet status", "Every terminal and service line at a glance, with summary numbers."),
    (
        "Signal and obstructions",
        "Uptime, signal quality, obstructions and throughput for any terminal, now or over a period.",
    ),
    ("Data usage", "How much each service line used between two dates."),
    ("Coverage before you ship", "Check whether service is available at a location before you send a kit."),
    ("Addresses and plans", "Look up your saved addresses and the subscription plans you can choose from."),
    (
        "Small enough to check",
        "One Python file, two dependencies. You can read all of it before you trust it.",
    ),
]
GROUPS = "\n".join(x for x in section(README, "How it works").splitlines() if x.startswith("|"))
GROUPS_RUN, GROUPS_H = "Tools", f"What are the {len(TOOLS)} tools?"
GROUPS_INTRO = "Four groups, matching the way the Starlink Enterprise API is laid out."
SAFETY_H = "Can it change anything?"
SAFETY_INTRO = "No. Every tool reads, and a test on this page's build checks that it stays that way."
SAFETY = [
    ("Read-only by design", "There's no tool to reboot a terminal, change a plan or edit an address."),
    (
        "Its own account",
        "Give it a dedicated service account, so you can revoke it without touching anything else.",
    ),
    (
        "Secrets from the environment",
        "The client ID and secret come only from environment variables, never from a file in the project.",
    ),
]
WARN = "**Reading is still a lot.** The tools can see terminal locations, usage and plans for your whole fleet, so treat the client secret like the keys to it."
SETUP_H = "How do I set it up?"
SETUP_INTRO = "You need a Starlink Business or Enterprise account with API access. Then it's one service account and a few lines of settings."
_S = section(README, "Setup")
_AFTER = _S.split("```")
STEPS = [
    (
        "Get API access",
        [
            _S.split("**1. Get API access.** ")[1].split("\n1. ")[0].strip(),
            re.search(r"^1\. .+?^3\. .+?$", _S, re.M | re.S).group(0),
        ],
    ),
    ("Get the code", [re.search(r"^```bash\n.*?^```$", _S, re.M | re.S).group(0)]),
    (
        "Connect Claude Desktop",
        [
            _S.split("**3. Connect Claude Desktop.** ")[1].split("\n\n")[0],
            re.search(r"^```json\n.*?^```$", _S, re.M | re.S).group(0),
        ],
    ),
]


def _trouble(summary: str) -> str:
    m = re.search(rf"<summary>(?:<b>)?{re.escape(summary)}.*?</summary>\s*(.+?)\s*</details>", README, re.S)
    assert m, f"no troubleshooting entry {summary!r}"
    return m.group(1).strip()


_HOW = dict(re.findall(r"^- \*\*(.+?)\.\*\* (.+)$", section(README, "How it works"), re.M))
FAQ = [
    (
        "Who can use the Enterprise API?",
        re.search(
            r"The Enterprise API is available on request.+?`business-support@starlink\.com`\.", _S
        ).group(0),
    ),
    ("Can it change my account or terminals?", _HOW["Read-only by design"]),
    ("How does it sign in?", _HOW["Service-account auth"]),
    (
        "Where do my credentials go?",
        re.search(r"^Credentials come \*\*only from environment variables\*\*.+?read it\.", _S, re.M).group(
            0
        ),
    ),
    ('Why does it say "Authentication failed"?', _trouble('"Authentication failed"')),
    ("What about rate limits?", _trouble("Rate-limit errors")),
]
ABOUT = (
    "Starlink brings internet from satellites to ships, work sites and remote places. If you look after a lot of those "
    "dishes, this lets you ask an AI assistant like Claude how they're doing instead of checking each one. I don't make "
    "Starlink, and this can only look, never change anything."
)
LEGAL = "Starlink is a trademark of SpaceX. This project is independent and not affiliated with SpaceX or Starlink."
DOC_LINKS = [
    ("Cheat sheet", "quick-reference.md"),
    ("Security policy", "SECURITY.md"),
    ("Agent card", "agent-card.json"),
]
PROJECT_LINKS = [("License", "LICENSE")]
KEYWORDS = "Starlink, Starlink Enterprise API, fleet monitoring, satellite internet, MCP, Model Context Protocol, Claude"
OS, REQUIRES, LANGUAGE, BASED_ON = (
    "macOS, Windows, Linux",
    "Python 3.10+ with uv; Starlink Enterprise API access",
    "Python",
    "",
)
LOST = "No signal <em>at this address.</em>"

ALT = (
    "You ask which terminals had obstructions today. Satellites pass over five example terminals: a rig, a vessel, a camp, an "
    "office and a depot. Four are clear, and the camp is marked obstructed in the answer."
)
_SITES = ["Rig-04", "Vessel", "Camp", "Office", "Depot"]


def _dish(x, y, bad):
    cls = "bad" if bad else "good"
    return (
        p(f"M{x} {y}v18M{x - 12} {y + 20}h24", "line")
        + f'<ellipse cx="{x}" cy="{y - 2}" rx="21" ry="8" transform="rotate(-16 {x} {y - 2})" class="{cls}"/>'
    )


def _sat(x, y):
    return (
        r(x - 6, y - 5, 12, 10, "inkf", 2)
        + r(x - 28, y - 4, 19, 8, "slab2", 1)
        + r(x + 9, y - 4, 19, 8, "slab2", 1)
    )


def hero_wide():
    b = p("M340 96Q640 6 940 96", "hair") + p("M340 146Q640 56 940 146", "hair")
    b += _sat(430, 74) + _sat(640, 51) + _sat(850, 74) + _sat(540, 106) + _sat(745, 106)
    b += p("M330 306Q640 246 950 306V400H330Z", "slab")
    for i, name in enumerate(_SITES):
        x, bad = 396 + i * 122, name == "Camp"
        y = [282, 264, 258, 264, 282][i]
        up = [(430, 84), (540, 116), (640, 61), (745, 116), (850, 84)][i]
        b += p(f"M{x} {y - 12}L{up[0]} {up[1]}", "awire" if bad else "wire") + _dish(x, y, bad)
        b += t(x, y + 50, name, "b", 14, "middle")
        b += g(
            f"s{i + 2}",
            t(x, y + 70, "obstructed" if bad else "clear", "mono " + ("acc" if bad else "okf"), 12, "middle"),
        )
    b += (
        t(36, 52, "YOU, TO CLAUDE", "mono dim", 12)
        + g("s1", bubble(36, 76, 250, ["Which terminals had", "obstructions today?"]))
        + tag(36, 172, "get_terminal_telemetry")
    )
    b += g(
        "s7",
        r(36, 224, 250, 116, "card", 14),
        t(54, 256, "One: Camp.", "b", 18),
        t(54, 283, "The other four had a", "dim", 14),
        t(54, 303, "clear view of the sky.", "dim", 14),
        t(54, 326, "read-only", "mono okf", 11.5),
    )
    b += t(640, 424, "Example fleet.", "dim", 12, "middle")
    return svg(960, 440, "wide", "Claude checks five Starlink terminals for obstructions", ALT, b)


def hero_narrow():
    b = (
        g("s1", bubble(16, 16, 250, ["Which terminals had", "obstructions today?"]))
        + p("M10 150Q170 90 330 150", "hair")
        + _sat(70, 130)
        + _sat(170, 119)
        + _sat(270, 130)
    )
    for i, name in enumerate(_SITES):
        y, bad = 180 + i * 50, name == "Camp"
        b += (
            r(16, y, 308, 42, "bad" if bad else "soft", 10)
            + g("", f'<g transform="translate(44 {y + 16}) scale(.7)">{_dish(0, 0, bad)}</g>')
            + t(72, y + 26, name, "b", 15)
        )
        b += g(
            f"s{i + 2}",
            t(308, y + 26, "obstructed" if bad else "clear", "mono " + ("acc" if bad else "okf"), 12, "end"),
        )
    b += g(
        "s7",
        r(16, 440, 308, 84, "card", 14),
        t(34, 470, "One: Camp.", "b", 18),
        t(34, 494, "The other four had a clear view.", "dim", 14),
        t(34, 513, "Example fleet.", "dim", 12),
    )
    return svg(340, 540, "narrow", "Claude checks five Starlink terminals for obstructions", ALT, b)
