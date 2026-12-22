# Offline-first implementation plan

**Project:** `<name>`
**Status:** Waiting for approval

## Current architecture

...

## Proposed architecture

Presentation → existing state management → repository → local database / remote API → sync engine.

## Database

- Recommended: `<Drift / other>`
- Why:
- Alternatives:
- User selection: pending

## Scope for slice 1

| Feature | Reads | Writes | Notes |
|---|---|---|---|
| | Cache locally | Queueable / Online-only | |

## Dependencies

| Package | Purpose |
|---|---|
| | |

## Files to create

- ...

## Files to modify

- ...

## Features affected

- ...

## Risks

- ...

## Stages

1. Dependencies and database
2. Local reads for slice 1
3. Outbox writes for slice 1
4. Sync, retry, recovery
5. Tests and report

## Approval needed

Reply with the database choice and an explicit approval of this plan before any install or source change.
