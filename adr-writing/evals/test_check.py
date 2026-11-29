"""scripts/check.py の回帰テスト。実行: python3 evals/test_check.py"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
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


if __name__ == "__main__":
    unittest.main()
