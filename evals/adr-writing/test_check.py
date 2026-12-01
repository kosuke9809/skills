"""scripts/check.py の回帰テスト。実行: python3 evals/test_check.py"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "adr-writing", "scripts"))
from check import check

FM = "---\ndate: 2026-11-29\ntopics:\n  - auth\nboundary: false\n---\n"
DECISION_ONLY = FM + "# 認証を Auth.js で行う\n\n## 決定\n- する：Auth.js を使う。\n"
MADR = ("---\nstatus: accepted\ndate: 2024-06-18\n---\n# Use REST\n\n## Context and Problem Statement\n\nx\n\n"
        "## Decision Outcome\n\nChosen option: \"REST\", because y.\n\n* Services use REST.\n\n### Consequences\n\n* Good, a\n* Bad, b\n* Bad, c\n* Bad, d\n")


def missing_sections(results):
    return {r["message"] for r in results if r["category"] == "必須の節"}


class T(unittest.TestCase):
    def test_two_required_sections_missing_auto(self):
        msgs = missing_sections(check(DECISION_ONLY))
        self.assertTrue(any("適用場面" in m for m in msgs), msgs)
        self.assertTrue(any("判断根拠" in m for m in msgs), msgs)

    def test_two_required_sections_missing_explicit(self):
        msgs = missing_sections(check(DECISION_ONLY, fmt="standard"))
        self.assertEqual(len(msgs), 2, msgs)

    def test_madr_not_treated_as_standard(self):
        cats = {r["category"] for r in check(MADR)}
        self.assertNotIn("必須の節", cats)
        self.assertNotIn("決定の数", cats)  # Consequences の箇条書きは数えない

    def test_library_names_are_not_paths(self):
        text = FM + "# t\n\n## 決定\n- する：Auth.js と Next.js を使う。\n\n## 適用場面\n- x\n\n## 判断根拠\n- 理由：y\n"
        self.assertEqual([r for r in check(text) if r["category"] == "決定の中のパス"], [])

    def test_real_path_in_decision(self):
        text = FM + "# t\n\n## 決定\n- する：`src/auth.ts` に置く。\n\n## 適用場面\n- x\n\n## 判断根拠\n- 理由：y\n"
        self.assertTrue(any(r["category"] == "決定の中のパス" for r in check(text)))


    def test_external_references(self):
        base = FM + "# t\n\n## 決定\n- する：x\n\n## 適用場面\n- x\n\n## 判断根拠\n- 理由：y\n"
        refs = lambda text, path=None: [r["snippet"] for r in check(text, path) if r["category"] == "外部への参照"]
        self.assertEqual(refs(base + "- 詳細は https://example.com/rfc/12 を参照。\n"), ["https://example.com/rfc/12"])
        self.assertEqual(refs(base + "- [設計書](../design/auth.md) のとおり。\n"), ["../design/auth.md"])
        self.assertEqual(refs(base + "- [議事録](https://wiki.example.com/x) で合意。\n"), ["https://wiki.example.com/x"])
        self.assertEqual(refs(base + "[rfc]: ../rfc.md\n"), ["../rfc.md"])
        # コード中は許す
        self.assertEqual(refs(base + "- 確認：`curl https://localhost/health` が通る。\n"), [])
        self.assertEqual(refs(base + "```\nhttps://example.com\n```\n"), [])

    def test_sibling_adr_resolved_by_path(self):
        base = FM + "# t\n\n## 決定\n- する：x\n\n## 適用場面\n- x\n\n## 判断根拠\n- 理由：y\n"
        refs = lambda text: [r["snippet"] for r in check(text, "docs/adr/2026-12-01-new.md") if r["category"] == "外部への参照"]
        self.assertEqual(refs(base + "- [旧](./2026-01-01-old.md)\n"), [])
        self.assertEqual(refs(base + "- [README](../README.md)\n"), ["../README.md"])

    def test_standard_links_to_other_adrs(self):
        base = FM + "# t\n\n## 決定\n- する：x\n\n## 適用場面\n- x\n\n## 判断根拠\n- 理由：y\n"
        cats = [r["category"] for r in check(base + "- 置き換え：[旧 ADR](2026-01-01-old.md)\n")]
        self.assertIn("ADR へのリンク", cats)
        # 既存形式（状態で残す流儀）では後継へのリンクを許す
        madr = MADR + "\nSee [new](0004-new.md).\n"
        self.assertNotIn("ADR へのリンク", [r["category"] for r in check(madr, fmt="existing")])

    def test_standard_has_no_retire_keys(self):
        retired = FM.replace("boundary: false", "boundary: false\nsuperseded_by: 2026-12-01-new.md") + "# t\n\n## 決定\n- する：x\n\n## 適用場面\n- x\n\n## 判断根拠\n- 理由：y\n"
        self.assertIn("無効化", [r["category"] for r in check(retired)])

    def test_existing_status_successor_link(self):
        fix = os.path.join(os.path.dirname(__file__), "files", "madr-history", "docs", "decisions", "0001-use-rabbitmq-for-domain-events.md")
        with open(fix, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("リンク切れ", [r["category"] for r in check(text, fix, fmt="existing")])
        broken = text.replace("0003-use-kafka-for-domain-events.md", "0009-missing.md")
        self.assertIn("リンク切れ", [r["category"] for r in check(broken, fix, fmt="existing")])


if __name__ == "__main__":
    unittest.main()
