"""Validate the documented rules using synthetic, spoiler-free examples only."""

import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
RULES = json.loads((ROOT / "cleanup-rules.json").read_text(encoding="utf-8"))


def clean(text):
    for rule in RULES:
        flags = 0 if rule.get("case-sensitive", False) else re.IGNORECASE
        text = re.sub(rule["key"], rule["value"], text, flags=flags)
    return text


class CleanupTests(unittest.TestCase):
    def test_reference_uses_two_regex_rules(self):
        self.assertEqual(len(RULES), 2)
        self.assertTrue(all(rule["regex"] for rule in RULES))
        self.assertEqual(RULES[1]["value"], "")

    def test_documented_synthetic_example(self):
        self.assertEqual(
            clean("@話者@今日は$[日本語$/にほんご$]です。"),
            "今日は日本語です。",
        )

    def test_plain_japanese_is_unchanged(self):
        text = "今日はいい天気です。"
        self.assertEqual(clean(text), text)

    def test_multiple_ruby_groups_keep_base_text(self):
        self.assertEqual(
            clean("$[山$/やま$]と$[川$/かわ$]。"),
            "山と川。",
        )

    def test_tag_cleanup_preserves_line_breaks(self):
        self.assertEqual(clean("@話者@一行目。\n二行目。"), "一行目。\n二行目。")

    def test_kanji_and_empty_input_are_not_filtered(self):
        self.assertEqual(clean("日本語"), "日本語")
        self.assertEqual(clean(""), "")

    def test_cleanup_is_not_a_language_filter(self):
        text = "普通文本。"
        self.assertEqual(clean(text), text)


if __name__ == "__main__":
    unittest.main()
