---
status: superseded by [0003](0003-move-job-queue-to-sqs.md)
date: 2026-03-02
---

# Redis を公開ジョブのキューに使う

## Context and Problem Statement

Control Plane から Worker へ公開ジョブを渡す仕組みが要る。

## Decision Outcome

Redis のリストを公開ジョブのキューに使う。Control Plane が登録し、Release Worker が取り出す。
