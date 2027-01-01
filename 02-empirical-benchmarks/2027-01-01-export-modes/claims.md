# Claims ledger • accessed 2027-01-01 WIB

Official Linux man-pages project, HTML editions. No manual text bundled.

* [pthreads(7)](https://man7.org/linux/man-pages/man7/pthreads.7.html), DESCRIPTION, process-wide attributes, lines 23–42 of the retrieved HTML text. The file creation mask is shared by threads. Version identified by access snapshot.
* [open(2)](https://man7.org/linux/man-pages/man2/open.2.html), Linux man-pages 6.20, DESCRIPTION, O_CREAT mode and O_EXCL. Without a default ACL the mask removes requested bits. Exclusive creation rejects an existing path.
* [umask(2)](https://man7.org/linux/man-pages/man2/umask.2.html), Linux man-pages 6.20, DESCRIPTION and NOTES. A default ACL changes the rule. Saving and restoring the mask takes separate operations with a race window.

Observed here. See raw.csv.gz and trials.csv in each acquisition for actual mode pairs, process costs and timings. The unlocked variant produced both types of error under contention. The locked variant passed when all mutators used one lock. The restrictive-mask scenario blocked explicit group read. The kernel documentation predicts mechanisms but supplies no rate for these workloads.

Inference. If the process mask cannot be relaxed, descriptor promotion avoids global mutation. Verify the final mode and withhold failed files. No timing superiority established for the two primary workloads.

Untested. Effective authorization, concurrent external readers, credentials, ACL inheritance, real exports, durable publication, nonparticipating libraries, multiple hosts and production scheduler distributions. This is a controlled measurement, not a newly discovered product flaw.
