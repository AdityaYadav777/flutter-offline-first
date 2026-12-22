# Architecture

Adapt the existing project. Do not force a rewrite.

## Logical flow

Presentation → existing state management → repository → local database and remote API → sync engine.

| Part | Responsibility |
|---|---|
| Local database | Store business data and pending work |
| Remote API | Talk to the backend |
| Repository | Read local first, refresh remotely, queue writes |
| State management | Keep the current solution and bind it to local data |
| Sync engine | Push pending operations and pull remote updates |
| Connectivity | Detect online/offline and trigger sync |

## Reference tree

Use this only when the project has no stronger convention:

```text
lib/
├── core/
│   ├── database/
│   ├── network/
│   ├── sync/
│   └── errors/
├── features/
│   └── feature_name/
│       ├── data/
│       │   ├── local/
│       │   ├── remote/
│       │   ├── models/
│       │   └── repositories/
│       ├── domain/
│       └── presentation/
└── main.dart
```

If the app already uses `lib/data`, `lib/repositories`, or GetX services, extend that structure.

## Local-first read path

1. UI asks the repository or state object for data
2. Repository returns the local query immediately
3. If online, refresh from the API
4. Save a successful response locally
5. Local streams or the existing state layer update the UI
6. If refresh fails, keep showing cached data and surface a stale/offline state

## Write path

1. Validate the operation
2. Write the business row and outbox row in one transaction
3. Update the UI from local state
4. Sync engine sends the operation when allowed
5. Mark Synced only after server confirmation
6. On conflict, apply the approved strategy

## Slice rule

Ship one feature through this path before converting the rest of the app.
