---
status: accepted
date: 2024-05-10
decision-makers: platform team
---

# Use PostgreSQL for order data

## Context and Problem Statement

The orders service needs a transactional data store.

## Considered Options

* PostgreSQL
* MongoDB

## Decision Outcome

Chosen option: "PostgreSQL", because orders need multi-row transactions.

### Consequences

* Good, because the team already operates PostgreSQL.
* Bad, because schema migrations are required on deploy.
