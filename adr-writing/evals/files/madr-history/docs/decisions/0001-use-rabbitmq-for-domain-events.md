---
status: "superseded by [Use Kafka for domain events](0003-use-kafka-for-domain-events.md)"
date: 2024-03-01
decision-makers: platform team
---

# Use RabbitMQ for domain events

## Context and Problem Statement

Services need to publish domain events (order placed, payment captured) asynchronously.

## Decision Outcome

Chosen option: "RabbitMQ", because the team already operates it.

* Services publish domain events to RabbitMQ topic exchanges.
