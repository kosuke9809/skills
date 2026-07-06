---
name: japan-condo-evaluation
description: 日本国内の分譲マンションおよび対象住戸について、Web調査と根拠管理に基づき、購入合理性・価格適正性・資産価値・投資価値・出口価値・災害リスクを評価する。指定物件の単一評価、物件比較、住戸比較、自己居住・資産保全・投資目的の評価、購入前確認事項の洗い出し、Evidence付き評価レポート生成を行うときに使う。
---

# 日本の分譲マンション評価

## 目的

日本国内の分譲マンションと対象住戸について、指定された価格・時点・目的・保有前提で取得する合理性を検証し、根拠付きの評価レポートを生成する。

このSkillは物件検索、単純査定、法務・税務・金融・投資助言ではない。断定的な購入指示ではなく、事実、分析、未確認事項、重大懸念、反証、アナリスト評価を分けて提示する。

## 対象

対象:

- 日本国内の新築・中古分譲マンション
- 自己居住、資産保全、投資、自己居住と資産形成のハイブリッド目的
- 単一物件評価、物件比較、同一物件内の住戸比較

対象外:

- 一棟マンション、一棟アパート、戸建て、土地
- オフィス、商業施設、ホテル、倉庫、民泊専用物件

## 入力

最小入力:

```yaml
property_name:
```

推奨入力:

```yaml
property_name:
unit_type:
floor:
price_jpy:
area_sqm:
direction:
evaluation_mode:
holding_period_years:
purchase_purpose:
provided_documents:
```

評価モードは `standard`, `owner_occupier`, `asset_preservation`, `investment`, `hybrid` を使う。未指定時は `hybrid` とする。

## 必須方針

- Web調査を標準で必須とする。ユーザーが明示的に外部調査を禁止した場合、または環境上実行不能な場合は完成版ではなく予備評価として扱う。
- サブエージェントのdispatchが利用可能な場合、調査は領域別の調査サブエージェントに分担させる。分担可能な環境では、最終評価者が全領域調査をインラインで抱え込まない。
- サブエージェントのdispatchが利用できない場合は、その制約をレポートと補助成果物に記録し、環境上可能な範囲の限定的なフォールバック調査だけを行う。完成版品質ゲートをすべて満たせない限り、評価ステータスは `予備評価` とする。
- 最終評価はサブエージェントの結論を鵜呑みにせず、妥当性、正当性、重複評価、矛盾を検査する。
- 公的情報、法定資料、事業者一次情報を優先する。二次情報は暫定根拠として扱い、口コミは仮説発見に限定する。
- Property Level と Unit Level を分ける。Evidenceの対象粒度は `property`, `unit`, `area`, `market` を区別する。
- 不明情報を推測で補完しない。未確認、評価不能、暫定評価として扱い、必要に応じて評価信頼度を下げる。
- 重要判断にはEvidence IDを付ける。

## ワークフロー

1. 入力を整理し、評価モードと不足入力を確認する。
2. 物件を一意に特定する。特定できない場合は以降の完成版評価を行わない。
3. 評価モードに応じて調査計画を作る。
4. 領域別の調査サブエージェントを使い、調査パケットを集める。詳しくは [research-subagents.md](references/research-subagents.md) を読む。分担が利用できない場合は、調査パケット工程を利用不能として明示し、フォールバック内容を説明する。
5. Evidenceを検証し、事実、分析、意見、未確認事項を分離する。詳しくは [evidence-policy.md](references/evidence-policy.md) を読む。
6. 比較物件分析、カテゴリ評価、リスク補正、反証分析を行う。詳しくは [evaluation-framework.md](references/evaluation-framework.md) と [scoring-rules.md](references/scoring-rules.md) を読む。
7. 品質ゲートを確認する。詳しくは [quality-gates.md](references/quality-gates.md) を読む。
8. `reports/<property-slug>/` に成果物を生成する。詳しくは [report-specification.md](references/report-specification.md) を読む。

## 出力

成果物:

- `report.md`: 読者向けの単一入口。Evidence、スコア、補助成果物へリンクする。
- `score.json`: スコア、評価モード、ウェイト、評価ステータス、信頼度。
- `evidence.json`: 構造化Evidenceレコード。
- `sources.md`: 参照元一覧。
- `raw/`: 必要に応じた取得元の控え。
- `evidence/`: 必要に応じたEvidence別補助資料。

レポート上の評価ステータスは日本語で表示する。

- `通常評価`
- `要重要確認`
- `重大懸念あり`
- `予備評価`

## 品質ゲート

完成版レポートの最低条件:

- 物件特定済み
- 価格確認済み
- 立地評価済み
- 公的災害情報確認済み
- 比較対象あり
- 主要Evidenceあり
- 重大な情報矛盾が未解決でない

次の場合は完成版ではなく `予備評価` とする。

- 対象物件を特定できない
- 価格が不明
- 根拠がほぼ二次情報のみ
- 重大な情報矛盾が解消できない
- 外部調査が必要なのに実行できない

## 参照ファイル

- [evaluation-framework.md](references/evaluation-framework.md): 評価カテゴリ、評価モード、Property/Unit分離。
- [evidence-policy.md](references/evidence-policy.md): Evidenceモデル、品質評価、Fact/Opinion分離。
- [research-subagents.md](references/research-subagents.md): 調査サブエージェント分担と調査パケット。
- [scoring-rules.md](references/scoring-rules.md): 採点、重複評価禁止、リスク補正、ランク。
- [report-specification.md](references/report-specification.md): レポート構成、成果物、リンク方針。
- [quality-gates.md](references/quality-gates.md): 完成版・予備評価の判定条件。
