#!/usr/bin/env python3
"""日本語の原稿から、読者に補わせやすい表現の「候補」を機械的に拾う。

自動では直さない。出力は候補の一覧であり、各候補を直すかどうかは
SKILL.md の規則（外して情報が減るか、読者が一通りに読めるか）で判断する。

使い方:
  python3 check.py FILE [FILE ...]
  cat draft.md | python3 check.py -
オプション:
  --json          結果を JSON で出す（採点・集計用）
  --ignore-kagi   「」の中を点検しない（原文の引用を含む講評などで使う）
  --skip-quotes   引用ブロック（> で始まる行）を点検しない
  --max-len N     長い文とみなす文字数（既定 100）
"""

import argparse
import json
import re
import sys
from collections import Counter

# ---------------------------------------------------------------------------
# 語句の候補。(カテゴリ, 正規表現, 判断の手がかり)
# ---------------------------------------------------------------------------
PATTERNS = [
    # 語の選び方
    ("曖昧な語", r"静かに", "何を意味するか（徐々に、気付かれないうちに等）に言い換えられるか"),
    ("曖昧な語", r"刺さ(?:る|った|り|らない)", "共感・納得・耳が痛い等、確認できた反応に言い換えられるか"),
    ("曖昧な語", r"効(?:く|いて|いた|かない|いてくる|きます)", "何がどう改善・減少・増加するかを書けるか"),
    ("曖昧な語", r"(?:溶け|腐(?:る|っ)|育て(?:る|た|て)|持ち帰)", "比喩的な用法なら具体的な動詞に言い換えられるか"),
    ("定着していない組み合わせ", r"(?:事故|穴)を踏|事故の正体|一文に落ち|種が割れ", "日本語で定着した言い方に直す"),
    ("直訳語", r"API ?契約", "「API の仕様」など日本語で通じる語にする"),
    # 文と文のつながり
    ("抽象的な指示語", r"(?:その|この)(?:前提|構造|仕組み|本質|考え方)", "指す内容が前の文から取り出せるか"),
    ("参照先のない予告", r"後(?:で|ほど)(?:効|重要|生き|役に立)", "その場で関係を書くか、参照先を示す"),
    # 演出
    ("偽の訂正", r"単なる[^。]{0,20}ではな|にとどまらず|ではない[——―]", "Aと誤解する読者が実際にいるか。外しても情報が残るか"),
    ("深刻さの演出", r"致命的|重大な|深刻な", "誰の作業が増え、何ができなくなるかを書けるか"),
    ("最上級", r"(?:いちばん|一番)(?:怖|効|大事|重要|厄介|危険)", "何と比べ、どの基準でそうなのかを書けるか"),
    ("宣言・態度表明", r"結論から言|正直に言|率直に言|忖度せず|冷静に考え|事実だけを書|ここが(?:重要|本質|ポイント)|重要なのは", "宣言を外し、理由や中身を書く"),
    ("読者の反応の台本", r"人は安心|あるある|誰かに話したく|と思ったかもしれ|と感じたかもしれ", "読者の感じ方を決めつけていないか"),
    ("失敗の物語", r"転機が訪れ|静かに壊れ|そこで初めて気付", "観察・推測・否定の関係で書けるか"),
    # AI の文章に多い定型句
    ("定型句", r"正面から|真摯に向き合", "姿勢の宣言を外して中身を書く"),
    ("定型句", r"不可欠|核心的|鍵となる|根本的な|多角的|包括的|総合的に", "何がどう重要かを書けるか"),
    ("定型句", r"掘り下げ|深掘り|言語化", "何をどう書いたかを書けるか"),
    ("定型句", r"に他ならない|という側面から|の観点から|と言えるだろう", "外して情報が減るか"),
    ("強調語", r"非常に|極めて|大いに|劇的に|大幅に", "数値や具体的な変化に置き換えられるか"),
    # 敬語
    ("二重敬語", r"おっしゃられ|ご覧になられ|お見えになられ|お召し上がりになられ|お越しになられ|拝見させていただ", "一つの敬語に直す"),
    ("させていただく", r"させていただ", "相手の許可を受け、自分側が恩恵を受ける行為か。そうでなければ「いたします」"),
]

