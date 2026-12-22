# Sync engine

Build one reusable sync path. Keep it independent of widgets.

## Required behavior

- Detect connectivity restoration
- Collect pending operations
- Process them in a safe order
- Retry temporary failures with backoff and a max retry count
- Send an idempotency key when the backend supports it
- Use a single-flight lock so two sync runs cannot process the same queue
- Update local status after each operation
- On startup, move leftover Processing items back to Pending
- Support automatic sync and manual sync
- Pause on auth expiry until refresh succeeds or the user signs in
- Never claim success without a server confirmation

## Triggers

- App start, if online
- Connectivity restored
- App resumed
- Pull-to-refresh or an explicit Sync button
- Background task, only where the OS allows it

## Pull and push

Choose the order from backend capability:

- Push then pull when local writes must land before a refresh
- Pull then push when the server is the source of truth for reads
- Delta or cursor sync when the API supports it
- Full pull only for small datasets or first launch

Paginate large collections. Do not block the UI isolate on large JSON or DB work.

## Failure handling

| Failure | Local behavior |
|---|---|
| Offline | Keep queue Pending, keep showing cache |
| Timeout / 5xx | Retry later, leave recoverable |
| 409 / version mismatch | Mark Conflict and apply strategy |
| 401 | Attempt approved refresh flow, else pause sync |
| Duplicate retry | Same idempotency key, no second server row |
| App killed mid-sync | Recover Processing → Pending |

## Media

Queue file uploads separately from JSON records. Keep the local file until upload confirmation. Retry uploads independently.

## Status UI

Expose idle, syncing, pending count, last success, and last error. The rest of the app should not need to know queue internals.
