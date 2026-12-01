#!/usr/bin/env python3
"""ADR の構文を機械的に点検し、直すべきかもしれない箇所の「候補」を出す。

見るのは構文だけ（メタデータの型、必須の節と順序、空の節、決定に紛れた
パスや言い切っていない語、推測の印、標準形式に残った無効化の欄、リンクや
URL、既存形式の状態の欄が指す後継のリンク切れ）。記録すべき粒度か、
根拠が十分か、捏造がないかといった意味の判断は SKILL.md の手順 6 で行う。
自動では直さない。

使い方:
  python3 check.py ADR.md [ADR.md ...]
  cat ADR.md | python3 check.py -
オプション:
  --json            結果を JSON で出す（採点・集計用）
  --max-decisions N 「決定」の箇条書きがこの数を超えたら候補にする（既定 4）
  --format F        standard / existing / auto（既定 auto）。手順 1 で形式が分かっていれば渡す。
                    auto は標準形式の節や front matter の欄から推定するが、必須の節が欠けると誤ることがある
"""

import argparse
import json
import os
import re
import sys

# 標準形式の節（日本語, 英語）。順序もこのとおり。
STANDARD_SECTIONS = [
    ("決定", "Decision", True),
    ("適用場面", "Applies When", True),
    ("判断根拠", "Rationale", True),
    ("採用しなかった案", "Rejected Options", False),
    ("受け入れたこと", "Accepted Trade-offs", False),
    ("決めていないこと", "Not Decided", False),
    ("確認方法", "Confirmation", False),
]
# 既存形式で「決定」に当たる見出し
DECISION_HEADINGS = {"決定", "decision", "decision outcome", "decisions"}

DECISION_WORDS = [
    ("言い切っていない", r"べき|望ましい|推奨|検討する", "「する／しない」で言い切れるか。従うかを読み手に委ねていないか"),
    ("言い切っていない", r"\bshould\b|\brecommended\b|\bpreferably\b", "State it plainly (e.g. 'Do: ...' / 'Do not: ...')"),
    ("範囲を超えうる全称", r"すべて|全て|常に|必ず|一切|絶対", "適用場面の内側に限られると読めるか"),
    ("範囲を超えうる全称", r"\b(?:all|always|every|never)\b", "Is this bounded by 'Applies When'?"),
]
PATH_RE = re.compile(
    r"`[^`\s]*(?:\w/|/\w|\w\.[A-Za-z0-9]{1,5}\b)[^`\s]*`"
    r"|(?<![\w/.])(?:\.{0,2}/)?(?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+"
    r"|(?<![\w/.])[\w-]+\.(?:ts|tsx|js|jsx|py|go|rs|rb|java|kt|cs|php|sql|ya?ml|json|toml|tf)\b"
)
# Next.js、Auth.js、Node.js のようなライブラリ名はパスとみなさない
LIBRARY_NAME_RE = re.compile(r"^`?[A-Z][A-Za-z]*\.js`?$")
LINE_REF_RE = re.compile(r"[\w./-]+\.[A-Za-z0-9]{1,5}:\d+(?:-\d+)?")
INFERRED_RE = re.compile(r"（推測）|\(推測\)|\(inferred\)", re.IGNORECASE)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
URL_RE = re.compile(r"\b(?:https?|ftp)://[^\s)>\]]+|\bwww\.[^\s)>\]]+", re.IGNORECASE)
# インラインリンク [x](target) と参照リンクの定義 [x]: target
MD_LINK_RE = re.compile(r"\]\(\s*<?([^)\s>]+)>?(?:\s+[\"'(][^)]*)?\)|^\s*\[[^\]]+\]:\s*<?(\S+?)>?(?:\s|$)")
REF_HINT = "ADR は単体で読めるように書く。要点を書き写し、出典は PR の説明かコミットメッセージに書く"
ADR_LINK_HINT = "標準形式ではほかの ADR にもリンクしない。古い ADR は削除されるのでリンクが切れる。以前の決定は「採用しなかった案」に書き写す"
RETIRE_KEYS = ("superseded_by", "deprecated_reason", "status", "invalidated")


def is_sibling_adr(target, path):
    """リンク先が同じディレクトリの ADR（.md）か。置き換え関係のリンクとして許す。"""
    t = target.split("#")[0]
    if not t.lower().endswith(".md") or re.match(r"^[a-z]+:", t, re.IGNORECASE):
        return False
    if path is None:
        return "/" not in t.lstrip("./") and not t.startswith("..")
    here = os.path.dirname(os.path.abspath(path))
    return os.path.dirname(os.path.normpath(os.path.join(here, t))) == here