# イ形容詞＋です。ナ形容詞で「い」で終わる語は除外する。
I_ADJ_DESU = re.compile(r"([一-龥ぁ-ん]{0,4}い)です(?=[。、！？!?\s]|$)")
NA_ADJ_ENDING_I = ("幸い", "嫌い", "きれい", "綺麗", "大嫌い", "同い")
# 「い」で終わる名詞（イ形容詞と誤認しやすいもの）
NOUN_ENDING_I = ("違い", "間違い", "扱い", "願い", "思い", "争い", "戦い", "狙い", "支払い",
                 "付き合い", "話し合い", "気遣い", "勢い", "匂い", "味わい", "賑わい", "迷い",
                 "誓い", "占い", "住まい", "見舞い", "計らい", "振る舞い", "手伝い", "お祝い", "類い")

DESU_MASU_END = re.compile(r"(?:です|ます|ました|でした|ません|でしょう|ください)[。！？!?」]?$")
DA_END = re.compile(r"(?:だ|である|だった|であった|ない|た|る|う)[。！？!?」]?$")

DASH = re.compile(r"[—―]{1,2}")
BOLD = re.compile(r"\*\*[^*\n]+?\*\*")
EXCLAIM = re.compile(r"[！!](?![=\[])")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"`[^`\n]*`")
# URL は ASCII の範囲で切る（直後に続く和文を巻き込まない）
URL = re.compile(r"https?://[!-~]+")
CONNECTIVE_HEAD = re.compile(r"^(?:しかし|だが|ただ|ただし|ところが|けれども|一方|そのため|だから|したがって|つまり|すると|それで|それなら|では|なお|また|さらに|まず|次に|最後に|例えば|たとえば|実際|むしろ|それでも|そこで|ゆえに|このため|その結果)")
CONNECTIVE_PARTICLE = re.compile(r"(?:ので|から|ため|けれど|のに|ても|でも|なら|たら|れば|ければ|が、|て、|し、)")
HEDGE = re.compile(r"(?:こと|場合)(?:が|も)ある")


def mask(text, pattern):
    """マッチ部分を同じ長さの空白に置き換え、列位置を保つ。"""
    return pattern.sub(lambda m: " " * len(m.group(0)), text)


def mask_kagi(lines):
    """「」の中身を、入れ子や行をまたぐ場合も含めて空白にする。"""
    out, depth = [], 0
    for line in lines:
        chars = []
        for ch in line:
            if ch == "「":
                depth += 1
                chars.append(" ")
            elif ch == "」" and depth > 0:
                depth -= 1
                chars.append(" ")
            else:
                chars.append(" " if depth > 0 else ch)
        out.append("".join(chars))
    return out


def preprocess(lines, ignore_kagi, skip_quotes):
    """コードブロック・インラインコード・URL などを空白にした行を返す。"""
    out = []
    fence = None  # (記号, 個数)
    for line in lines:
        m = FENCE.match(line)
        if fence is None and m:
            fence = (m.group(1)[0], len(m.group(1)))
            out.append("")
            continue
        if fence is not None:
            # 同じ記号が開始時以上の個数で並び、後ろが空白だけの行で閉じる
            if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= fence[1] and not m.group(2).strip():
                fence = None
            out.append("")
            continue
        if skip_quotes and line.lstrip().startswith(">"):
            out.append("")
            continue
        s = mask(line, INLINE_CODE)
        s = mask(s, URL)
        out.append(s)
    if ignore_kagi:
        out = mask_kagi(out)
    return out


def visible_len(text):
    """空白（点検から外した部分を含む）を除いた文字数。"""
    return len(re.sub(r"\s", "", text))


def snippet(line, start, end, width=12):
    a = max(0, start - width)
    b = min(len(line), end + width)
    return line[a:b].strip()


LIST_ITEM = re.compile(r"^(?:[-*+]|\d+\.)\s+")


