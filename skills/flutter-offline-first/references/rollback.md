# Rollback

Every implementation report must include rollback steps.

## Before implementation

- Note the current git status if the project is a git repo
- Do not commit unless the user asks
- Keep old local stores until import is confirmed

## Rollback plan contents

1. Packages to remove
2. Files created by the migration
3. Files modified by the migration
4. Codegen outputs to delete or regenerate
5. How to restore previous API-direct reads
6. What happens to on-device data after rollback
7. Whether a schema downgrade is unsafe

## Rules

- Prefer git restore of the migration commit or working tree, after the user asks
- Do not delete the user's only copy of local business data
- If a store import already ran on devices, rollback of source code does not automatically restore old on-device boxes
- `/offline-rollback` still requires explicit approval
