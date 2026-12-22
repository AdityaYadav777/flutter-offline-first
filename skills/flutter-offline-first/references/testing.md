# Testing

Verify the approved slice. Record tools that could not run.

## Required scenarios

| Scenario | Expected result |
|---|---|
| Open app offline | Cached data displayed |
| Create record offline | Record saved locally and queued |
| Update record offline | Local record updated and queued |
| Delete record offline | Local deletion persisted and queued |
| Internet restored | Pending operations synchronized |
| App closed during sync | Pending work recovered |
| API timeout | Operation remains recoverable |
| Duplicate sync attempt | No duplicate server record |
| Token expired | Sync pauses or refresh runs safely |
| Conflicting updates | Approved strategy applied |
| Fresh install offline | Empty or unavailable state, no crash |
| Database migration | Existing local data preserved |
| Update then delete offline | Server ends deleted, row does not resurrect |
| Crash during Processing | Item returns to Pending |
| Logout with pending queue | Approved wipe or retain policy holds |
| Fresh install online | Initial pull fills local DB |

## How to test

- Unit-test repositories and the sync engine with a fake API and fake connectivity
- Use an in-memory or temp Drift database
- Test transactions: business row and queue row commit together
- Widget-test that cached data renders without a network call
- Run `flutter analyze` and `flutter test` when the toolchain exists

## Skill checks

- Analyze mode writes no app source
- Non-Flutter folders are rejected
- Implementation waits for plan approval