def split_sentences(text):
    """「。」「！」「？」で文に分ける。（行番号, 文, 地の文か）のリスト。

    地の文は、段落内の改行をつないでから文に分ける（折り返し位置で判定が変わらないように）。
    行番号は文の始まる行。箇条書き・表の行は一行ずつ扱い、「地の文ではない」印を付ける。
    空行や見出しは段落の区切りとして None を挟む。
    """
    result = []
    buf, owners = [], []  # 段落の文字列と、各文字の行番号

    def emit(chars, line_of, is_body):
        joined = "".join(chars)
        for m in re.finditer(r"[^。！？!?]+[。！？!?」]*", joined):
            sent = m.group(0)
            stripped = sent.strip()
            if not stripped:
                continue
            offset = m.start() + (len(sent) - len(sent.lstrip()))
            result.append((line_of[offset], stripped, is_body))

    def flush():
        if buf:
            emit(buf, owners, True)
            buf.clear(); owners.clear()

    for lineno, line in text:
        body = line.strip()
        if not body or HEADING.match(body):
            flush()
            result.append(None)
            continue
        if LIST_ITEM.match(body) or body.startswith("|"):
            flush()
            item = LIST_ITEM.sub("", body)
            emit(list(item), [lineno] * len(item), False)
            continue
        body = body.lstrip("> ").strip()
        buf.extend(body)
        owners.extend([lineno] * len(body))
    flush()
    return result


