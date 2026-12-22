# Database decision

Recommend a package from project evidence. Default to Drift for structured business data. The user must select or approve the database before implementation.

## Decision table

| Situation | Recommend | Why |
|---|---|---|
| Relational records, joins, filters, migrations | Drift | Typed queries, streams, transactions, stable web |
| App already uses Drift | Keep Drift | Add schema, local source, and outbox |
| Simple keyed objects, no complex queries | hive_ce | Maintained Hive continuation, web support, optional AES |
| Existing Hive app | hive_ce or Drift | Migrate files carefully; keep a backup |
| Existing Isar app | isar_community | Do not start new Isar work on unmaintained `isar` |
| Mobile-only app already on sqflite | sqflite or Drift | Drift if streams, web, or typed queries are needed |
| High-volume object graph, no web | ObjectBox | Fast native queries; proprietary core; no web |
| Pure Dart document store | sembast | Useful when native SQLite is undesirable |
| Theme, flags, last tab | shared_preferences | Settings only |
| Tokens, refresh tokens, secrets | flutter_secure_storage | Never put credentials in ordinary tables |

## Required explanation

For the recommendation, cover:

- Why this package
- Advantages and disadvantages
- Fit with current architecture
- Migration complexity
- Query and relationship needs
- Encryption and platform coverage
- Long-term maintenance

## Existing data

If a local store already holds business records:

1. Detect it
2. Propose reuse or a one-time import
3. Keep the old store until the user confirms the import
4. Never wipe old boxes or tables on first launch after upgrade

## Codegen

Drift, Hive CE adapters, and similar generators need `build_runner`. List that in the plan. Do not run codegen or `flutter pub add` before approval.
