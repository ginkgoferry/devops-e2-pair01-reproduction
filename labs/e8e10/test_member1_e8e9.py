import tempfile
import unittest
from pathlib import Path

from labs.e8e10.lab import fixture, patch, scan


class Member1E8E9Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_redundant_only_report_produces_no_patch(self):
        project = self.root / "rd-only"
        fixture(project)
        report = scan(project)
        report["findings"] = [item for item in report["findings"] if item["type"] == "REDUNDANT"]
        before = (project / "Makefile").read_bytes()

        diff, plan = patch(project, report)

        self.assertEqual(diff, "")
        self.assertEqual(plan, [])
        self.assertEqual((project / "Makefile").read_bytes(), before)

    def test_e8_patch_only_adds_missing_edge_and_keeps_recipe_and_rd(self):
        project = self.root / "e8-baseline"
        fixture(project)
        before = (project / "Makefile").read_bytes()
        report = scan(project)

        diff, plan = patch(project, report)

        self.assertEqual([item["style"] for item in plan], ["direct"])
        self.assertIn("+main.o: main.c unused.h config.h\n", diff)
        self.assertNotIn("-\tgcc", diff)
        self.assertEqual((project / "Makefile").read_bytes(), before)
        self.assertEqual({item["dependency"] for item in report["findings"] if item["type"] == "REDUNDANT"}, {"unused.h"})

    def test_e9_direct_and_mixed_preserve_other_rules_and_source(self):
        for style in ("direct", "mixed"):
            with self.subTest(style=style):
                project = self.root / style
                fixture(project, style)
                before = (project / "Makefile").read_bytes()
                original = before.decode()
                report = scan(project)

                diff, plan = patch(project, report)

                self.assertEqual([item["style"] for item in plan], [style])
                self.assertIn("helper.o: helper.c", original)
                self.assertIn("gcc $(CFLAGS) -c helper.c -o helper.o", original)
                self.assertNotIn("-\tgcc", diff)
                if style == "direct":
                    self.assertIn("+main.o: main.c unused.h config.h", diff)
                else:
                    self.assertIn("HEADERS = unused.h", original)
                    self.assertIn("+main.o: main.c $(HEADERS) config.h", diff)
                    self.assertNotIn("-HEADERS = unused.h", diff)
                self.assertEqual((project / "Makefile").read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
