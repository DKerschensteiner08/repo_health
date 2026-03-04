"""Repository scanner orchestration."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .checks import (
    CheckResult,
    DEFAULT_IGNORES,
    Finding,
    check_ci_workflows,
    check_junk_folders,
    check_large_files,
    check_required_files,
    check_secrets,
    check_tests,
    check_todo_fixme,
    iter_repo_files,
)


@dataclass(frozen=True)
class ScanMetadata:
    """Metadata for a repository scan run."""

    scanned_path: str
    timestamp: str


@dataclass(frozen=True)
class ScanReport:
    """Final scan report including score and all findings."""

    score: int
    findings: list[Finding]
    check_penalties: dict[str, int]
    metadata: ScanMetadata
    file_lists: dict[str, list[str]]

    def to_dict(self) -> dict[str, Any]:
        """Convert report to JSON-serializable dictionary."""
        return {
            "score": self.score,
            "findings": [asdict(finding) for finding in self.findings],
            "check_penalties": self.check_penalties,
            "file_lists": self.file_lists,
            "metadata": asdict(self.metadata),
        }


def _collect_file_lists(results: list[CheckResult]) -> dict[str, list[str]]:
    """Build path lists by check from findings that include a file path."""
    lists: dict[str, list[str]] = {}
    for result in results:
        paths = [f.path for f in result.findings if f.path]
        if not paths:
            continue
        lists[result.check_id] = sorted(set(paths))
    return lists


def scan_repository(path: Path, ignore_dirs: set[str] | None = None) -> ScanReport:
    """Scan a repository path and return a scored report."""
    root = path.resolve()
    ignores = ignore_dirs or DEFAULT_IGNORES
    files = list(iter_repo_files(root, ignores))

    results = [
        check_required_files(root),
        check_junk_folders(root),
        check_large_files(root, files),
        check_todo_fixme(root, files),
        check_secrets(root, files),
        check_tests(root),
        check_ci_workflows(root),
    ]

    total_penalty = sum(result.penalty for result in results)
    score = max(0, 100 - total_penalty)
    findings: list[Finding] = [finding for result in results for finding in result.findings]

    return ScanReport(
        score=score,
        findings=findings,
        check_penalties={result.check_id: result.penalty for result in results},
        metadata=ScanMetadata(
            scanned_path=str(root),
            timestamp=datetime.now(timezone.utc).isoformat(),
        ),
        file_lists=_collect_file_lists(results),
    )
