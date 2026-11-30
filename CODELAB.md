# Catch a missing boot file before publishing a QNX 8.0 image

Use the QNX SDP 8.0 image listing to check required files in a build
pipeline. Run this lab on a desktop host with Python 3.9 or newer. The
synthetic listings let you try the check before using a licensed SDK.

## Check the candidate image

Clone this repository and run the comparison from its root.

```sh
git clone https://github.com/defcron/qnx-ifs-review.git
cd qnx-ifs-review
python3 ifs_review.py fixtures/baseline.txt fixtures/candidate.txt \
  --require 'proc/boot/board mode.cfg' > ifs-report.json
status=$?
printf 'Image review exit status: %s\n' "$status"
cat ifs-report.json
```

Expect exit status 1. The required board configuration is missing. The
report also shows that the telemetry executable grew from 768 to 896
bytes and the sensor library link changed its target.

## Compare the known-good image to itself

```sh
python3 ifs_review.py fixtures/baseline.txt fixtures/baseline.txt \
  --require 'proc/boot/board mode.cfg'
```

Expect exit status 0 and empty change lists. An unreadable or malformed
listing exits 2 with a diagnostic on stderr.

## Apply the check to your own builds

On a build host with QNX SDP 8.0, generate fresh listings from the
approved and candidate QNX 8.0 images at default verbosity. Choose your
required paths from the approved image. The comparison works the same
way for listings from images targeted at hardware or QEMU.

```sh
dumpifs known-good.ifs > baseline.txt &&
dumpifs candidate.ifs > candidate.txt &&
python3 ifs_review.py baseline.txt candidate.txt \
  --require 'proc/boot/board mode.cfg' > ifs-report.json
```

Gate deployment on the command status and retain the JSON report even
when status 1 identifies missing files. Save stderr to keep diagnostics
on malformed input. Keep checksum and boot tests in the release pipeline
to cover file contents and runtime behavior.

See the [QNX SDP 8.0 dumpifs reference](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/d/dumpifs.html)
for the listing format.
