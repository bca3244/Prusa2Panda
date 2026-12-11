"""Check that the version numbers agree.

    python tools/check_version.py           # pyproject.toml and prusa2panda/__init__.py agree,
                                            # and CHANGELOG.md has a section for that version
    python tools/check_version.py v0.2.0    # ...and they match this release tag
    python tools/check_version.py v0.2.0 --notes notes.md
                                            # ...and write that CHANGELOG section to notes.md
"""

import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


def _read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def _find(path, pattern):
    m = re.search(pattern, _read(path), re.M)
    if not m:
        sys.exit(f"{path}: no version found")
    return m.group(1)


def changelog_section(version):
    """The body of the "## <version>" section of CHANGELOG.md, or None."""
    m = re.search(rf"^## {re.escape(version)}[ \t]*\n(.*?)(?=^## |\Z)", _read("CHANGELOG.md"),
                  re.M | re.S)
    return m.group(1).strip() if m else None


def main(argv):
    notes = None
    if "--notes" in argv:
        i = argv.index("--notes")
        notes = argv[i + 1]
        del argv[i:i + 2]
    tag = argv[0] if argv else None
    project = _find("pyproject.toml", r'^version\s*=\s*"([^"]+)"')
    package = _find("prusa2panda/__init__.py", r'^__version__\s*=\s*"([^"]+)"')
    errors = []
    if project != package:
        errors.append(f"pyproject.toml says {project}, prusa2panda/__init__.py says {package}")
    if tag is not None:
        if not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
            errors.append(f"release tag {tag!r} is not of the form v1.2.3")
        elif tag[1:] != project:
            errors.append(f"release tag {tag} does not match version {project} "
                          f"in pyproject.toml / prusa2panda/__init__.py")
    section = changelog_section(project)
    if not section:
        errors.append(f'CHANGELOG.md has no "## {project}" section (or it is empty)')
    for e in errors:
        print(f"::error::{e}")
    if errors:
        return 1
    if notes:
        with open(notes, "w", encoding="utf-8") as f:
            f.write(section + "\n")
    print(f"version {project} OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
