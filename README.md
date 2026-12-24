# secure-refurb
A Python tool used for checking Linux computer readiness and generating system reports.

## Current features

- Displays operating system, processor architecture, and Python version.
- Checks available disk space against a configurable threshold.
- Saves system information and disk-space result to 'report.json'.
- Rejects negative, infinite, and NaN minimum disk-space thresholds.
- Supports `--output` to choose the JSON report destination.
- Reports saving errors clearly and returns exit status 1 when saving fails.
- Checks Linux memory capacity against a minimum requirement of 4 GiB.
- Detects UFW firewall status and handles insufficient permissions gracefully.

## Running the tool

Requires Python 3.10 or newer. No additional packages are necessary.

```bash
python3 secure_refurb.py
```

The report is saved in the current working directory. Each run replaces the previous report.

Choose a report filename:
```bash
python3 secure_refurb.py --output my-report.json
```

Without `--output`, the report is saved as `report.json` in the current reporting directory. Each run replaces the destination file. The destination folder must already exist.

## Project status
*Last updated: December 23, 2026*

SecureRefurb currently performs disk-space, memory-capacity, and UFW firewall status checks.

All 20 unit tests passed on Ubuntu 26.04.1 LTS with Python 3.14.4
on a physical Lenovo ThinkPad T14 Gen 2.

The firewall check is read-only. If UFW cannot be queried, the report records an unknown status and the associated error without interrupting report generation.

The next milestone is expanded firewall test coverage and continued development of remote testing.

See [ROADMAP.md](ROADMAP.md) for the development plan.

## Testing

Run the automated tests from the repository directory:

```bash
python3 -m unittest -v
```
## Ubuntu validation

Validated on October 29, 2026 using Ubuntu Server in UTM.

- Ubuntu: 24.04.5 LTS
- Architecture: ARM64 (`aarch64`)
- Python: 3.12.3
- Automated tests: all 14 passed
- Report: `ubuntu-report.json` generated and parsed successfully
- Disk check: passed with 51.9 GiB available against a 20 GiB minimum
- No code changes were required for this run.

## Physical hardware validation

Validated on November 17, 2026 using Ubuntu Desktop on a refurbished Lenovo ThinkPad T14 Gen 2 Intel.

- Hardware: Core-i5-1145G7, 16 GB RAM, 256 GB SSD
- Architecture: x86_64
- Python: 3.12.3
- Automated tests: all 14 passed
- Report: 'thinkpad-report.json' generated and parsed successfully
- Disk check: passed with 86.0 GiB available against a 20 GiB minimum

## Memory-capacity validation

Validated on November 23, 2026 using Ubuntu Desktop on a refurbished Lenovo ThinkPad T14 Gen 2 Intel.

- All 18 automated tests passed on macOS and Ubuntu.
- The ThinkPad reported 15.3 GiB of usable memory.
- The memory-capacity check passed against the default 4 GiB minimum.
- On macOS, the Linux memory check reports an unknown result with an explaination that it was because `/proc/meminfo` is unavailable. 