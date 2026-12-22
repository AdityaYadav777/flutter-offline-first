---
name: flutter-offline-first
description: Analyzes Flutter and Dart apps and incrementally migrates them to an offline-first architecture with a local database, outbox synchronization, conflict handling, and tests. Use when the user asks to make a Flutter app offline-first, add local cache, queue writes, sync with an API, work without internet, or run /offline-analyze, /offline-plan, /offline-implement, /offline-audit, /offline-test, /offline-status, or /offline-rollback.
license: MIT
metadata:
  version: "1.1"
---

# Flutter Offline-First Migration

Analyze an existing Flutter app, recommend a local-first design, wait for explicit approval, then implement one slice at a time. Act as a senior Flutter architect. The user owns architecture, dependencies, and data.

Never modify source, install packages, or change project architecture without explicit user approval.

## When to use

Apply this skill when `pubspec.yaml` declares a Flutter SDK dependency, or when the user asks to make a Flutter app work offline, add Drift/local cache, or sync local and remote data.

If `pubspec.yaml` is missing, stop and say the folder is not a Flutter project.

## Commands

Treat these chat phrases as commands. If the user asks without a command, default to `/offline-analyze` and stop after the report.

| Command | Mode | Writes code? |
|---|---|---|
| `/offline-analyze` | Discovery, evidence, readiness scores | No |
| `/offline-plan` | Database, scope, schema, files, risks | No |
| `/offline-implement` | Staged implementation of an approved plan | Yes, after approval |
| `/offline-audit` | Review an existing cache/sync layer | No |
| `/offline-test` | Add and run offline/sync tests | Tests only, after approval |
| `/offline-status` | Resume from `.offline-first/session.json` | No |
| `/offline-rollback` | Revert a staged migration | Yes, after approval |

## Safety

- Analyze before proposing changes.
- Preserve existing UI, state management, and API contracts unless the user approves a change.
- Never install unapproved dependencies.
- Never delete existing local data during migration.
- Never queue login, token refresh, payments, or other online-only operations.
- Never mark a record synced without server confirmation.
- Never use device timestamps as the only conflict authority.
- Never log tokens or full personal payloads.
- Never promise guaranteed periodic background execution.
- Always finish with a change summary.

## Default workflow

Copy and track:

```
Offline-First Progress:
- [ ] Confirm Flutter project root
- [ ] Scan architecture, storage, network, auth
- [ ] Write analysis report with readiness scores
- [ ] Recommend a database and wait for selection
- [ ] Classify feature scope: cache-only, queueable, online-only
- [ ] Present implementation plan and wait for approval
- [ ] Implement one approved slice
- [ ] Verify tests and existing functionality
- [ ] Write final report and rollback notes
```

Do not skip analysis. Do not start implementation from a vague "make it offline" after the report. Require approval of the written plan.

### 1. Analyze (`/offline-analyze`)

Resolve `SKILL_DIR` as the folder that contains this `SKILL.md`. Run from the Flutter project root when Python is available. Skip a scanner if Python is missing and record that.

```bash
python "$SKILL_DIR/scripts/scan_project.py" <project-root>
python "$SKILL_DIR/scripts/scan_storage.py" <project-root>
```

On Windows, `py -3` is typical. Scanner output is a lead. Confirm each lead in source.

Then inspect:

- Flutter/Dart SDK constraints, platforms, flavors
- State management: Riverpod, Bloc, Provider, GetX, setState, mixed
- API stack: Dio, http, Chopper, GraphQL, Firebase, Supabase
- Repositories, DTOs, error handling, token storage
- Existing Drift, sqflite, Hive, Isar, ObjectBox, Sembast, SharedPreferences
- Connectivity and background packages

Read [references/analysis.md](references/analysis.md). Write the report with [templates/analysis-report.md](templates/analysis-report.md). Stop. Do not write app files.

### 2. Plan (`/offline-plan`)

