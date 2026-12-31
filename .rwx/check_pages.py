import re
import sys
from html.parser import HTMLParser
from pathlib import Path

SITE = "https://airports-247.com/"
NEVER_CLOSED = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
REQUIRED_LINKS = {
    "index.html": ("/privacy.html",),
    "privacy.html": ("https://security.google.com/settings/security/permissions",),
    "terms.html": ("https://www.youtube.com/t/terms",),
}
PLACEHOLDER = "CONTACT_EMAIL_PLACEHOLDER"


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.open, self.faults, self.links, self.ids, self.titles = [], [], [], set(), 0
        self.feed(text)
        self.close()
        self.faults += [f"<{tag}> on line {line} is never closed" for tag, line in self.open]
        if self.titles != 1:
            self.faults.append(f"has {self.titles} titles")

    def handle_starttag(self, tag, attrs):
        if tag not in NEVER_CLOSED:
            self.open.append((tag, self.getpos()[0]))
        self.titles += tag == "title"
        for name, value in attrs:
            if name in ("href", "src"):
                self.links.append(value or "")
            elif name == "id":
                self.ids.add(value)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in NEVER_CLOSED:
            self.open.pop()

    def handle_endtag(self, tag):
        if self.open and self.open[-1][0] == tag:
            self.open.pop()
        else:
            self.faults.append(f"</{tag}> on line {self.getpos()[0]} closes nothing")


def dead(root, pages, page, link):
    if not link:
        return True
    if re.match(r"[a-z]+:", link):
        return False
    path, _, anchor = link.partition("#")
    name = path.lstrip("/") or ("index.html" if path else page)
    if name.startswith(("_", ".")) or not (root / name).is_file():
        return True
    return bool(anchor) and name in pages and anchor not in pages[name].ids


def faults(root):
    texts = {path.name: path.read_text(encoding="utf-8") for path in sorted(root.glob("*.html"))}
    pages = {name: Page(text) for name, text in texts.items()}
    found = []
    for name, page in pages.items():
        found += [f"{name}: {fault}" for fault in page.faults]
        found += [f"{name}: the link {link!r} leads nowhere" for link in page.links if dead(root, pages, name, link)]
        if PLACEHOLDER in texts[name]:
            found.append(f"{name}: still has {PLACEHOLDER}")
    for name, links in REQUIRED_LINKS.items():
        has = pages[name].links if name in pages else ()
        found += [f"{name}: has no link to {link}" for link in links if link not in has]
    listed = set(re.findall(r"<loc>(.*?)</loc>", (root / "sitemap.xml").read_text(encoding="utf-8")))
    wanted = {SITE + ("" if name == "index.html" else name) for name in pages}
    found += [f"sitemap.xml: does not list {url}" for url in sorted(wanted - listed)]
    found += [f"sitemap.xml: lists {url}, which is not a page" for url in sorted(listed - wanted)]
    if (root / "CNAME").read_text(encoding="utf-8").strip() != "airports-247.com":
        found.append("CNAME: is not airports-247.com")
    return found


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    found = faults(root)
    print(*(found or ["every page is good"]), sep="\n")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
