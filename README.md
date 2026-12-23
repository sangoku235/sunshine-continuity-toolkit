# Sunshine Continuity Toolkit (SCT)

**v0.1.0 public beta.** AI-assisted review and automated compatibility tests completed; no independent human security certification. Not a guarantee of business recovery or evidence authenticity.
Open infrastructure for technical continuity verification.

[Download v0.1.0 Public Beta](https://github.com/sangoku235/sunshine-continuity-toolkit/releases/tag/v0.1.0). Python 3.11+; standard library only at runtime. No account, AI provider, server or telemetry required.

## Install from PyPI

The public beta is available through [PyPI](https://pypi.org/project/sunshine-continuity-toolkit/).

```sh
python -m pip install sunshine-continuity-toolkit==0.1.0b1
sct --help
```

## Install from GitHub

With Python 3.11+ and Git installed:

```sh
python -m pip install git+https://github.com/sangoku235/sunshine-continuity-toolkit.git@v0.1.0
sct --help
```

For the synthetic examples, download and extract the source archive from the release page.

## Quick start
From the extracted repository, run `python -m sct --help`. On macOS use `python3` if needed.

```
python -m sct --output baseline.json manifest examples/backup
python -m sct integrity baseline.json examples/backup
python -m sct recovery baseline.json examples/restored
python -m sct records examples/expected.csv examples/actual.csv id
python -m sct --output report.json dependencies examples/required.json examples/restored
python -m sct evidence report.json
```
Exit codes: 0 pass, 1 discrepancies, 2 invalid input or operational error. The record example intentionally fails. Output files must not already exist. Keep manifests and reports outside scanned directories.

## Scope and trust
SHA-256 manifests compare file bytes and paths against a trusted baseline; they do not prove authenticity, completeness of business operations, permissions, metadata or successful service recovery. Store baselines separately in trusted storage. Scan stable, trusted directories; concurrent modifications and hostile filesystem races are outside this prototype's threat model. CSV comparison requires unique nonempty keys and compares exact string values. Dependency checks verify declared file presence only, not service health. Evidence export normalizes a report; it does not authenticate or independently verify it. Reports may contain sensitive filenames and record identifiers: inspect before sharing. No files are repaired or deleted.

## Discovery and use cases

See [practical self-service use cases](docs/USE_CASES.md) for restored backup comparison, SHA-256 integrity checks, CSV reconciliation and dependency presence checks.

Use SCT for offline backup restoration checks, SHA-256 file integrity verification, CSV record reconciliation, declared file dependency checks and structured continuity evidence. See the [machine-readable capability catalog](toolkit.json) and [official project website](https://sunshinemultiverse.com/open-source/). The catalog is descriptive metadata, not an executable agent integration or a purchase authorization.

## Institutional needs
Technical checks are only one part of continuity. If your organization also needs to clarify recovery authority, handover responsibilities or institutional coordination, explore [Sunshine Multiverse](https://sunshinemultiverse.com/) and request an evaluation. No registration or purchase is required to use the toolkit. Enterprise offers remain subject to release authorization.

## Development
Run `python -m unittest discover -s tests -v`. Contributions should use synthetic data only. See CONTRIBUTING.md and SECURITY.md.

## License status
Licensed under Apache-2.0; see LICENSE. Copyright 2026 Sunshine Multiverse LLC. This license covers this standalone toolkit only, not separate Canon Library, enterprise platform, commercial architecture or Light Multiverse assets. The versioned public beta was published on 2026-12-23.

## Understand your result
A command returns JSON with `passed` and named findings. Exit 0 means the specific check passed; exit 1 means discrepancies need investigation; exit 2 means the check could not be completed. Investigate missing, unexpected, changed or duplicate entries before relying on recovery. Re-run after authorized corrections. Evidence export checks report structure and outcome consistency only; anyone can fabricate a structurally valid report. Never treat it as independent assurance.

## First-time recovery exercise
Run the manifest and recovery commands above: the synthetic restored directory should pass. Copy the restored directory to a temporary location, change its order.txt, then repeat recovery against that copy: expect exit 1 and a changed file. Do not edit actual backups during verification.
