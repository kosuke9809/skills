# 2. Store sessions in memory

Date: 2023-10-05

## Status

Superseded by [3. Store sessions in Redis](0003-store-sessions-in-redis.md)

## Context

The web app runs on a single server.

## Decision

User sessions are kept in the application process memory.

## Consequences

Sessions are lost on restart.
