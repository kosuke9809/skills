# 調査サブエージェント

## 基本方針

Web調査は標準で必須とする。調査は領域別のサブエージェントに分担し、最終評価側は各調査パケットを統合して妥当性、正当性、矛盾、重複評価を確認する。

外部調査ができない場合、完成版レポートではなく予備評価として扱う。

サブエージェントのdispatchが利用可能な環境では、最終評価者が全領域の調査をインラインで抱え込まない。各領域へ調査依頼を出し、調査パケットを受け取ってから統合する。

サブエージェントのdispatchが利用できない環境では、次の順で扱う。

1. dispatch不能を制約として `report.md`, `score.json`, `evidence.json`, `sources.md` に記録する。
2. 環境上可能な範囲で、物件特定とユーザー入力の正規化など限定的なフォールバック調査だけを行う。
3. 完成版品質ゲートをすべて満たせない場合は `予備評価` とする。
4. 調査パケットが存在しない領域は、未確認事項と購入前確認事項に残す。

## サブエージェント分担

### property-identification

正式名称、所在地、緯度経度、最寄駅、売主、施工、竣工時期、総戸数を確認する。同名物件や類似名称の誤認を防ぐ。物件特定に失敗した場合、完成版評価を止める。

### market-comparison

対象住戸価格、坪単価、周辺成約、売出事例、同駅・近隣駅・同築年・同グレードの比較物件を調べる。比較対象は原則3-10件。

### location-environment

交通、実質徒歩動線、生活利便、医療、保育、学校、公園、騒音、幹線道路、嫌悪施設、生活動線を調べる。

### redevelopment-supply

再開発、都市計画、駅改良、大規模建築、商業施設、新線、将来マンション供給を調べる。確度は `idea`, `planning`, `official_decision`, `approved`, `under_construction`, `completed` で整理する。

### disaster-ground

洪水、内水、高潮、津波、液状化、地震、土砂災害、標高、地形、旧河道、盛土、崖、基礎、防災設備を調べる。公的ハザード情報を必ず優先する。

### building-management

建物仕様、構造、耐震、共用設備、管理会社、管理規約、長期修繕計画、修繕積立金、地権者住戸、管理上の懸念を調べる。管理資料がない場合は購入前確認事項に残す。

### rental-investment

想定賃料、賃貸需要、表面利回り、実質利回り、保有コスト、空室リスク、イールドギャップ、シナリオ別収益性を調べる。将来価格や賃料は確定予測として扱わない。

## 調査パケット

各サブエージェントは自由文メモではなく、次の構造を正本として返す。

```yaml
subagent:
scope:
findings:
evidence_records:
source_records:
confidence:
unresolved_items:
contradictions:
recommended_score_inputs:
notes:
```

`recommended_score_inputs` は最終評価側が再検証する。採用、修正、却下の理由を残す。

## 調査計画

評価前に必要なEvidenceを定義する。

```yaml
required_evidence:
  - property_overview
  - unit_price
  - nearby_transactions
  - land_price
  - transport_access
  - amenities
  - redevelopment
  - future_supply
  - flood_risk
  - liquefaction_risk
  - terrain
  - building_structure
  - management
  - expected_rent
```

評価モードによって調査の深さと優先順位を変える。