def check(text, ignore_kagi=False, skip_quotes=False, max_len=100):
    raw = text.splitlines()
    lines = preprocess(raw, ignore_kagi, skip_quotes)
    findings = []

    def add(lineno, cat, msg, snip):
        findings.append({"line": lineno, "category": cat, "hint": msg, "text": snip})

    # 語句
    for i, line in enumerate(lines, 1):
        if not line.strip():
            continue
        for cat, pat, hint in PATTERNS:
            for m in re.finditer(pat, line):
                add(i, cat, hint, snippet(line, m.start(), m.end()))
        for m in DASH.finditer(line):
            add(i, "ダッシュ", "前後が対比・理由・補足のどれかを言葉で示す（文芸的な文章は別）", snippet(line, m.start(), m.end()))
        for m in EXCLAIM.finditer(line):
            add(i, "感嘆符", "議論や場面の山場か", snippet(line, m.start(), m.end()))
        for m in I_ADJ_DESU.finditer(line):
            word = m.group(1)
            if word.endswith(NA_ADJ_ENDING_I) or word.endswith(NOUN_ENDING_I) or (word.endswith("ない") and len(word) <= 2):
                continue
            add(i, "イ形容詞＋です", "文が前後から孤立していないか。前後ごと書き直せるか", snippet(line, m.start(), m.end()))

    # 見出し
    for i, line in enumerate(lines, 1):
        m = HEADING.match(line.strip())
        if not m:
            continue
        title = m.group(2)
        if "、" in title:
            add(i, "見出しの読点", "読点がなくても読めるなら外す", title)
        if re.search(r"[：:]|[（(][^）)]+[）)]", title):
            add(i, "見出しの複数の役割", "コロンや括弧で役割を詰めていないか", title)
        if re.search(r"再定義|本質|夢|完全(?:ガイド|解説|版)|徹底|決定版|とは何か[：:]", title):
            add(i, "題名・見出しの誇張", "中身を示さず大きく見せる語や型を使っていないか", title)
        if title.endswith("。"):
            add(i, "見出しが文", "結論を言い切る見出しになっていないか", title)

    # 太字（見出しで区切った節ごと）
    section_start, bold_count, bold_lines = 1, 0, []
    def flush(end_line):
        if bold_count > 2:
            add(section_start, "太字の多用", f"この節に太字が {bold_count} 箇所（行 {', '.join(map(str, bold_lines[:6]))}）。要所に絞れるか", "")
    for i, line in enumerate(lines, 1):
        if HEADING.match(line.strip()):
            flush(i)
            section_start, bold_count, bold_lines = i, 0, []
            continue
        n = len(BOLD.findall(line))
        if n:
            bold_count += n
            bold_lines.append(i)
    flush(len(lines))

    # 文単位
    sentences = split_sentences(enumerate(lines, 1))
    desu, da = [], []
    for item in sentences:
        if item is None:
            continue
        lineno, sent, is_body = item
        plain = sent.rstrip("」")
        n = visible_len(plain)
        if n > max_len:
            add(lineno, "長い文", f"{n} 文字。意味の切れ目で分けられるか", plain.strip()[:40] + "…")
        if plain.count("、") >= 4:
            add(lineno, "読点の多い文", f"読点 {plain.count('、')} 個。文を分けるか、修飾の順序を変えられるか", plain.strip()[:40] + "…")
        if not is_body:
            continue  # 箇条書き・表は文体の集計に入れない
        if DESU_MASU_END.search(plain):
            desu.append(lineno)
        elif DA_END.search(plain):
            da.append(lineno)
    total = len(desu) + len(da)
    if total >= 5:
        minority, label = (da, "だ・である調") if len(da) < len(desu) else (desu, "です・ます調")
        if len(minority) >= 2 and len(minority) / total >= 0.1:
            add(minority[0], "文体の混在", f"{label}の文が {len(minority)}/{total} 文（行 {', '.join(map(str, minority[:6]))}）。箇条書きや引用でなければ揃える", "")

    # 地の文の連なり（段落内）: 短い文の並置、同じ文末の連続
    run_short, run_end, prev_end = [], [], None
    def flush_short():
        if len(run_short) >= 4:
            add(run_short[0], "短い文の並置", f"関係語のない短い文が {len(run_short)} 文続く（行 {', '.join(map(str, sorted(set(run_short))))}）。逆接・因果・条件の関係があれば示す。独立した事実の並びならそのままでよい", "")
    def flush_end():
        if len(run_end) >= 3:
            add(run_end[0], "同じ文末の連続", f"「〜{prev_end}。」で終わる文が {len(run_end)} 文続く（行 {', '.join(map(str, sorted(set(run_end))))}）。関係があるのに切っていないか", "")
    for item in sentences + [None]:
        if item is None or not item[2]:
            flush_short(); flush_end()
            run_short, run_end, prev_end = [], [], None
            continue
        lineno, sent, _ = item
        plain = sent.rstrip("」").rstrip("。！？!?")
        # 短い文で、接続詞で始まらず、接続助詞も含まない
        if visible_len(plain) <= 30 and not CONNECTIVE_HEAD.match(plain.strip()) and not CONNECTIVE_PARTICLE.search(plain):
            run_short.append(lineno)
        else:
            flush_short(); run_short = []
        end = plain[-2:] if len(plain) >= 2 else plain
        if end == prev_end:
            run_end.append(lineno)
        else:
            flush_end()
            run_end, prev_end = [lineno], end

    # 限定の重ねすぎ
    hedges = [i for i, line in enumerate(lines, 1) for _ in HEDGE.finditer(line)]
    if len(hedges) >= 3:
        add(hedges[0], "限定の重ねすぎ", f"「ことがある／場合がある」が {len(hedges)} 回（行 {', '.join(map(str, hedges[:6]))}）。結論が変わる例外だけか", "")

    findings.sort(key=lambda f: (f["line"], f["category"]))
    return findings


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", help="点検するファイル。- で標準入力")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--ignore-kagi", action="store_true")
    ap.add_argument("--skip-quotes", action="store_true")
    ap.add_argument("--max-len", type=int, default=100)
    args = ap.parse_args()

    results = {}
    for path in args.files:
        text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
        results[path] = check(text, args.ignore_kagi, args.skip_quotes, args.max_len)

    if args.json:
        out = {p: {"findings": f, "counts": dict(Counter(x["category"] for x in f))} for p, f in results.items()}
        json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
        print()
        return

    for path, findings in results.items():
        name = "<stdin>" if path == "-" else path
        if not findings:
            print(f"{name}: 候補なし")
            continue
        for f in findings:
            text = f"「{f['text']}」 " if f["text"] else ""
            print(f"{name}:{f['line']}: [{f['category']}] {text}— {f['hint']}")
        counts = Counter(x["category"] for x in findings)
        print(f"\n{name}: 候補 {len(findings)} 件（" + "、".join(f"{k} {v}" for k, v in counts.most_common()) + "）")
        print("これらは候補であり誤りとは限らない。SKILL.md の規則で一つずつ判断する。")


if __name__ == "__main__":
    main()
