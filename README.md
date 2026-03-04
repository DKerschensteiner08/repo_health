# repo-health

`repo-health` is a Python CLI tool that scans a repository and generates a health report with a score and actionable findings.

## Requirements

- Python 3.10+

## Install (editable)

```bash
pip install -e .
```

## Usage

```bash
repo-health scan [path] [--json] [--md] [--no-md] [--fail-on-secrets] [--min-score INT]
```

### Examples

Scan current directory and write `REPORT.md`:

```bash
repo-health scan
```

Scan a specific repo and also write JSON:

```bash
repo-health scan /path/to/repo --json
```

Fail CI if secrets are found:

```bash
repo-health scan . --fail-on-secrets
```

Fail CI if score is below threshold:

```bash
repo-health scan . --min-score 80
```

## What it checks

1. Required files (`README.md`, `LICENSE`, `.gitignore`)
2. Junk folders (`node_modules`, `.venv`, `dist`, `build`)
3. Large files (>10 MB)
4. TODO/FIXME count (warns when over 20)
5. Basic secret patterns (HIGH severity)
6. Test folder and test file presence
7. CI workflow presence in `.github/workflows`

## Outputs

- Terminal summary (colored)
- `REPORT.md` (default)
- `report.json` (when `--json` is provided)
