import unittest

from changelog import release_notes
from markdown import Stop


SHOT = '  <img src="docs/media/steps/example.webp" alt="A result" width="280">'
WEB = '  <!-- ![A detail](docs/media/steps/detail.webp "Caption") -->'


class GitHubNotes(unittest.TestCase):
    def notes(self, section):
        return release_notes(f"# Changelog\n\n## 9.9.9\n\n{section}\n\n## 9.9.8\n\n- Old.\n", "9.9.9", "example/lx1")

    def test_text_comes_first_and_links_point_to_its_tag(self):
        notes = self.notes(f"- First. [Full picture](docs/media/steps/example.webp)\n\n{SHOT}\n\n- Second.\n\n{WEB}\n")
        base = "https://raw.githubusercontent.com/example/lx1/v9.9.9/docs/media/steps/example.webp"
        self.assertEqual(notes, f'- First. [Full picture]({base})\n\n- Second.\n\n### Highlights in pictures\n\n'
                                f'<img src="{base}" alt="A result" width="280">\n')

    def test_at_most_three_pictures_go_to_github(self):
        self.assertEqual(self.notes("- A change.\n\n" + "\n\n".join([SHOT, WEB] * 3)).count("<img"), 3)
        with self.assertRaisesRegex(Stop, r"CHANGELOG\.md:\d+ \(9\.9\.9\): keep at most 3 pictures"):
            self.notes("- A change.\n\n" + "\n\n".join([SHOT] * 4))

    def test_width_is_required(self):
        for shot in (SHOT.replace("280", "281"), SHOT.replace(' width="280"', ""), WEB[7:-4]):
            with self.subTest(shot=shot), self.assertRaisesRegex(Stop, 'width="280"'):
                self.notes("- A change.\n\n" + shot)

    def test_a_caption_or_alt_text_does_not_count_as_a_description(self):
        for shot in (SHOT, WEB):
            with self.subTest(shot=shot), self.assertRaisesRegex(Stop, "text description"):
                self.notes("- " + shot.strip())
            with self.subTest(standalone=shot), self.assertRaisesRegex(Stop, "below a bullet"):
                self.notes(shot)

    def test_missing_and_empty_versions_fail(self):
        with self.assertRaisesRegex(Stop, "add release notes under ## 9.9.9"):
            release_notes("# Changelog\n", "9.9.9", "example/lx1")
        with self.assertRaisesRegex(Stop, "write what changed under ## 9.9.9"):
            self.notes("")
