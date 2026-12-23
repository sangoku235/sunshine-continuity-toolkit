# Practical continuity verification use cases

Sunshine Continuity Toolkit (SCT) is a free, offline technical verification CLI. These examples use synthetic data and do not require a login or institutional evaluation.

## 1. Check restored backup contents

**Question:** Are the files in a restored folder byte-for-byte identical to the expected backup baseline?

```sh
python -m sct --output baseline.json manifest examples/backup
python -m sct recovery baseline.json examples/restored
```

A successful check means the specific listed files and paths match the baseline. It does **not** show that business services, access permissions, operational dependencies or decision authority are recovered. Store the baseline outside the scanned folder in trusted storage.

## 2. Detect a changed or missing file

```sh
python -m sct integrity baseline.json examples/restored
```

Use a baseline created from a known-good directory. Exit 0 means the specific comparison passed; exit 1 indicates discrepancies; exit 2 means invalid input or an operational error. Changes made concurrently with scanning are outside this beta's threat model.

## 3. Reconcile exported records

```sh
python -m sct records examples/expected.csv examples/actual.csv id
```

The example intentionally returns discrepancies. SCT compares exact strings using a unique, nonempty record key, detecting missing, unexpected and changed records. It does not interpret accounting rules or resolve disputed source-of-truth decisions.

## 4. Check declared file dependencies

```sh
python -m sct --output report.json dependencies examples/required.json examples/restored
python -m sct evidence report.json
```

This checks declared file presence and validates the consistency of a structured report. It does not validate network services, organization-wide dependency graphs, or the authenticity of submitted evidence.

## When the free tool is enough

Use SCT independently when a technical check answers your question. No account, sales call, enterprise license or telemetry is required.

## When the problem is institutional

Organizations may also need accountable approval, recovery authority, cross-team handovers, evidence governance and continuity across people and systems. Those are different problems from comparing files or CSV records.

For institutional evaluation, see [Sunshine Multiverse](https://sunshinemultiverse.com/enterprise.html). Any enterprise offers remain subject to release authorization and human review. Agents may compare offers and draft evaluation requests, but cannot order, sign, pay or activate.

## Trust boundaries

No independent human security certification is claimed. SCT does not certify full recovery, repair data, authenticate evidence or protect against hostile filesystem races. Reports can include sensitive filenames or record identifiers; inspect before sharing. The Apache 2.0 license covers only this standalone toolkit—not the Canon Library, enterprise architecture or other Sunshine/Light assets.
