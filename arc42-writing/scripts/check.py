#!/usr/bin/env python3
"""arc42 文書、横断的な概念のファイル、用語集の構文を機械的に点検し、
直すべきかもしれない箇所の「候補」を出す。

見るのは構文だけ。
- arc42 文書：推測の印の残り、書かない章、arc42 の中の横断的な概念や用語集の章、
  パスや URL による参照、空の章、見出しの章番号、決まった章名と並び順。
- 概念のファイル（concepts ディレクトリの中、または節が「規則」などだけのもの）：
  推測の印、参照、節の名前と並び、必須の節、空の節、規則の数。
- 用語集（最初の見出しが「# 用語集」か「# Glossary」）：推測の印と参照だけ。C4・ADR の書き写しがないか、
決定していない方針が混ざっていないかといった意味の判断は SKILL.md の手順で行う。
自動では直さない。候補は誤りとは限らない。

使い方:
  python3 check.py ARC42.md [concepts/*.md ...] [GLOSSARY.md]
  cat ARC42.md | python3 check.py -
オプション:
  --json   結果を JSON で出す（採点・集計用）
"""

import argparse
import json
import re
import sys

# 書く章（日本語, 英語）。並びは arc42 の順。
CHAPTERS = [
    ("導入と目標", "Introduction and Goals"),
    ("制約", "Architecture Constraints"),
    ("解決方針", "Solution Strategy"),
    ("実行時シナリオ", "Runtime View"),
    ("品質シナリオ", "Quality Requirements"),
    ("リスクと技術的負債", "Risks and Technical Debts"),
]
# arc42 の章にせず、別のファイルに書く章
MOVED = {
    "横断的な概念": "概念のファイル", "cross-cutting concepts": "概念のファイル",
    "用語集": "用語集のファイル", "glossary": "用語集のファイル",
}
GLOSSARY_TITLES = {"用語集", "glossary"}
# 書かない章と、その持ち主
FORBIDDEN = {
    "コンテキストとスコープ": "C4", "context and scope": "C4",
    "構成要素": "C4", "ビルディングブロックビュー": "C4", "building block view": "C4",
    "デプロイ": "C4", "デプロイメントビュー": "C4", "deployment view": "C4",
    "アーキテクチャ決定": "ADR", "architecture decisions": "ADR",
}
CHAPTER_INDEX = {n.lower(): i for i, pair in enumerate(CHAPTERS) for n in pair}

# 概念のファイルの節（日本語, 英語, 必須か）。並びはこの順。
CONCEPT_SECTIONS = [
    ("規則", "Rules", True),
    ("現れる場所", "Where it applies", True),
    ("根拠", "Rationale", False),
]
CONCEPT_INDEX = {n.lower(): i for i, (ja, en, _) in enumerate(CONCEPT_SECTIONS) for n in (ja, en)}
MAX_RULES = 10
LIST_ITEM_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+")

NUMBER_RE = re.compile(r"^(?:\d+[.)]?\s+|第\d+章\s*)")
# 理由を添えた形（「（推測。〜）」「(inferred: ...)」）も拾う
INFERRED_RE = re.compile(r"[（(]\s*推測|\(\s*inferred\b", re.IGNORECASE)
URL_RE = re.compile(r"https?://\S+")
LINK_RE = re.compile(r"\[[^\]]+\]\([^)]+\)")
# ファイルパスらしい文字列（バッククォート内のパス、ディレクトリ区切り、拡張子付きのファイル名）
PATH_RE = re.compile(
    r"`[^`\s]*(?:\w/|/\w|\w\.[A-Za-z0-9]{1,5}\b)[^`\s]*`"
    r"|(?<![\w/.])(?:\.{0,2}/)?(?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+"
    r"|(?<![\w/.])[\w-]+\.(?:ts|tsx|js|jsx|py|go|rs|rb|java|kt|cs|php|sql|ya?ml|json|toml|tf)\b"
)
# Next.js、Auth.js、Node.js のようなライブラリ名はパスとみなさない
LIBRARY_NAME_RE = re.compile(r"^`?[A-Z][A-Za-z]*\.js`?$")
# HTTPS/JSON、TCP/IP のような大文字の通信方式の並びはパスとみなさない
PROTOCOL_RE = re.compile(r"^[A-Z0-9]+(?:/[A-Z0-9.]+)+$")


def is_path(token):
    return not (LIBRARY_NAME_RE.match(token) or PROTOCOL_RE.match(token))


