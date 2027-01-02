# Claim register · accessed 2 January 2027 WIB

Source facts, opened and checked

* [SQLite PRAGMAs](https://www.sqlite.org/pragma.html) • live documentation, unversioned, sections quick_check (line 717), integrity_check (516), foreign_key_check (374–378). Quick omits index/table consistency and uniqueness checks. Integrity does not check foreign keys. The FK pragma returns violating rows. These are scope statements, not measurements. Tested engine 3.55.0.
* [CPython 3.12.16 unicodedata](https://docs.python.org/3.12/library/unicodedata.html) • introduction, name, lookup, category, combining and unidata_version. Python distributes the compiled UCD 15.0.0 that supplies the data here.
* [UnicodeData.txt 15.0.0](https://www.unicode.org/Public/15.0.0/ucd/UnicodeData.txt) • official records including initial control placeholders. [UAX 44 revision 30](https://www.unicode.org/reports/tr44/tr44-30.html) • UnicodeData.txt field definitions and derived names. Python expands algorithmic names and excludes placeholder-only names. The text file was inspected for provenance. The evaluated bytes are the canonical Python export, not this upstream text.
* [Unicode License v3](https://www.unicode.org/license.txt) • permission notice. No upstream character table or database bundled. Rebuild locally with the interpreter's licensed data. Keep upstream notices with any separately redistributed data.

Observations • raw/results.csv contains measured local durations. raw/stress.csv contains responses to labeled fixtures. See README for the primary, pilot and replay distinction. Independent checks in verify.py and test_restore.py.

Inference • a cost threshold is conditional on loss, fault mix and catalog shape. No source establishes the assumed rates. Untested • availability under active writes, hostile database files, real restore prevalence, physical corruption coverage, cold disks and provenance guarantees.
