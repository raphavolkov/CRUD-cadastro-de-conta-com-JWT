from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent

EXTENSIONS = {
    ".html", ".js", ".css", ".py", ".json",
    ".md", ".txt", ".yml", ".yaml", ".toml",
    ".ini", ".sql", ".ps1",
}

EXCLUDED_DIRS = {
    ".git", ".venv", "venv", "node_modules",
    "__pycache__", ".pytest_cache",
}

PATTERNS = [
    re.compile(r"\u00c3[\u0080-\u00bf]"),
    re.compile(r"\u00c2[\u0080-\u00bf]"),
    re.compile(r"\u00e2\u20ac"),
    re.compile(r"\u00f0\u0178"),
    re.compile(r"\ufffd"),
]


def should_skip(path):
    relative = path.relative_to(ROOT)

    if any(part.lower() in EXCLUDED_DIRS for part in relative.parts):
        return True

    if any(
        part.lower().startswith("backup-encoding-")
        for part in relative.parts
    ):
        return True

    name = path.name.lower()

    return (
        ".encoding-backup." in name
        or ".before-utf8-fix." in name
    )


def main():
    errors = []
    checked = 0

    for path in ROOT.rglob("*"):
        if not path.is_file() or should_skip(path):
            continue

        if path.suffix.lower() not in EXTENSIONS:
            continue

        checked += 1

        try:
            content = path.read_bytes().decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(
                f"{path.relative_to(ROOT)}: invalid UTF-8: {exc}"
            )
            continue

        for line_number, line in enumerate(content.splitlines(), 1):
            if any(pattern.search(line) for pattern in PATTERNS):
                errors.append(
                    f"{path.relative_to(ROOT)}:{line_number}: "
                    "possible mojibake"
                )

    print(f"Files checked: {checked}")

    if errors:
        print("\nPROBLEMS FOUND:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("OK: valid UTF-8.")
    print("OK: no known mojibake patterns found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
