"""CLI entrypoint for repo-health."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .scanner import scan_repository
from .report import print_terminal_summary, write_json_report, write_markdown_report


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="repo-health", description="Repository health scanner")
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan_parser = subparsers.add_parser("scan", help="Scan a repository")
    scan_parser.add_argument("path", nargs="?", default=".", help="Target repository path (default: .)")
    scan_parser.add_argument("--json", action="store_true", help="Also write report.json")
    scan_parser.add_argument("--md", dest="md", action="store_true", default=True, help="Write REPORT.md (default: true)")
    scan_parser.add_argument("--no-md", dest="md", action="store_false", help="Disable REPORT.md output")
    scan_parser.add_argument(
        "--fail-on-secrets",
        action="store_true",
        help="Exit with code 2 if any high-severity secret finding is detected",
    )
    scan_parser.add_argument(
        "--min-score",
        type=int,
        default=None,
        metavar="INT",
        help="Exit with code 1 if score is below INT",
    )

    return parser


def _run_scan(args: argparse.Namespace) -> int:
    target = Path(args.path).resolve()
    if not target.exists() or not target.is_dir():
        print(f"Error: path is not a directory: {target}", file=sys.stderr)
        return 3

    report = scan_repository(target)
    print_terminal_summary(report, use_color=True)

    if args.md:
        write_markdown_report(report, target / "REPORT.md")
    if args.json:
        write_json_report(report, target / "report.json")

    has_secret = any(f.check_id == "secrets" and f.severity == "HIGH" for f in report.findings)
    if args.fail_on_secrets and has_secret:
        return 2

    if args.min_score is not None and report.score < args.min_score:
        return 1

    return 0


def main() -> None:
    """Entrypoint for `repo-health` executable."""
    parser = _build_parser()
    args = parser.parse_args()

    if args.command == "scan":
        raise SystemExit(_run_scan(args))

    raise SystemExit(0)


if __name__ == "__main__":
    main()
