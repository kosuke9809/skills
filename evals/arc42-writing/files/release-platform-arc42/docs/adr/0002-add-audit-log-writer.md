---
status: accepted
date: 2026-11-10
---

# 監査ログを専用のサービスで書き出す

## Context and Problem Statement

リリースの作成・承認・公開の記録を、監査のために改ざんしにくい形で残す必要がある。

## Decision Outcome

Audit Writer という独立して起動するサービスを新設する。Control Plane と Release Worker は、リリースの作成・承認・公開のたびに監査イベントを Audit Writer に HTTPS で送る。Audit Writer はそれを、社内の監査ログ基盤（Audit Vault、セキュリティチームが運用）へ HTTPS で書き込む。実装は 2027 年 1 月に着手する。
