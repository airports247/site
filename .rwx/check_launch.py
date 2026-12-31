import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree

from check_pages import SITE, Page, faults

ROOT = Path(__file__).resolve().parent.parent
SWITCH = "exclude: [chat.html]"
COMING_SOON = "Coming soon."


def build(source, folder):
    subprocess.run(["jekyll", "build", "--safe", "--quiet", "-s", source, "-d", folder], check=True)


def launch_faults(built, launched):
    index = (built / "index.html").read_text(encoding="utf-8")
    sitemap = (built / "sitemap.xml").read_text(encoding="utf-8")
    shows = {
        "chat.html is served": (built / "chat.html").exists(),
        "the home page links chat.html": "/chat.html" in Page(index).links,
        "the home page has the Live chat section": "Live chat</h2>" in index,
        "the sitemap lists chat.html": SITE + "chat.html" in sitemap,
        f"the home page does not say {COMING_SOON!r}": COMING_SOON not in index,
    }
    found = [f"{what}: {is_so}, not {launched}" for what, is_so in shows.items() if is_so != launched]
    for name, text in (("index.html", index), ("sitemap.xml", sitemap)):
        if "{%" in text or text.startswith("---"):
            found.append(f"{name}: was not built")
    try:
        ElementTree.fromstring(sitemap)
    except ElementTree.ParseError as error:
        found.append(f"sitemap.xml: {error}")
    return found


def check(root, scratch):
    config = root / "_config.yml"
    lines = config.read_text(encoding="utf-8").splitlines() if config.exists() else []
    on = SWITCH in lines
    rest = [line for line in lines if line != SWITCH]
    found = []
    if any("chat.html" in line or line.startswith("exclude") for line in rest):
        found.append(f"_config.yml: the switch is not the line {SWITCH!r}")

    source = scratch / "source"
    shutil.copytree(root, source, ignore=shutil.ignore_patterns(".git"))
    builds = [("as it is", None, not on), ("with the switch line removed", rest, True)]
    for name, config_lines, launched in builds:
        if config_lines is not None:
            (source / "_config.yml").write_text("".join(f"{line}\n" for line in config_lines), encoding="utf-8")
        built = scratch / name.replace(" ", "-")
        build(source, built)
        found += [f"{name}: {fault}" for fault in launch_faults(built, launched) + faults(built)]
    return found


def main():
    with tempfile.TemporaryDirectory() as scratch:
        found = check(ROOT, Path(scratch))
    print(*(found or ["the launch switch works"]), sep="\n")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
