import sys
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sabry_download as app


class FakeResponse:
    def __init__(self, text="", status=200):
        self.text = text
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            import requests
            raise requests.HTTPError(f"HTTP {self.status_code}")


class NewSiteTests(unittest.TestCase):
    def test_parse_divascans_series_and_chapter(self):
        series = app.parse_series_url("https://divascans.org/series/comic/naughty-pop-flavor")
        self.assertEqual(series["provider"], "divascans")
        self.assertEqual(series["slug"], "naughty-pop-flavor")
        chapter = app.parse_series_url("https://divascans.org/series/comic/naughty-pop-flavor/chapter/1")
        self.assertEqual(chapter["chapter_id"], "1")
        self.assertTrue(chapter["chapter_only"])

    def test_divascans_chapter_list(self):
        html = """<a href="/series/comic/naughty-pop-flavor/chapter/1">Chapter 1</a>
        <a href="/series/comic/naughty-pop-flavor/chapter/2">Chapter 2</a>"""
        with patch.object(app.requests, "get", return_value=FakeResponse(html)):
            items = app.discover_chapters(app.parse_series_url("https://divascans.org/series/comic/naughty-pop-flavor"))
        self.assertEqual([item["chapter"] for item in items], ["1", "2"])

    def test_parse_manhuako_series_and_chapter(self):
        series = app.parse_series_url("https://manhuako.net/manga/un-jefe-con-beneficios")
        self.assertEqual(series["provider"], "manhuako")
        self.assertEqual(series["slug"], "un-jefe-con-beneficios")
        chapter_url = "https://manhuako.net/manga/un-jefe-con-beneficios/capitulo-39?source_id=11483"
        chapter = app.parse_series_url(chapter_url)
        self.assertEqual(chapter["chapter_id"], "39")
        self.assertEqual(chapter["url"], chapter_url)
        self.assertTrue(chapter["chapter_only"])

    def test_manhuako_chapter_list_uses_actual_links(self):
        html = """<a href="/manga/un-jefe-con-beneficios/capitulo-39?source_id=11483">Capítulo 39</a>
        <a href="/manga/un-jefe-con-beneficios/capitulo-38">Capítulo 38</a>"""
        with patch.object(app.requests, "get", return_value=FakeResponse(html)):
            items = app.discover_chapters(app.parse_series_url("https://manhuako.net/manga/un-jefe-con-beneficios"))
        self.assertEqual([item["chapter"] for item in items], ["38", "39"])
        self.assertIn("source_id=11483", items[1]["url"])

    def test_parse_newxtoon_series_and_chapter(self):
        series = app.parse_series_url("https://newxtoon5.com/comics/18335")
        self.assertEqual(series["provider"], "newxtoon5")
        self.assertEqual(series["comic_id"], "18335")
        chapter = app.parse_series_url("https://newxtoon5.com/comics/18335/chapters/1089748")
        self.assertEqual(chapter["chapter_id"], "1089748")
        self.assertTrue(chapter["chapter_only"])

    def test_newxtoon_uses_actual_chapter_links_not_incrementing_ids(self):
        html = """<a href="/comics/18335/chapters/1089748">Chapter 5</a>
        <a href="/comics/18335/chapters/1091001">Chapter 6</a>
        <a href="/comics/18335/chapters/1092004">Chapter 7</a>"""
        with patch.object(app.requests, "get", return_value=FakeResponse(html)):
            items = app.discover_chapters(app.parse_series_url("https://newxtoon5.com/comics/18335"))
        self.assertEqual([item["chapter"] for item in items], ["5", "6", "7"])
        self.assertEqual([item["chapter_id"] for item in items], ["1089748", "1091001", "1092004"])

    def test_newxtoon_uses_page_order_when_ids_are_opaque(self):
        html = """<div>{"href":"/comics/18335/chapters/1092004"}</div>
        <div>{"href":"/comics/18335/chapters/1089748"}</div>"""
        with patch.object(app.requests, "get", return_value=FakeResponse(html)):
            items = app.discover_chapters(app.parse_series_url("https://newxtoon5.com/comics/18335"))
        self.assertEqual([item["chapter_id"] for item in items], ["1092004", "1089748"])

    def test_newxtoon_block_is_not_bypassed(self):
        with patch.object(app.requests, "get", return_value=FakeResponse("", 403)):
            with self.assertRaisesRegex(RuntimeError, "no usa VPN"):
                app.discover_chapters(app.parse_series_url("https://newxtoon5.com/comics/18335"))

    def test_generic_reader_image_extraction(self):
        parser = app._GenericChapterImageParser()
        parser.feed("""<img src="/assets/logo.png" class="logo">
        <img data-src="https://cdn.example.com/pages/001.webp">
        <script type="application/json">{"images":["https://cdn.example.com/pages/002.jpg"]}</script>""")
        self.assertEqual(parser.urls, [
            "https://cdn.example.com/pages/001.webp",
            "https://cdn.example.com/pages/002.jpg",
        ])


if __name__ == "__main__":
    unittest.main(verbosity=2)
