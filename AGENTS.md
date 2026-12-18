# EFIS conventions
Communicate in Persian. Write code, documentation and commits in English.
Read docs/PROJECT_STATE.md first. Inspect the worktree and preserve local edits.
Read SOURCE_OF_TRUTH.md for the current project baseline. After every phase, including intermediate phases, update SOURCE_OF_TRUTH.md using its section 29 checklist before declaring the phase complete.
Stay inside EFIS. Do not connect unrelated repositories or ChatGPT reporting jobs.
Use feature branches, review staged changes and verify remote hashes. Never merge or deploy without approval.
Keep configuration, credentials, snapshots, database files and backups outside Git. Never reset populated databases or remove volumes.
Preserve decimal values, source identity, revisions, observation precision and real retrieval times. Mark derived values. No automated trading.
Test migrations on isolated databases, run both supported engines and exercise the bilingual dashboard. Separate external writes from deterministic tests. Record actual results and limits.