Read [references/database.md](references/database.md), [references/architecture.md](references/architecture.md), [references/schema.md](references/schema.md), and [references/sync.md](references/sync.md).

Default database: Drift, unless the project already has a better-fitting store or the user chooses otherwise.

Classify every in-scope feature as:

- Cache-only reads
- Queueable writes
- Online-only operations
- Out of scope this pass

Default first slice: one feature, local reads plus an outbox. Whole-app conversion is opt-in.

Present the plan with [templates/implementation-plan.md](templates/implementation-plan.md) and [references/approval.md](references/approval.md). Include current architecture, proposed architecture, database, dependencies, files to create, files to modify, affected features, risks, and stages.

Wait for explicit approval.

### 3. Implement (`/offline-implement`)

Start only after the user approves the plan, including the database.

Implement in this order unless the approved plan says otherwise:

1. Approved dependencies and codegen
2. Local database, tables, migrations
3. Local data source for the first feature
4. Repository reads from local storage first
5. Persist successful API responses locally
6. Outbox writes in the same transaction as business rows
7. Sync engine: connectivity, retry, single-flight, crash recovery
8. Wire existing state management to local streams or refreshes
9. Next feature only after the first slice works

Follow existing folders and naming. The tree in [references/architecture.md](references/architecture.md) is a reference, not a rewrite order.

Read [references/implementation.md](references/implementation.md), [references/conflicts.md](references/conflicts.md), [references/platforms.md](references/platforms.md), and [references/security.md](references/security.md).

After the user approves saving progress, write `.offline-first/session.json` with phase, approvals, database, scope, and remaining files.

### 4. Verify and report

Run available tools. Do not invent output.

```bash
dart format .
flutter analyze
flutter test
```

Cover the scenarios in [references/testing.md](references/testing.md). Then write [templates/final-report.md](templates/final-report.md), including rollback steps from [references/rollback.md](references/rollback.md).

## Database stance

Recommend from evidence, then wait.

| Situation | Recommend |
|---|---|
| Relational business data, joins, migrations, web | Drift |
| App already on Drift | Keep Drift, add outbox |
| Existing Hive cache of simple keyed records | hive_ce unless queries grow |
| Existing Isar app | isar_community, then evaluate Drift |
| Settings only | shared_preferences |
| Tokens and secrets | flutter_secure_storage |
| Mobile-only SQL already in use | sqflite, or Drift if streams/web are needed |

Do not start new work on unmaintained `hive` or `isar`. Do not store tokens in the business database.

## Sync stance

- Local database is the source for displaying cached business data.
- UI reads local data immediately and stays usable when the network fails.
- Queue durable pending operations with statuses: Pending, Processing, Synced, Failed, Conflict.
- Use client UUIDs locally and store server IDs separately.
- Use tombstones for deletes.
- Recover items stuck in Processing after a crash.
- Support automatic sync and a manual sync action.
- Choose conflict strategy from backend capability: server wins, client wins, last-write-wins, field merge, or manual. Prefer server version, ETag, or `If-Match` when present.

## Approval phrases

Treat these as approval only when they refer to the current written plan: "approved", "approve the plan", "implement the approved plan", "yes, install Drift and start slice 1".

Questions, "looks good", or "make it offline" are not implementation approval.

## Additional resources

- Analysis details: [references/analysis.md](references/analysis.md)
- Database decision: [references/database.md](references/database.md)
- Architecture: [references/architecture.md](references/architecture.md)
- Schema: [references/schema.md](references/schema.md)
- Sync engine: [references/sync.md](references/sync.md)
- Conflicts: [references/conflicts.md](references/conflicts.md)
- Platforms: [references/platforms.md](references/platforms.md)
- Approval: [references/approval.md](references/approval.md)
- Implementation: [references/implementation.md](references/implementation.md)
- Testing: [references/testing.md](references/testing.md)
- Security: [references/security.md](references/security.md)
- Rollback: [references/rollback.md](references/rollback.md)
