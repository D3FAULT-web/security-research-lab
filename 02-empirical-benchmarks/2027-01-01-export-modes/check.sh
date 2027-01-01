#!/bin/sh
set -eu
sha256sum -c checksums.sha256
python -B -m unittest -v
python -B verify.py
(cd repeat && python -B ../verify.py)
