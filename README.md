# QNX IFS Review

Compare the contents of two QNX 8.0 image filesystems before deploying a new
build. The report lists added and removed paths, size changes in bytes, and
changed symbolic-link destinations. A CI job can require named files and retain
the JSON report for the release reviewer.

## Try the example

Requires Python 3.9 or newer and uses only the standard library.

```sh
python3 -m unittest -v
python3 ifs_review.py fixtures/baseline.txt fixtures/candidate.txt \
  --require 'proc/boot/board mode.cfg'
```

The second command exits 1. The candidate drops the required configuration
file, enlarges the telemetry executable by 128 bytes, and retargets the sensor
library link.

Follow the [release-gate codelab](CODELAB.md) to try both outcomes and
apply the check to two builds.

## Check your own build

On a host with a valid QNX SDP 8.0 license, generate the two listings first.
Keep both commands at default verbosity.

```sh
dumpifs known-good.ifs > baseline.txt &&
dumpifs candidate.ifs > candidate.txt &&
python3 ifs_review.py baseline.txt candidate.txt \
  --require proc/boot/telemetry > ifs-report.json
```

Run the comparison on a Python host. It accepts UTF-8 listings and
BOM-marked UTF-16 listings, including files redirected by Windows
PowerShell 5.1. Use one `--require` per required image
path. Exit status is 0 when all required paths are present, 1 when a required
path is missing, and 2 when a listing is unreadable or malformed.

The sample uses synthetic fixtures based on QNX’s documented default listing.
The comparison checks names, sizes and link destinations from the listing.
Actual file contents and on-target boot behavior need separate validation.

[QNX SDP 8.0 dumpifs reference](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/d/dumpifs.html)

Contact [Jeremy Carter](mailto:jeremy@jeremycarter.ca).
