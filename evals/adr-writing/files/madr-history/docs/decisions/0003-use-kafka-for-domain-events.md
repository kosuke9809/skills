---
status: accepted
date: 2025-02-10
decision-makers: platform team
---

# Use Kafka for domain events

## Context and Problem Statement

RabbitMQ (ADR-0001) could not retain events for replay, which the analytics team needs.

## Decision Outcome

Chosen option: "Kafka", because it retains events and supports replay.

* Services publish domain events to Kafka topics named `<service>.<event>`.
* Event payloads are JSON with a `schemaVersion` field.

### Consequences

* Bad, because consumers must handle duplicate deliveries.
