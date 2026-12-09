#!/usr/bin/env python3
"""Regression checks for separate Mintlify catalogs per Codex plugin."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPECS = {
    "nestjs": {"label": "NestJS", "plugin": "nestjs-standards", "skills": 10, "hooks": 13},
    "react": {"label": "React", "plugin": "react-standards", "skills": 15, "hooks": 13},
    "angular": {"label": "Angular", "plugin": "angular-standards", "skills": 12, "hooks": 13},
}


class CatalogIsolationTests(unittest.TestCase):
    def test_navigation_has_clickable_expandable_plugin_groups(self):
        config = json.loads((ROOT / "docs.json").read_text(encoding="utf-8"))
        ia = next(tab for tab in config["navigation"]["tabs"] if tab.get("tab") == "IA")
        groups = [group for section in ia["groups"] for group in section["pages"]]
        self.assertEqual([group["group"] for group in groups], [item["label"] for item in SPECS.values()])
        for slug, spec in SPECS.items():
            label = spec["label"]
            group = next(x for x in groups if x["group"] == label)
            self.assertEqual(group.get("root"), "ia/" + slug)
            self.assertEqual(group.get("directory"), "card")
            self.assertEqual(group["pages"], ["ia/" + slug + "/skills", "ia/" + slug + "/hooks"])
            self.assertTrue((ROOT / "ia" / (slug + ".mdx")).is_file())

    def test_catalogs_are_independent(self):
        for slug, info in SPECS.items():
            with self.subTest(plugin=slug):
                root = ROOT / "ia" / slug
                for section, expected in (("skills", info["skills"]), ("hooks", info["hooks"])):
                    content = (root / (section + ".mdx")).read_text(encoding="utf-8")
                    self.assertIn(
                        ("Skills disponibles" if section == "skills" else "Hooks por evento")
                        + " (" + str(expected) + ")",
                        content,
                    )
                    cards = re.findall(r'<Card title="[^"]+" icon="[^"]+" href="([^"]+)"', content)
                    self.assertEqual(len(cards), expected)
                    self.assertTrue(all("/plugins/" + info["plugin"] + "/" in url for url in cards))
                intro = (ROOT / "ia" / (slug + ".mdx")).read_text(encoding="utf-8")
                self.assertIn("href=\"/ia/" + slug + "/skills\"", intro)
                self.assertIn("href=\"/ia/" + slug + "/hooks\"", intro)
                self.assertIn("erixcel/documentation", intro)

    def test_plugins_remain_independent(self):
        market = json.loads((ROOT / ".agents/plugins/marketplace.json").read_text())
        sources = {
            item["name"]: item["source"]["path"]
            for item in market["plugins"]
        }
        for info in SPECS.values():
            plugin = info["plugin"]
            self.assertEqual(sources[plugin], "./plugins/" + plugin)
            root = ROOT / "plugins" / plugin
            self.assertEqual(len(list((root / "skills").glob("*/SKILL.md"))), info["skills"])
            cfg = json.loads((root / "hooks/hooks.json").read_text())
            total = sum(len(group["hooks"]) for groups in cfg["hooks"].values() for group in groups)
            self.assertEqual(total, info["hooks"])

    def test_angular_skills_reference_distinct_published_guides(self):
        config = json.loads((ROOT / "docs.json").read_text(encoding="utf-8"))
        desarrollo = next(tab for tab in config["navigation"]["tabs"] if tab["tab"] == "Desarrollo")
        angular = next(group for group in desarrollo["groups"] if group["group"] == "Angular")

        def entries(group):
            for page in group["pages"]:
                if isinstance(page, str):
                    yield page
                else:
                    yield from entries(page)

        published = set(entries(angular))
        urls = set()
        for skill in (ROOT / "plugins/angular-standards/skills").glob("*/SKILL.md"):
            references = re.findall(
                r"https://docs\.erixcel\.com/(desarrollo/angular/[a-z0-9/-]+)",
                skill.read_text(encoding="utf-8"),
            )
            with self.subTest(skill=skill.parent.name):
                self.assertEqual(len(references), 1)
                path = references[0]
                self.assertIn(path, published)
                self.assertTrue((ROOT / (path + ".mdx")).is_file())
                self.assertNotIn(path, urls)
                urls.add(path)

    def test_legacy_urls_are_chooser_pages(self):
        for name in ("skills", "hooks"):
            content = (ROOT / "ia" / (name + ".mdx")).read_text(encoding="utf-8")
            for slug, info in SPECS.items():
                self.assertIn("/ia/" + slug + "/" + name, content)
                self.assertNotIn("/plugins/" + info["plugin"] + "/", content)


if __name__ == "__main__":
    unittest.main()
