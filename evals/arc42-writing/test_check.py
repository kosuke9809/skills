"""scripts/check.py の回帰テスト。実行: python3 evals/test_check.py"""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "arc42-writing", "scripts"))
from check import check

OK = ("# Release Platform アーキテクチャ\n\n"
      "## 導入と目標\n\nリリースを安全に公開する。\n\n"
      "## 制約\n\nGo で書く。\n\n"
      "## 解決方針\n\nC4 の `Runtime` ビューの Control Plane と Release Worker をキューでつなぐ。\n")

CONCEPT = ("# 監査\n\n"
           "## 規則\n\n- 承認のたびに監査イベントを Audit Writer に送る。\n\n"
           "## 現れる場所\n\n- Control Plane\n- Release Worker\n\n"
           "## 根拠\n\n- ADR 0002\n")


def cats(text):
    return {r["category"] for r in check(text)}


class T(unittest.TestCase):
    def test_clean_document_has_no_candidates(self):
        self.assertEqual(check(OK), [])

    def test_inferred_mark(self):
        self.assertIn("推測の印", cats(OK + "\n監査が必要（推測）。\n"))

    def test_inferred_mark_with_reason(self):
        self.assertIn("推測の印", cats(OK + "\n監査が必要（推測。ADR から）。\n"))
        self.assertIn("推測の印", cats(OK + "\nAudit is needed (inferred: from ADR).\n"))

    def test_forbidden_chapter(self):
        self.assertIn("書かない章", cats(OK + "\n## アーキテクチャ決定\n\nx\n"))

    def test_forbidden_chapter_english(self):
        self.assertIn("書かない章", cats(OK + "\n## Deployment View\n\nx\n"))

    def test_url_and_link_and_path(self):
        for extra in ["https://example.com を見る。", "[ADR](docs/adr/0001.md) を見る。", "`docs/c4/workspace.dsl` にある。"]:
            self.assertIn("参照", cats(OK + "\n" + extra + "\n"), extra)

    def test_view_key_not_path(self):
        self.assertNotIn("参照", cats(OK))

    def test_library_name_not_path(self):
        self.assertNotIn("参照", cats(OK + "\nNext.js を使う。\n"))

    def test_protocol_not_path(self):
        self.assertNotIn("参照", cats(OK + "\nHTTPS/JSON と TCP/IP で受ける。\n"))

    def test_empty_chapter(self):
        self.assertIn("空の章", cats(OK + "\n## リスクと技術的負債\n\n"))

    def test_only_subheadings_is_empty(self):
        self.assertIn("空の章", cats(OK + "\n## リスクと技術的負債\n\n### 監査\n\n"))

    def test_numbered_known_heading_reports_number_only(self):
        c = cats(OK.replace("## 制約", "## 2. 制約"))
        self.assertIn("章番号", c)
        self.assertNotIn("章名", c)

    def test_unknown_heading(self):
        self.assertIn("章名", cats(OK + "\n## 雑記\n\nx\n"))

    def test_order(self):
        swapped = OK.replace("## 制約\n\nGo で書く。\n\n", "") + "\n## 制約\n\nGo で書く。\n"
        self.assertIn("章の順序", cats(swapped))

    def test_glossary_chapter_in_arc42(self):
        c = cats(OK + "\n## 用語集\n\n| 用語 | 意味 |\n|---|---|\n| リリース | 公開の単位 |\n")
        self.assertIn("移す章", c)
        self.assertNotIn("章名", c)
        self.assertIn("移す章", cats(OK + "\n## 12. Glossary\n\nx\n"))

    def test_cross_cutting_chapter_in_arc42(self):
        c = cats(OK + "\n## 横断的な概念\n\nログは構造化して出す。\n")
        self.assertIn("移す章", c)
        self.assertNotIn("章名", c)
        self.assertIn("移す章", cats(OK + "\n## 8. Cross-cutting Concepts\n\nx\n"))

    def test_concept_file_clean(self):
        self.assertEqual(check(CONCEPT), [])
        self.assertEqual(check(CONCEPT, "docs/architecture/concepts/audit.md"), [])
        en = CONCEPT.replace("規則", "Rules").replace("現れる場所", "Where it applies").replace("根拠", "Rationale")
        self.assertEqual(check(en), [])

    def test_concept_rationale_optional(self):
        self.assertEqual(check(CONCEPT.split("## 根拠")[0]), [])

    def test_concept_missing_required(self):
        c = cats(CONCEPT.replace("## 現れる場所\n\n- Control Plane\n- Release Worker\n\n", ""))
        self.assertIn("節の不足", c)

    def test_concept_unknown_section_in_concepts_dir(self):
        c = {r["category"] for r in check(CONCEPT + "\n## 背景\n\nx\n", "docs/architecture/concepts/audit.md")}
        self.assertIn("節の名前", c)

    def test_concept_order_and_empty(self):
        swapped = "# 監査\n\n## 現れる場所\n\n- Control Plane\n\n## 規則\n\n- 送る。\n"
        self.assertIn("節の順序", cats(swapped))
        self.assertIn("空の節", cats("# 監査\n\n## 規則\n\n## 現れる場所\n\n- Control Plane\n"))

    def test_concept_too_many_rules(self):
        rules = "".join(f"- 規則 {i}。\n" for i in range(11))
        self.assertIn("規則の数", cats(CONCEPT.replace("- 承認のたびに監査イベントを Audit Writer に送る。\n", rules)))
        rules10 = "".join(f"- 規則 {i}。\n" for i in range(10))
        self.assertNotIn("規則の数", cats(CONCEPT.replace("- 承認のたびに監査イベントを Audit Writer に送る。\n", rules10)))

    def test_concept_line_checks(self):
        self.assertIn("推測の印", cats(CONCEPT + "\n- 送信は同期で行う（推測）。\n"))
        self.assertIn("参照", cats(CONCEPT.replace("- ADR 0002", "- `docs/adr/0002.md`")))

    def test_glossary_file_clean(self):
        g = "# 用語集\n\n| 用語 | 意味 |\n|---|---|\n| リリース | 公開の単位 |\n"
        self.assertEqual(check(g), [])
        self.assertEqual(check(g.replace("# 用語集", "# Glossary")), [])

    def test_glossary_file_line_checks(self):
        g = "# 用語集\n\n| 用語 | 意味 |\n|---|---|\n"
        self.assertIn("推測の印", cats(g + "| リリース | 公開の単位（推測） |\n"))
        self.assertIn("参照", cats(g + "| リリース | `internal/release/model.go` の型 |\n"))

    def test_code_block_ignored(self):
        self.assertEqual(check(OK + "\n```\n## アーキテクチャ決定\nhttps://example.com\n```\n"), [])


if __name__ == "__main__":
    unittest.main()
