# skills

Claude Code などのエージェントで使うスキル集です。各スキルは、ディレクトリごと `~/.claude/skills/`（またはプロジェクトの `.claude/skills/`）に置くと使えます。

| スキル | 特徴 |
|---|---|
| [japanese-writing](japanese-writing/) | 日本語の文章を読者と媒体に合わせて起草・推敲・講評する。「AI らしさ」ではなく、読者が意味を補ったり読み返したりする箇所を基準に直し、書き手の語り口は保つ。 |
| [adr-writing](adr-writing/) | 実装中のエージェントが冒頭だけで「関係するか・有効か・どこまで従うか」を判断できる ADR を書く。記録の基準を満たす決定にだけ ADR を提案し、同意を得てから書く。述べられたことだけを記録し、置き換えた古い ADR は消す。 |
| [c4-writing](c4-writing/) | C4 モデル（L1〜L3）を Structurizr DSL で書き、コードではなく決定に同期させる。未実装の決定は `Planned` として持ち、決定のない構造変更はモデルに足さずに尋ねる。 |
| [arc42-writing](arc42-writing/) | arc42 の設計文書のうち、ADR と C4 では表せない部分（目標、制約、方針、実行時シナリオ、リスク）だけを書く。複数の要素にまたがる作り方の規則は `docs/concepts/` に 1 概念 1 ファイルで、用語は `docs/GLOSSARY.md` に分ける。決定済みのものだけを書き、推測には印を付けてコミット前に消す。 |

## Claude のアカウントに追加する

japanese-writing は、このリポジトリをプラグインの配布元として登録すると、Claude のアカウントに追加できます。

1. [Plugins](https://claude.ai/customize/plugins) を開き、**Add marketplace** を選ぶ。
2. `kosuke9809/skills` を入力する。
3. 一覧に出た japanese-writing の **Install** を押す。

リポジトリの更新を取り込むには、登録した配布元で **Check for updates** を選びます。**Sync automatically** をオンにすると、自動で取り込まれます。

配布するプラグインの一覧は `.claude-plugin/marketplace.json` にあります。

## 評価

評価用の依頼文（`evals.json`）と入力ファイルは、スキルごとに `evals/<スキル名>/` に置いています。スキルのディレクトリの外に置いているので、スキルを導入しても評価用のファイルは入りません。`evals.json` 内のパスはリポジトリのルートを起点にしています。評価の実行結果は `workspaces/` に出力し、リポジトリには含めません。
