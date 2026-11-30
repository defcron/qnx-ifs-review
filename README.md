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

The codelab uses synthetic fixtures. The host tool was also checked against
both default listing examples published by QNX. Each example compared against
itself produces an empty diff. Comparing the utility reference example
against the image-building guide example flags the original kernel path as
missing when required and reports the new kernel path as added.

These are format checks run on saved text. Actual file contents and on-target
boot behavior need separate validation.

[QNX SDP 8.0 dumpifs reference](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.utilities/topic/d/dumpifs.html)
· [QNX SDP 8.0 image-building guide](https://qnx.com/developers/docs/8.0/com.qnx.doc.neutrino.building/topic/os_images/image_build.html)

Contact [Jeremy Carter](mailto:jeremy@jeremycarter.ca).

## Support development

Support maintenance, new QNX listing fixtures, and CI compatibility checks
through [Jeremy Carter’s GitHub Sponsors](https://github.com/sponsors/defcron)
or [gptenv’s GitHub Sponsors](https://github.com/sponsors/gptenv).
