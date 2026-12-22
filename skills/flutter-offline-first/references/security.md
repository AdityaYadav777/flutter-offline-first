# Security

Protect credentials and cached business data.

## Credentials

- Store access and refresh tokens in `flutter_secure_storage` or the project's existing secure store
- Do not put tokens in Drift, Hive, Isar, or SharedPreferences
- Do not print tokens, cookies, or full auth headers

## Local business data

- Consider Drift encryption when records are sensitive
- Namespace or wipe the database on logout and account switch, according to the approved policy
- Redact personal payloads in sync error logs
- Keep HTTPS; do not change TLS pinning or certificates without approval

## Logs

Sync logs may include operation ID, entity type, status, and redacted error text. They must not include secrets.

## Backups

If cached data is sensitive, mention platform backup and screenshot risks in the plan. Do not change backup flags unless approved.
