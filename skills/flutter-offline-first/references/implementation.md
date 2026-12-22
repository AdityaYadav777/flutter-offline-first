# Implementation

Implement the approved slice with the smallest change that preserves current behavior.

## Before coding

- Re-read the approved plan
- Match existing naming, lint rules, and folder layout
- Add only approved packages
- If Drift is approved, add the generator packages the current Drift version requires

## Drift slice checklist

1. Database class, tables, schema version
2. Open the database once and inject it the way the app already injects services
3. Local data source for the feature
4. Remote data source wrapping the existing API client
5. Repository: local read, remote refresh, transactional write + outbox
6. Connectivity service
7. Sync manager with retry, lock, and recovery
8. Existing provider/bloc/controller reads local data
9. Offline/stale/pending UI states if the current screens need them
10. Tests for the slice

## Identity

- Create a client UUID before the first local insert
- Keep server ID nullable until sync succeeds
- Send the client operation ID as the idempotency key when possible

## Auth

- Keep tokens in secure storage
- If refresh fails, pause sync and keep local reads
- On logout or account switch, follow the approved wipe or namespace policy

## Existing stores

If Hive, Isar, or sqflite already stores the feature:

- Import or wrap it
- Do not run two writable sources of truth
- Keep a backup until the user confirms

## Codegen and format

After approved Drift or adapter changes, run the project's generator, then `dart format`. Do not commit unless the user asks.

## Stop conditions

Stop and ask if:

- The backend contract would need to change
- A write cannot be queued safely
- Existing local data would be destroyed
- State management would need to be replaced
