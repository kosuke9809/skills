# 3. Store sessions in Redis

Date: 2024-04-12

## Status

Supersedes [2. Store sessions in memory](0002-store-sessions-in-memory.md)

Superseded by [4. Use signed cookie sessions](0004-use-signed-cookie-sessions.md)

## Context

We now run several app servers behind a load balancer, so in-memory sessions break.

## Decision

User sessions are stored in Redis with a 24-hour TTL.

## Consequences

Redis becomes a required dependency.
