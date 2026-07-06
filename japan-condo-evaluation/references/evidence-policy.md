# Evidenceポリシー

## 評価チェーン

評価は次の順序を守る。

```text
Source
↓
Evidence
↓
Fact
↓
Analysis
↓
Score
↓
Analyst Opinion
```

LLMの感覚だけで点数を決めてはならない。

## 情報源の優先順位

1. 公的データ
2. 法定資料
3. 事業者一次情報
4. 信頼性の高い市場情報
5. 一般Web情報
6. 口コミ

口コミ、SNS、掲示板は仮説発見に限定し、単独で重要スコアの根拠にしない。

## 品質グレード

- A: 公的・法定一次情報。
- B: 事業者一次情報。公式物件サイト、パンフレット、重要事項説明書、管理規約、長期修繕計画、設計資料など。
- C: 信頼性の高い市場情報。成約価格情報、上場企業資料、調査会社、市場データなど。
- D: 一般二次情報。ポータル、専門メディア、仲介会社記事など。
- E: 口コミ・未検証情報。

## Evidence Record

Evidenceは構造化レコードとして保存する。

```yaml
evidence_id: E-001
category: disaster
topic: flood
source:
  organization:
  dataset:
  title:
  source_type:
  url:
retrieved_at:
subject:
  property_name:
  address:
  latitude:
  longitude:
  level: property
observation:
fact:
analysis:
score_effect:
  evaluation_category:
  direction:
  amount:
confidence:
quality_grade:
```

`subject.level` は `property`, `unit`, `area`, `market` のいずれかを基本とする。

## Data / Fact / Analysis / Opinion

- Data: 取得値そのもの。例: `想定浸水深 0m`
- Fact: Dataから確認できる事実。例: `対象地点は洪水浸水想定区域外`
- Analysis: 評価上の解釈。例: `周辺低地と比較して直接浸水リスクは低い`
- Analyst Opinion: 総合的な見解。例: `自然災害面は本物件の強みの一つ`

レポートではこれらを混同しない。

## 未確認情報

確認できない情報は推測で補完しない。`未確認`, `評価不能`, `暫定評価` として扱う。不明であること自体を自動的に低評価にしないが、評価信頼度には反映する。

## 二次情報の扱い

公式・一次情報が見つからない場合、二次情報を暫定根拠として使える。ただし、重要判断では一次情報による確認待ちを明記し、`confidence` と `quality_grade` を下げる。
