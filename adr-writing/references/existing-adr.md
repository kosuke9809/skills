# 既存形式への差し込み

ADR がすでにあり、標準形式と違う形式で書かれているプロジェクトで使う。既存の形式、状態の管理、使っているツールの仕様を優先する。AI 向けの要素は、既存の形式に収まる範囲で足し、独自の項目の追加を強制しない。

## 形式とツールを見分ける

| 形式 | 手がかり |
|---|---|
| MADR | `## Context and Problem Statement`、`## Considered Options`、`## Decision Outcome`。front matter に `status`、`date`、`decision-makers` があることが多い。 |
| Nygard／adr-tools | `## Status`、`## Context`、`## Decision`、`## Consequences`。状態は `## Status` 節の本文に書かれる。`0001-xxx.md` の連番。リポジトリ直下に `.adr-dir` があれば adr-tools を使っている。 |
| 独自 | 上のどれでもない。既存の ADR を2〜3件読み、節の並びと見出しの言語を真似る。 |

## 新しい ADR を書くとき

- **置き場所・ファイル名・番号**：既存の規則に従う。連番なら、既存の最大番号の次にする。
- **節の構成と見出しの言語**：既存の ADR に合わせる。
- **状態**：既存の形式の流儀で、採用済みを表す値を書く（MADR なら `status: accepted`、Nygard なら `## Status` に `Accepted`）。マージが採用の意味になるので、「提案中」にはしない。
- **拘束力を持つ箇所**：既存の形式で決定に当たる節（MADR は `## Decision Outcome`、Nygard は `## Decision`）を、標準形式の「決定」として書く。言い切ることやパスを書かないことは [標準形式](format.md) の「決定」に従う。ただし「する：」「しない：」の前置きは標準形式だけのものなので使わず、既存の ADR の言語と書きぶりで言い切る（英語なら "Internal services communicate over gRPC."）。
- **AI 向けの要素**：
  - MADR：front matter に `topics` を足してよい（MADR の front matter は任意の欄を許す）。適用場面と決めていないことは、`## Decision Outcome` の中か、`## More Information` に短く書く。
  - Nygard／adr-tools：front matter は足さない。adr-tools は front matter を想定しておらず、状態の書き換えや一覧が壊れうる。適用場面は `## Decision` の中に書く。
  - 独自：既存の節に収まる範囲で書く。
- **判断根拠**：既存の形式の対応する節に書く（MADR は `Decision Drivers` と `Decision Outcome` の理由、Nygard は `Context`）。採用の理由が抜けないようにする。
- **リンク**：MADR の `## More Information` のように参考資料を並べる節があっても、リンクや URL は書かない。資料の要点を書き写す。古い ADR を残す流儀のプロジェクトで、状態の欄が後継を指す場合だけリンクを書く。
- **Consequences**：MADR と Nygard の `Consequences` には、ユーザーが述べた帰結や欠点だけを書く。述べられていなければ節を省き（Nygard で節が必須なら、述べられた内容だけを短く書く）、導いた帰結は報告で提案する。

## 古い ADR を消すか、状態で残すか

置き換えや廃止では、原則として古い ADR を削除し、古い決定は新しい ADR の採用しなかった案（MADR なら `## Considered Options`）に「以前の決定」として書く（[置き換えと削除](supersede.md)）。

ただし、既存の ADR に置き換え済みや廃止済みの状態で残っているものがあれば、そのプロジェクトは古い ADR を残す流儀なので、削除せずに状態を更新する。

- MADR：`status: superseded by [題名](相対パス)` または `status: deprecated`。
- Nygard／adr-tools：`## Status` 節を `Superseded by [題名](相対パス)` または `Deprecated` にする（`adr new -s` を使うなら、その出力に合わせる）。

どちらの流儀か読み取れなければ、削除でよいかを尋ねる。

## 既存の ADR を書き換えない

スキルが既存の ADR に手を入れるのは、置き換えや廃止で削除するか状態を更新するときと、誤字や壊れたリンクを直すときだけである。古い ADR に新しい欄を一括で足すことはしない。
