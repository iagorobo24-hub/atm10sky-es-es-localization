"""Verify the exact published candidate 191 (read-only, no dependencies).

This checks artifact identity and top-level key uniqueness/count, not a full
SNBT parser and not an independent comparison against the English pack.
"""
import argparse
import hashlib
from pathlib import Path
import re
import sys
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_SHA = "276dc8389226097fc726d77a5d9412f339277518ec23417a6eefa48044868209"
EXPECTED_KEYS = 6599
KEY_RE = re.compile(r"^\t([^\t\s:{}]+):", re.MULTILINE)


def inspect(path):
    raw = Path(path).read_bytes()
    canonical = raw.replace(b"\r\n", b"\n")
    text = canonical.decode("utf-8")
    keys = KEY_RE.findall(text)
    duplicates = sorted(k for k, n in Counter(keys).items() if n > 1)
    return {
        "sha": hashlib.sha256(canonical).hexdigest(),
        "keys": len(keys),
        "unique": len(set(keys)),
        "duplicates": duplicates,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=ROOT / "es_es.snbt")
    args = parser.parse_args()
    try:
        result = inspect(args.path)
    except (OSError, UnicodeError) as error:
        print(f"FAIL: unable to inspect UTF-8 artifact: {type(error).__name__}", file=sys.stderr)
        return 1
    print(f"SHA-256 (LF): {result['sha']}")
    print(f"Top-level keys: {result['keys']}; unique: {result['unique']}; duplicates: {len(result['duplicates'])}")
    if (result["sha"] != EXPECTED_SHA or result["keys"] != EXPECTED_KEYS
            or result["unique"] != EXPECTED_KEYS):
        print("FAIL: artifact does not match the published candidate 191", file=sys.stderr)
        return 1
    print("PASS: exact candidate 191 (normalized CRLF/LF), 6599 unique top-level keys.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
