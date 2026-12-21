"""Board tests use temporary files only."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from board import render_board


class BoardTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name) / "workspace"
        self.output = self.root / "Map"
        self.output.mkdir(parents=True)

    def test_relative_images_and_evidence(self):
        for name in ["View #1.jpg", "A&B.webp", "Model.fbx"]:
            (self.root / name).touch()
        rows = [dict(Item_ID="I01", Area="Quay", Reference_frame="View #1.jpg",
                     Preview_inspected="A&B.webp", Source_path_or_listing="Model.fbx",
                     Reference_URL_and_time="https://example.org/watch?v=a&t=3",
                     Decision="REUSE", Reviewer="asset-manager", Landmark_and_facing="West",
                     Reason_or_owner_question="Confirmed", Review_key="key-1")]
        page = render_board("Review", rows, self.root, self.output)
        for piece in ['src="../View%20%231.jpg"', 'src="../A%26B.webp"', 'href="../Model.fbx"',
                      'href="https://example.org/watch?v=a&amp;t=3"', "West", "key-1", "REUSE", "Confirmed"]:
            self.assertIn(piece, page)
        self.assertNotIn(str(self.root), page)
        self.assertEqual(list(self.output.iterdir()), [])

    def test_untrusted_links_and_missing_images(self):
        (self.root.parent / "outside.png").touch()
        (self.root / "local.svg").touch()
        unsafe = ["../outside.png", "javascript:alert(1)", "https://[broken", "//server/share",
                  r"\\server\share", "https://user@example.org", "http://example.org", "missing.png"]
        rows = [dict(Item_name="<svg onload=bad>", Source_path_or_listing=path, Reference_frame=path,
                     Preview_inspected="local.svg", Reviewer="<b>x</b>") for path in unsafe]
        rows.append(dict(Preview_inspected="https://example.org/image.jpg"))
        page = render_board("</title><script>bad</script>", rows, self.root, self.output)
        for fragment in ["<script", "<svg", "<img", "href=", "<b>x</b>"]:
            self.assertNotIn(fragment, page)
        self.assertIn("&lt;script&gt;", page)
        self.assertEqual(page.count("No local image available"), len(rows) * 2)
        self.assertEqual(page.count("HOLD"), len(rows))

    def test_empty(self):
        self.assertIn("No items", render_board("Empty", [], self.root, self.output))


if __name__ == "__main__":
    unittest.main()
