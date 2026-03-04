"""Rendering and persistence helpers for scan reports."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

from .scanner import ScanReport


_COLOR = {
    "reset": "\033[0m",
    "green": "\033[32m",
    "yellow": "\033[33m",
    "red": "\033[31m",
    "blue": "\033[34m",
    "bold": "\033[1m",
}


def _colorize(text: str, color: str, enabled: bool = True) -> str:
    if not enabled:
        return text
    return f"{_COLOR[color]}{text}{_COLOR['reset']}"


def print_terminal_summary(report: ScanReport, use_color: bool = True) -> None:
    """Print a concise colored terminal summary."""
    high_count = sum(1 for finding in report.findings if finding.severity == "HIGH")
    warn_count = sum(1 for finding in report.findings if finding.severity == "WARN")
    info_count = sum(1 for finding in report.findings if finding.severity == "INFO")

    if report.score >= 85:
        score_color = "green"
    elif report.score >= 60:
        score_color = "yellow"
    else:
        score_color = "red"

    print(_colorize("Repo Health Report", "bold", use_color))
    print(f"Path: {report.metadata.scanned_path}")
    print(f"Timestamp (UTC): {report.metadata.timestamp}")
    print(f"Score: {_colorize(str(report.score), score_color, use_color)}/100")
    print(
        "Findings: "
        + " ".join(
            [
                _colorize(f"HIGH={high_count}", "red", use_color),
                _colorize(f"WARN={warn_count}", "yellow", use_color),
                _colorize(f"INFO={info_count}", "blue", use_color),
            ]
        )
    )


def write_markdown_report(report: ScanReport, output: Path) -> None:
    """Write REPORT.md in the required format."""
    grouped: dict[str, list] = defaultdict(list)
    for finding in report.findings:
        grouped[finding.severity].append(finding)

    lines: list[str] = [
        "# Repository Health Report",
        "",
        "## Summary",
        f"- Scanned path: `{report.metadata.scanned_path}`",
        f"- Timestamp (UTC): `{report.metadata.timestamp}`",
        f"- Total findings: `{len(report.findings)}`",
        "",
        "## Score",
        f"- Overall score: **{report.score}/100**",
        "",
        "## Findings",
    ]

    for severity in ("HIGH", "WARN", "INFO"):
        items = grouped.get(severity, [])
        lines.append(f"### {severity}")
        if not items:
            lines.append("- None")
            continue
        for finding in items:
            location = ""
            if finding.path and finding.line:
                location = f" (`{finding.path}:{finding.line}`)"
            elif finding.path:
                location = f" (`{finding.path}`)"
            lines.append(f"- {finding.message}{location}")
        lines.append("")

    lines.extend(["## File lists"])
    if not report.file_lists:
        lines.append("- None")
    else:
        for key, paths in sorted(report.file_lists.items()):
            lines.append(f"### {key}")
            for path in paths:
                lines.append(f"- `{path}`")
            lines.append("")

    lines.extend(
        [
            "## How to fix",
            "- Add missing repo baseline files: `README.md`, `LICENSE`, `.gitignore`.",
            "- Remove generated or dependency folders from version control and keep them ignored.",
            "- Move large assets to release artifacts, package registries, or LFS if needed.",
            "- Burn down TODO/FIXME backlog by creating tracked issues and cleaning stale notes.",
            "- Rotate and revoke exposed secrets immediately, then move secrets to environment/config stores.",
            "- Add a `tests/` directory with meaningful automated tests.",
            "- Add CI workflows under `.github/workflows/` to run checks on pull requests.",
            "",
        ]
    )

    output.write_text("\n".join(lines), encoding="utf-8")


def write_json_report(report: ScanReport, output: Path) -> None:
    """Write JSON representation of the report."""
    output.write_text(json.dumps(report.to_dict(), indent=2), encoding="utf-8")