def unquote(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def parse_front_matter(lines):
    """最小限の YAML（スカラー、ブロック配列、インライン配列）を読む。
    戻り値: (dict または None, 本文開始 index, エラーのリスト)"""
    if not lines or lines[0].strip() != "---":
        return None, 0, []
    fm, errors, key = {}, [], None
    for i in range(1, len(lines)):
        line = lines[i]
        if line.strip() == "---":
            return fm, i + 1, errors
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m_item = re.match(r"^\s+-\s+(.*)$", line)
        if m_item and key is not None:
            if not isinstance(fm.get(key), list):
                fm[key] = []
            fm[key].append(unquote(m_item.group(1)))
            continue
        m = re.match(r"^([A-Za-z][\w-]*)\s*:\s*(.*)$", line)
        if not m:
            errors.append((i + 1, f"front matter として読めない行: {line.strip()}"))
            continue
        key, raw = m.group(1), m.group(2).strip()
        if raw.startswith("[") and raw.endswith("]"):
            fm[key] = [unquote(x) for x in raw[1:-1].split(",") if x.strip()]
        elif raw == "":
            fm[key] = None  # 次行以降のブロック配列を待つ
        elif raw in ("true", "false"):
            fm[key] = raw == "true"
        else:
            fm[key] = unquote(raw)
    return None, 0, [(1, "front matter が閉じていない")]


def headings(lines, start):
    """(行番号, レベル, 見出し文字列) のリスト。コードブロック内は除く。"""
    out, fence = [], False
    for i in range(start, len(lines)):
        s = lines[i]
        if s.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*$", s)
        if m:
            out.append((i + 1, len(m.group(1)), m.group(2)))
    return out


def section_body(lines, hs, idx):
    """hs[idx] の見出しから次の同レベル以上の見出しまでの (行番号, 行)。"""
    ln, level, _ = hs[idx]
    end = len(lines)
    for ln2, level2, _ in hs[idx + 1:]:
        if level2 <= level:
            end = ln2 - 1
            break
    return [(n + 1, lines[n]) for n in range(ln, end)]


def check(text, path=None, max_decisions=4, fmt="auto"):
    lines = text.splitlines()
    results = []

    def add(lineno, cat, msg, snip=""):
        results.append({"line": lineno, "category": cat, "message": msg, "snippet": snip.strip()[:80]})

    fm, body_start, fm_errors = parse_front_matter(lines)
    for ln, msg in fm_errors:
        add(ln, "front matter", msg)

    hs = headings(lines, body_start)
    h2 = [(i, h) for i, h in enumerate(hs) if h[1] == 2]
    names = [h[2].strip() for _, h in h2]
    std_names = {n for ja, en, _ in STANDARD_SECTIONS for n in (ja, en.lower())}
    if fmt == "standard":
        is_standard = True
    elif fmt == "existing":
        is_standard = False
    else:
        # 標準形式の固有の節か、標準形式の front matter の欄（boundary / topics）があれば標準形式とみなす
        has_std_section = any(x in ("適用場面", "Applies When", "判断根拠", "Rationale") for x in names)
        has_std_fm = isinstance(fm, dict) and "boundary" in fm and "status" not in fm
        is_standard = has_std_section or has_std_fm

    # メタデータ（標準形式、または front matter を持つ既存形式）
    if fm is None:
        if is_standard:
            add(1, "front matter", "標準形式なのに front matter がない")
    else:
        if is_standard:
            for k in RETIRE_KEYS:
                if k in fm:
                    add(1, "無効化", f"標準形式は `{k}` を持たない。ADR ディレクトリの ADR はすべて有効で、置き換えた・廃止した ADR は削除する")
            if not fm.get("date"):
                add(1, "必須欄", "`date` がない")
            if not fm.get("topics"):
                add(1, "必須欄", "`topics` がない、または空")
            if "boundary" not in fm:
                add(1, "必須欄", "`boundary` がない")
        if fm.get("date") and not DATE_RE.match(str(fm["date"])):
            add(1, "型", f"`date` は YYYY-MM-DD（現在: {fm['date']}）")
        if "topics" in fm and fm["topics"] is not None and not isinstance(fm["topics"], list):
            add(1, "型", "`topics` は配列で書く（カンマ区切りの文字列ではなく）")
        if "topic" in fm:
            add(1, "型", "`topic` ではなく `topics`（配列）を使う")
        if "boundary" in fm and not isinstance(fm["boundary"], bool):
            add(1, "型", f"`boundary` は true / false（現在: {fm['boundary']}）")
        # 既存形式で古い ADR を状態付きで残す流儀のとき：後継のリンク切れ
        target = fm.get("superseded_by")
        status = str(fm.get("status") or "")
        if not target and re.match(r"(?i)superseded by", status) and "](" in status:
            target = status
        if target and path and not is_standard:
            t = re.sub(r"^.*\]\(([^)]+)\).*$", r"\1", str(target)).split("#")[0]
            if not re.match(r"^[a-z]+://", t):
                if not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), t))):
                    add(1, "リンク切れ", f"後継のリンク先がない: {t}")

    # 標準形式：必須の節、順序、空の節
    if is_standard:
        order = []
        for ja, en, required in STANDARD_SECTIONS:
            pos = next((k for k, n in enumerate(names) if n in (ja, en)), None)
            if pos is None and required:
                add(1, "必須の節", f"「{ja}」（{en}）の節がない")
            if pos is not None:
                order.append((pos, ja))
        if [p for p, _ in order] != sorted(p for p, _ in order):
            add(1, "節の順序", "節の順序が標準形式と違う（" + " → ".join(ja for ja, _, _ in STANDARD_SECTIONS) + "）")
        for i, h in h2:
            if not any(l.strip() for _, l in section_body(lines, hs, i)):
                add(h[0], "空の節", f"「{h[2]}」が空。中身がなければ節ごと省く")
        rat = next((i for i, h in h2 if h[2] in ("判断根拠", "Rationale")), None)
        if rat is not None:
            body = " ".join(l for _, l in section_body(lines, hs, rat))
            if not re.search(r"理由[：:]|Reason[：:]", body, re.IGNORECASE):
                add(hs[rat][0], "判断根拠", "「理由：」の箇条書きがない。採用した案がなぜ選ばれたかを書いたか")

    # 行番号付きのパス、推測の印、外部への参照（本文全体。front matter は対象外）
    fence = False
    for n in range(body_start, len(lines)):
        line = lines[n]
        if line.lstrip().startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        for m in LINE_REF_RE.finditer(line):
            add(n + 1, "行番号付きのパス", "行番号は次の編集で嘘になる", m.group(0))
        code_free = re.sub(r"`[^`]*`", "", line)
        url_spans = []
        for m in URL_RE.finditer(code_free):
            url_spans.append(m.span())
            add(n + 1, "外部への参照", REF_HINT, m.group(0))
        for m in MD_LINK_RE.finditer(code_free):
            target = m.group(1) or m.group(2)
            if any(a <= m.start(1 if m.group(1) else 2) < b for a, b in url_spans):
                continue  # URL として出し済み
            if target.startswith("#"):
                continue
            if is_sibling_adr(target, path):
                if is_standard:
                    add(n + 1, "ADR へのリンク", ADR_LINK_HINT, target)
                continue  # 既存形式では、状態の流儀に沿った後継へのリンクとして許す
            add(n + 1, "外部への参照", REF_HINT, target)
        if INFERRED_RE.search(line):
            add(n + 1, "推測の印", "ユーザーに確かめたか。確かめたら印を外す", line)

    # 「決定」節
    dec = next((i for i, h in enumerate(hs) if h[2].strip().lower() in DECISION_HEADINGS or h[2].strip() == "決定"), None)
    if dec is None:
        add(1, "決定の節", "「決定」に当たる見出し（## 決定 / ## Decision / ## Decision Outcome）が見つからない")
    else:
        bullets, fence = 0, False
        for lineno, line in section_body(lines, hs, dec):
            if line.lstrip().startswith("```"):
                fence = not fence
                continue
            if fence:
                continue
            if re.match(r"^#{1,6}\s", line):
                break  # 小見出し（MADR の Consequences など）は決定に含めない
            if re.match(r"^\s{0,1}[-*+]\s", line):
                bullets += 1
            for m in PATH_RE.finditer(line):
                if LIBRARY_NAME_RE.match(m.group(0)):
                    continue
                add(lineno, "決定の中のパス", "パスはリファクタで嘘になる。モジュール名や契約名で書けるか", m.group(0))
            for cat, pat, hint in DECISION_WORDS:
                if re.search(pat, line, re.IGNORECASE):
                    add(lineno, cat, hint, line)
        if bullets > max_decisions:
            add(hs[dec][0], "決定の数", f"決定の箇条書きが {bullets} 個ある。同じ一つの判断に属しているか")

    results.sort(key=lambda r: r["line"])
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="点検する ADR。- で標準入力")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-decisions", type=int, default=4)
    ap.add_argument("--format", choices=["auto", "standard", "existing"], default="auto")
    args = ap.parse_args()

    out = {}
    for f in args.files:
        if f == "-":
            text, path = sys.stdin.read(), None
        else:
            with open(f, encoding="utf-8") as fh:
                text, path = fh.read(), f
        out[f] = check(text, path, args.max_decisions, args.format)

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
        print("候補なし（意味の判断は SKILL.md の手順 6 で見直す）")


if __name__ == "__main__":
    main()
