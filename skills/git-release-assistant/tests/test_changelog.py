import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from changelog import compute_next_version, parse_commit, render_markdown


class TestChangelog(unittest.TestCase):
    def test_parse_conventional_commits(self):
        c1 = parse_commit("1234567890", "feat(auth): add token refresh")
        self.assertEqual(c1["type"], "feat")
        self.assertEqual(c1["scope"], "auth")
        self.assertFalse(c1["breaking"])

        c2 = parse_commit("abcdef1234", "fix!: drop legacy v1 endpoint")
        self.assertEqual(c2["type"], "fix")
        self.assertTrue(c2["breaking"])

    def test_semver_bumps(self):
        feat = [parse_commit("1111111", "feat: new parser")]
        fix = [parse_commit("2222222", "fix: edge case")]
        brk = [parse_commit("3333333", "feat!: rewrite schema")]

        self.assertEqual(compute_next_version("v0.1.0", fix), ("v0.1.1", "patch"))
        self.assertEqual(compute_next_version("v0.1.0", feat), ("v0.2.0", "minor"))
        self.assertEqual(compute_next_version("v0.1.0", brk), ("v1.0.0", "major"))

    def test_render_markdown(self):
        commits = [
            parse_commit("1111111", "feat(cli): add json flag"),
            parse_commit("2222222", "fix: handle empty tag"),
        ]
        md = render_markdown("v0.2.0", commits)
        self.assertIn("## v0.2.0", md)
        self.assertIn("### Features", md)
        self.assertIn("- **cli:** add json flag (`1111111`)", md)
        self.assertIn("### Fixes", md)


if __name__ == "__main__":
    unittest.main()
