---
status: deprecated
date: 2024-03-15
decision-makers: platform team
---

# Encode domain events as XML

## Context and Problem Statement

Event payloads need a common encoding.

## Decision Outcome

Chosen option: "XML", because the legacy billing system only parses XML.

* Domain event payloads are encoded as XML documents.

## More Information

Deprecated on 2025-02-01: the legacy billing system was retired.