def check(text, path=None):
    lines = text.splitlines()
    results = []
    first = next((l for l in lines if l.strip()), "")
    tm = re.match(r"^#\s+(.*?)\s*$", first)
    is_glossary = bool(tm) and tm.group(1).lower() in GLOSSARY_TITLES

    def add(lineno, cat, msg, snip=""):
        results.append({"line": lineno, "category": cat, "message": msg, "snippet": snip.strip()[:80]})

    # 見出しと本文の行を、コードブロックの外と中に分ける
    chapters = []  # [行番号, 見出し, 本文があるか]
    fence = False
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            fence = not fence
            if chapters:
                chapters[-1][2] = True
            continue
        if fence:
            if chapters and line.strip():
                chapters[-1][2] = True
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", line)
        if m:
            if len(m.group(1)) == 2:
                chapters.append([n, m.group(2), False])
            continue
        if chapters and line.strip():
            chapters[-1][2] = True
        if INFERRED_RE.search(line):
            add(n, "推測の印", "推測のまま残っている。ユーザーに確かめ、印を外すか直すか消す", line)
        for rx in (URL_RE, LINK_RE):
            for mm in rx.finditer(line):
                add(n, "参照", "URL やリンクを書かない。ビューのキー、要素名、ADR の番号や題名で名指しする", mm.group(0))
        for mm in PATH_RE.finditer(line):
            if is_path(mm.group(0)) and not URL_RE.search(line[max(0, mm.start() - 8):mm.end()]):
                add(n, "参照", "ファイルのパスを書かない", mm.group(0))

    if is_glossary:
        results.sort(key=lambda r: r["line"])
        return results

    in_concepts_dir = bool(path) and "concepts" in re.split(r"[\\/]", path)[:-1]
    names = [NUMBER_RE.sub("", h).strip().lower() for _, h, _ in chapters]
    if in_concepts_dir or (names and all(n in CONCEPT_INDEX for n in names)):
        check_concept(lines, chapters, add)
        results.sort(key=lambda r: r["line"])
        return results

    last = -1
    for n, heading, has_body in chapters:
        name = heading
        nm = NUMBER_RE.match(name)
        if nm:
            add(n, "章番号", "見出しに章番号を付けない（章名だけにする）", heading)
            name = name[nm.end():].strip()
        key = name.lower()
        if key in FORBIDDEN:
            add(n, "書かない章", f"この章は {FORBIDDEN[key]} の持ち物。新しく書かない（既存なら消さずに報告で整理を提案する）", heading)
        elif key in MOVED:
            add(n, "移す章", f"{MOVED[key]}に書く。新しく作らない（既存なら消さずに報告で移動を提案する）", heading)
        elif key not in CHAPTER_INDEX:
            add(n, "章名", "決まった章名に合わない：" + "／".join(ja for ja, _ in CHAPTERS), heading)
        else:
            idx = CHAPTER_INDEX[key]
            if idx < last:
                add(n, "章の順序", "arc42 の順に並べる：" + "／".join(ja for ja, _ in CHAPTERS), heading)
            last = max(last, idx)
        if not has_body:
            add(n, "空の章", "本文がない。中身がなければ章ごと省く", heading)

    results.sort(key=lambda r: r["line"])
    return results


def check_concept(lines, sections, add):
    """概念のファイルの節を点検する。sections は [行番号, 見出し, 本文があるか]。"""
    last = -1
    seen = set()
    for i, (n, heading, has_body) in enumerate(sections):
        name = heading
        nm = NUMBER_RE.match(name)
        if nm:
            add(n, "章番号", "見出しに番号を付けない（節の名前だけにする）", heading)
            name = name[nm.end():].strip()
        key = name.lower()
        if key not in CONCEPT_INDEX:
            add(n, "節の名前", "概念のファイルの節は次だけ：" + "／".join(ja for ja, _, _ in CONCEPT_SECTIONS), heading)
            continue
        idx = CONCEPT_INDEX[key]
        seen.add(idx)
        if idx < last:
            add(n, "節の順序", "次の順に並べる：" + "／".join(ja for ja, _, _ in CONCEPT_SECTIONS), heading)
        last = max(last, idx)
        if not has_body:
            add(n, "空の節", "本文がない。規則や場所がなければ節ごと（規則がなければファイルごと）省く", heading)
        if idx == 0:
            end = sections[i + 1][0] - 1 if i + 1 < len(sections) else len(lines)
            count = sum(1 for l in lines[n:end] if LIST_ITEM_RE.match(l))
            if count > MAX_RULES:
                add(n, "規則の数", f"規則が {count} 個ある。{MAX_RULES} 個を超えたら、ファイルを分けることを報告で提案する", heading)
    for idx, (ja, _, required) in enumerate(CONCEPT_SECTIONS):
        if required and idx not in seen:
            add(1, "節の不足", f"「{ja}」の節がない")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="点検する arc42 文書、概念のファイル、用語集。- で標準入力")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    out = {}
    for f in args.files:
        if f == "-":
            text = sys.stdin.read()
        else:
            with open(f, encoding="utf-8") as fh:
                text = fh.read()
        out[f] = check(text, None if f == "-" else f)

    if args.json:
        json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
        print()
        return
    total = 0
    for f, results in out.items():
        for r in results:
            total += 1
            snip = f"  「{r['snippet']}」" if r["snippet"] else ""
            print(f"{f}:{r['line']}: [{r['category']}] {r['message']}{snip}")
    if total == 0:
        print("候補なし（意味の判断は SKILL.md の手順で見直す）")


if __name__ == "__main__":
    main()
