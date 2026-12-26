"""The site matches the project and hangs together. Run: python -m unittest discover -s site"""

import json
import re
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import build  # noqa: E402
import content as C  # noqa: E402, N812


class Page(HTMLParser):
    def __init__(self, text: str):
        super().__init__()
        self.ids, self.links, self.h1 = [], [], 0
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.h1 += tag == "h1"
        if "id" in a:
            self.ids.append(a["id"])
        for k in ("href", "src"):
            if a.get(k):
                self.links.append(a[k])


class SiteTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.out = Path(cls.tmp.name).resolve() / "a"
        build.build(cls.out)
        cls.pages = {f: Page(f.read_text()) for f in cls.out.rglob("*.html")}
        cls.home = (cls.out / "index.html").read_text()

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_links_and_anchors(self):
        for f, page in self.pages.items():
            self.assertEqual(len(page.ids), len(set(page.ids)), f"duplicate id in {f}")
            self.assertEqual(page.h1, 1)
            for link in page.links:
                link = link.replace(build.SITE, build.BASE)
                if link.startswith(("http", "mailto")):
                    m = re.match(re.escape(build.BLOB) + r"([^#]+)", link)
                    if m:
                        self.assertTrue((build.ROOT / m.group(1)).exists(), link)
                    continue
                path, _, frag = link.partition("#")
                target = self.out / path[len(build.BASE) :] if path.startswith("/") else f.parent / path
                if not path:
                    target = f
                if target.is_dir():
                    target = target / "index.html"
                self.assertTrue(target.exists(), f"{f.name}: {link}")
                if frag:
                    self.assertIn(frag, self.pages[target.resolve()].ids)

    def test_same_commit_same_bytes(self):
        again = Path(self.tmp.name) / "b"
        build.build(again)
        for f in self.out.rglob("*"):
            if f.is_file():
                self.assertEqual(f.read_bytes(), (again / f.relative_to(self.out)).read_bytes(), f.name)

    def test_structured_data(self):
        for f in self.pages:
            blob = re.search(r'<script type="application/ld\+json">(.*?)</script>', f.read_text(), re.S)
            json.loads(blob.group(1).replace("<\\/", "</"))

    def test_social_card_is_current(self):
        stamp = json.loads((build.HERE / "og.json").read_text())
        self.assertEqual(stamp, json.loads(json.dumps(build.og_stamp())), "run: python site/build.py --og")

    def test_tools(self):
        names = [x["name"] for x in C.TOOLS]
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue(all(x["description"] and x["group"] for x in C.TOOLS))

    def test_about_reads_plainly(self):
        self.assertIn("Hi, I'm Ryan", self.home)
        self.assertIn("ry-ops.dev", self.home)
        for word in ("push to main", "drift", "repository", "README", "registry", "in the open"):
            self.assertNotIn(word, C.ABOUT)

    def test_titles_and_descriptions(self):
        self.assertLessEqual(len(C.TITLE), 80)
        self.assertTrue(80 <= len(C.DESC) <= 300, len(C.DESC))


if __name__ == "__main__":
    unittest.main()
