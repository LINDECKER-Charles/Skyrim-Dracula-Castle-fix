"""Offline checks and local preview of the Nexus Mods page.

`check` reads the declaration (`release/nexus.json`), the text of the page (`docs/nexus/`) and the changes of a version,
without any network access: CI runs it on every build, so a page or a version that Nexus would refuse fails on its
pull request. A version whose changelog section is still `Unreleased` is reported as a warning (exit code 0, or 1 with
`--strict`), since nothing is released yet. `preview` writes a standalone HTML page of the page text, to read it before
pasting it into Nexus. Nothing here publishes anything."""

import argparse
import os
import sys
from pathlib import Path

from .changelog import changes_of, read_changelog
from .declaration import ROOT, declared, read_declarations
from .page import DEFAULT_PREVIEW, check_page, render_preview
from .versions import release_version

VERSION_HELP = "mod version (PatchVersion.Current)"


def parse_arguments(argv):
    parser = argparse.ArgumentParser(prog="python -m release.nexus",
                                     description="Offline checks and preview of the Nexus Mods page.")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="check the Nexus page, its file declaration and the version's changes")
    check.add_argument("--version", required=True, help=VERSION_HELP)
    check.add_argument("--file", help="file of release/nexus.json (default: all)")
    check.add_argument("--strict", action="store_true", help="fail on warnings too (a version still Unreleased)")
    preview = commands.add_parser("preview", help="write an offline HTML preview of the Nexus page text")
    preview.add_argument("--version", required=True, help=VERSION_HELP)
    preview.add_argument("--out", type=Path, default=DEFAULT_PREVIEW, help=f"output file (default: {DEFAULT_PREVIEW})")
    return parser.parse_args(argv)


def warn(message, stream):
    # GitHub Actions turns this prefix into an annotation of the run.
    prefix = "::warning::" if os.environ.get("GITHUB_ACTIONS") == "true" else "warning: "
    print(f"{prefix}{message}", file=stream)


def check(options, root, stdout, stderr):
    """Prints one line per declared file; returns the warnings found."""
    version = release_version(options.version)
    declarations = read_declarations(root / "release/nexus.json", root)
    files = [declared(declarations, options.file)] if options.file is not None else list(declarations.values())
    changes, unreleased = read_changelog(root / ".github/CHANGELOG.md")
    lines = changes_of(changes, version)
    check_page(root)
    warnings = []
    if version in unreleased:
        warnings.append(f"CHANGELOG.md section [{version}] is Unreleased: nothing is released yet.")
    for declaration in files:
        print(f"Nexus Mods file {declaration.key}: '{declaration.display_name_of(version)}' "
              f"({declaration.archive_name_of(version)}), {len(lines)} change(s), "
              f"page {declaration.page or 'not created yet'}.", file=stdout)
    for message in warnings:
        warn(message, stderr)
    return warnings


def main(argv=None, stdout=None, stderr=None, root=ROOT):
    options = parse_arguments(argv)
    stdout, stderr = stdout or sys.stdout, stderr or sys.stderr
    try:
        if options.command == "preview":
            print(f"Nexus Mods page preview: {render_preview(release_version(options.version), options.out, root)}",
                  file=stdout)
            return 0
        warnings = check(options, root, stdout, stderr)
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(f"Nexus Mods check refused: {error}", file=stderr)
        return 1
    if warnings and options.strict:
        print("Nexus Mods check refused: warnings are errors with --strict.", file=stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
