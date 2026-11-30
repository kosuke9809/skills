---
status: accepted
date: 2024-06-18
decision-makers: platform team
---

# Use REST with OpenAPI for internal service communication

## Context and Problem Statement

Services (orders, inventory, billing) call each other synchronously. We need one convention.

## Considered Options

* REST + JSON
* GraphQL

## Decision Outcome

Chosen option: "REST + JSON", because every team already knows it.

* Internal services communicate over REST with JSON payloads.
* Each service publishes its API schema as an OpenAPI 3.1 document in its repository.

### Consequences

* Good, because no new tooling is required.
* Bad, because payloads are untyped at runtime.
