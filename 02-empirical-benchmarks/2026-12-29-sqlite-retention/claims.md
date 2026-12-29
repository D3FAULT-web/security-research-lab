# Source ledger • accessed 29 December 2026 WIB

Source facts, SQLite live manual consulted for the 3.55.0 experiment (manual pages are rolling).
- [Backup API, introduction](https://sqlite.org/backup.html) describes a database snapshot and incremental operation. SQLite header fields need not match in this experiment. We compare logical rows and byte occurrences, never demand identical files across methods.
- [PRAGMA secure_delete](https://sqlite.org/pragma.html#pragma_secure_delete) describes overwriting deleted content, compile-time defaults and limits on virtual tables. It does not establish a measured success rate for a table populated before the setting changed.
- [VACUUM, section 2.1](https://sqlite.org/lang_vacuum.html) describes compaction, deleted data removal, CPU cost and incomplete output on interruption. No crash was injected here.
- [SQLite release log](https://sqlite.org/releaselog/3_55_0.html) identifies version 3.55.0. The local runtime supplies the actual version string and compile options in evidence/env.json.
- [IANA distribution](https://www.iana.org/time-zones), [release 2026c NEWS](https://data.iana.org/time-zones/tzdb-2026c/NEWS) and [license](https://data.iana.org/time-zones/tzdb/LICENSE) document the source, 8 July 2026 release and public-domain status for the data. The frozen files come from the installed distribution, not a downloaded upstream archive. See manifest.md.

Observations: evidence/results.csv contains literal matches and measured times. evidence/ablation.csv counts duplicate occurrences before deletion. The README reports outcomes. Inference: serial link cost and recommended choices are conditional calculations. Untested: real confidential records, network performance, concurrency, physical erasure, other SQLite builds and underlying page mechanisms. No vulnerability or vendor guarantee is inferred.
