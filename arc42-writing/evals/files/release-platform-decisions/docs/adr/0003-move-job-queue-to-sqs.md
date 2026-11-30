---
status: accepted
date: 2026-11-20
---

# 公開ジョブのキューを Amazon SQS に移す

## Context and Problem Statement

Redis を自前で運用する負担が大きく、メッセージの消失も起きた（0001 を置き換える）。

## Decision Outcome

公開ジョブのキューを Redis から Amazon SQS に移す。Control Plane が SQS に登録し、Release Worker が SQS から受け取る。移行が終わったら Redis（Job Queue）は撤去する。移行作業はまだ始めていない。
