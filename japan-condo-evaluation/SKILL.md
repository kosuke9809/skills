---
name: japan-condo-evaluation
description: Evaluate Japanese condominium buildings and specific units with evidence-backed web research, scoring, risk review, and a reader-facing report. Use when assessing purchase rationality, price fairness, asset preservation, investment value, resale or rental exit value, disaster and ground risk, single-property evaluations, property comparisons, unit comparisons, pre-purchase checks, or evidence-linked condo evaluation reports for Japan.
---

# Japan Condo Evaluation

For the Japanese version of this file, see [SKILL-ja.md](SKILL-ja.md).

## Purpose

Evaluate whether acquiring a specified Japanese condominium unit is reasonable for the stated price, timing, purpose, and holding assumptions, then generate an evidence-backed evaluation report.

This skill is not a property-search skill, simple appraisal tool, legal advice, tax advice, financial advice, investment advice, or real-estate transaction advice. It must avoid unconditional buy/pass instructions and separate facts, analysis, unresolved items, material concerns, devil's advocate review, and analyst assessment.

## Scope

In scope:

- New and used Japanese condominium units.
- Owner-occupier, asset-preservation, investment, and hybrid owner-occupier plus asset-building use cases.
- Single-property evaluation, property comparison, and unit comparison within the same condominium.

Out of scope:

- Whole apartment buildings, apartment blocks, detached houses, and land.
- Offices, retail facilities, hotels, warehouses, and properties intended only for private lodging operations.

## Inputs

Minimum input:

```yaml
property_name:
```

Recommended input:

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

Use `standard`, `owner_occupier`, `asset_preservation`, `investment`, or `hybrid` as `evaluation_mode`. Default to `hybrid` when the user does not specify a mode.

## Required Policies

- Require web research by default. If the user explicitly disables external research, or the environment cannot perform it, produce a preliminary evaluation rather than a completed report.
- Delegate research to domain-focused research subagents when subagent dispatch is available. The final evaluator must not do all domain research inline when delegation is available.
- If subagent dispatch is unavailable, record that limitation in the report and supporting artifacts, perform only bounded fallback research that the environment allows, and produce `予備評価` unless every completed-report quality gate is still satisfied.
- The final evaluation must not blindly accept subagent conclusions; it must check validity, justification, duplicate scoring, and contradictions.
- Prefer public data, legal materials, and primary operator or developer sources. Treat secondary sources as provisional and limit reviews or social media to hypothesis discovery.
- Separate Property Level and Unit Level. Evidence subject scope must distinguish `property`, `unit`, `area`, and `market`.
- Do not fill unknown information by assumption. Mark it as unconfirmed, unevaluable, or provisional, and lower confidence when appropriate.
- Attach Evidence IDs to important judgments.

## Workflow

1. Normalize the input, evaluation mode, and missing information.
2. Identify the property uniquely. If identification fails, do not continue to a completed evaluation.
3. Create a research plan for the selected evaluation mode.
4. Use domain-focused research subagents and collect research packets. Read [research-subagents.md](references/research-subagents.md). If delegation is unavailable, explicitly mark the research-packet step as unavailable and explain the fallback.
5. Validate evidence and separate facts, analysis, opinions, and unresolved items. Read [evidence-policy.md](references/evidence-policy.md).
6. Perform comparison analysis, category scoring, risk adjustment, and devil's advocate review. Read [evaluation-framework.md](references/evaluation-framework.md) and [scoring-rules.md](references/scoring-rules.md).
7. Check quality gates. Read [quality-gates.md](references/quality-gates.md).
8. Generate artifacts under `reports/<property-slug>/`. Read [report-specification.md](references/report-specification.md).

## Outputs

Artifacts:

- `report.md`: Single reader-facing entry point. Link to evidence, scores, and supporting artifacts from this report.
- `score.json`: Scores, evaluation mode, weights, Japanese evaluation status, and confidence.
- `evidence.json`: Structured evidence records.
- `sources.md`: Source list.
- `raw/`: Optional copies or notes from collected source material.
- `evidence/`: Optional evidence-specific supporting files.

Display evaluation status labels in Japanese:

- `通常評価`
- `要重要確認`
- `重大懸念あり`
- `予備評価`

## Quality Gates

Minimum requirements for a completed report:

- Property identified.
- Price confirmed.
- Location evaluated.
- Public disaster-risk information checked.
- Comparison targets available.
- Major evidence available.
- No unresolved material contradiction.

Use `予備評価` instead of a completed report when:

- The target property cannot be identified.
- Price is unknown.
- Evidence is almost entirely secondary-source material.
- A material contradiction cannot be resolved.
- External research is required but cannot be performed.

## References

- [evaluation-framework.md](references/evaluation-framework.md): Evaluation categories, modes, and Property/Unit separation.
- [evidence-policy.md](references/evidence-policy.md): Evidence model, quality grades, and Fact/Opinion separation.
- [research-subagents.md](references/research-subagents.md): Research subagent responsibilities and research packets.
- [scoring-rules.md](references/scoring-rules.md): Scoring, duplicate-score guardrails, risk adjustment, and ranks.
- [report-specification.md](references/report-specification.md): Report structure, artifacts, and link policy.
- [quality-gates.md](references/quality-gates.md): Completed-report and preliminary-evaluation conditions.
