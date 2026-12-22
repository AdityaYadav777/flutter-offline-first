# Analysis

Scan the Flutter project before recommending architecture changes.

## Confirm the root

The project root contains `pubspec.yaml` with a Flutter SDK dependency. If it is missing, stop.

Read:

- `pubspec.yaml` and `pubspec.lock`
- `analysis_options.yaml`
- `lib/`, `test/`
- `android/`, `ios/`, `web/`, desktop folders when present
- README or existing architecture notes

## Identify

| Area | What to record |
|---|---|
| SDK | Dart and Flutter constraints |
| Architecture | Feature folders, layers, repositories, services |
| State | Riverpod, Bloc/Cubit, Provider, GetX, setState, mixed |
| Network | Dio, http, Chopper, Retrofit, GraphQL, Firebase, Supabase |
| Storage | Drift, sqflite, Hive/hive_ce, Isar, ObjectBox, Sembast, SharedPreferences, secure storage |
| Models | Entities, DTOs, JSON mapping, IDs |
| Auth | Access token, refresh, logout, account switch |
| Errors | Timeouts, mapping, retry already present? |
| Background | workmanager, background fetch, none |
| Platforms | Android, iOS, web, desktop |

## Endpoint classification

For each important API operation, mark one:

- Cacheable read
- Queueable write
- Online-only write
- Unknown, needs a product decision

Login, OTP, payments, inventory reservation, and legal acceptance stay online-only unless the user says otherwise.

## Readiness scores

Score from evidence only:

- Data locality
- Write safety
- Sync readiness
- Conflict readiness
- Auth safety
- Platform coverage

Each score needs file evidence. Scanner numbers are leads, not the final score. If a scanner did not run, say so.

## Limitations to call out

- Online-only screens with no cache
- Tokens in SharedPreferences
- UI that waits on the network before showing data
- Existing local stores that already hold business data
- Backend with no version, ETag, or idempotency support
- Web target, where background sync cannot be promised
