import shutil
import tempfile
import unittest
from pathlib import Path

from check_pages import faults

ROOT = Path(__file__).resolve().parent.parent


class CheckPages(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        for path in ROOT.iterdir():
            if path.is_file():
                shutil.copy(path, self.root)

    def change(self, name, old, new):
        path = self.root / name
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def finds(self, *words):
        found = faults(self.root)
        self.assertTrue(any(all(word in fault for word in words) for fault in found), found)

    def test_the_site_is_good(self):
        self.assertEqual([], faults(self.root))

    def test_a_tag_that_is_never_closed(self):
        self.change("terms.html", "</main>", "")
        self.finds("terms.html", "<main>", "never closed")

    def test_a_closing_tag_too_many(self):
        self.change("index.html", "</main>", "</p></main>")
        self.finds("index.html", "</p>", "closes nothing")

    def test_a_page_without_a_title(self):
        self.change("index.html", "<title>Airports 24/7</title>", "")
        self.finds("index.html", "0 titles")

    def test_a_link_to_a_page_that_does_not_exist(self):
        self.change("index.html", 'href="/terms.html"', 'href="/term.html"')
        self.finds("index.html", "/term.html", "leads nowhere")

    def test_a_link_to_a_folder_that_is_not_served(self):
        self.change("index.html", 'href="/terms.html"', 'href="/_unpublished/README.md"')
        self.finds("index.html", "_unpublished", "leads nowhere")

    def test_a_link_to_a_place_that_the_page_does_not_have(self):
        self.change("index.html", 'href="/terms.html"', 'href="/terms.html#nowhere"')
        self.finds("index.html", "#nowhere", "leads nowhere")

    def test_a_missing_stylesheet(self):
        (self.root / "style.css").unlink()
        self.finds("index.html", "style.css", "leads nowhere")

    def test_a_required_link_that_is_gone(self):
        self.change("privacy.html", "https://security.google.com/settings/security/permissions", "https://example.com/")
        self.finds("privacy.html", "has no link to", "security.google.com")

    def test_a_page_that_is_gone(self):
        (self.root / "terms.html").unlink()
        self.finds("terms.html", "has no link to")

    def test_a_new_page_that_the_sitemap_does_not_list(self):
        shutil.copy(self.root / "credits.html", self.root / "new.html")
        self.finds("sitemap.xml", "new.html")

    def test_a_placeholder_left_in_a_page(self):
        self.change("index.html", "hello@airports-247.com", "CONTACT_EMAIL_PLACEHOLDER")
        self.finds("index.html", "CONTACT_EMAIL_PLACEHOLDER")

    def test_another_domain(self):
        (self.root / "CNAME").write_text("example.com\n")
        self.finds("CNAME")


if __name__ == "__main__":
    unittest.main()
