# Evidence ledger • AA1

Primary documentation opened 2026-12-31 WIB

* [Python 3.12.16 os, os.fsync](https://docs.python.org/3.12/library/os.html#os.fsync) specifies flushing Python buffers before requesting filesystem synchronization. The commit function follows both steps.
* [Linux man-pages, fsync(2), DESCRIPTION](https://man7.org/linux/man-pages/man2/fsync.2.html) describes the completion boundary and separate directory requirement. Version 6.20, dated 2026-02-08. File creation and parent directory durability are outside our claim.
* [Python 3.12.16 os, os._exit](https://docs.python.org/3.12/library/os.html#os._exit) documents exit without normal cleanup. [Linux _exit(2), DESCRIPTION](https://man7.org/linux/man-pages/man2/_exit.2.html), version 6.18 dated 2026-02-08, describes descriptor closure.

Observations come from raw/primary.csv.gz and raw/stress.csv. A receipt in timing data is a local return timestamp. The fault harness independently records the highest cumulative acknowledgement over a pipe. The parent verifies reopened bytes against the sent prefix. No external dataset or third-party records are redistributed.

Inference depends on the budget and an assumption that fewer sync requests are desirable. Request count does not measure physical I/O or dollars. Timer scheduling, storage contention and queueing are inseparable here. Unmeasured cases include kernel crash, power loss, dishonest storage, directory loss, remote delivery, sustained backpressure, event tampering and generalization to other hosts.
