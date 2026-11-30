# 4. Use signed cookie sessions

Date: 2025-06-20

## Status

Supersedes [3. Store sessions in Redis](0003-store-sessions-in-redis.md)

Accepted

## Context

Redis outages logged everyone out twice. Session data is small.

## Decision

User sessions are stored in signed, encrypted cookies. The server keeps no session state.

## Consequences

Session data must stay under 4 KB.
