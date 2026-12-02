#!/usr/bin/env python3
"""verify_package.py -- verify this package against SHA256SUMS.

Recomputes the SHA-256 of every file listed in SHA256SUMS, then independently re-derives
the bundled example's canonical seal and compares it to its sidecar. Standard library
only; no network, no writes.

Usage:
    python verify_package.py            # verify the package this script sits in
    python verify_package.py <dir>      # verify another unpacked copy

Exit codes: 0 = everything matches, 1 = at least one mismatch or missing file.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

__version__ = "1.0.0"

MARKER = re.compile(rb'^## \d+\. Seal', re.M)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def canonical_prefix_hash(path: Path) -> str | None:
    """Re-derive the canonical-prefix seal independently of seal_prereg.py."""
    raw = path.read_bytes().replace(b'\r\n', b'\n')
    m = MARKER.search(raw)
    if m is None:
        return None
    return hashlib.sha256(raw[:m.start()].rstrip() + b'\n').hexdigest()


def verify_manifest(root: Path) -> tuple[int, int, int]:
    manifest = root / 'SHA256SUMS'
    if not manifest.is_file():
        print(f'FATAL: no SHA256SUMS in {root}')
        return 0, 0, 1
    ok = bad = missing = 0
    for line in manifest.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split(None, 1)
        if len(parts) != 2:
            continue
        expect, rel = parts[0].strip().lower(), parts[1].strip()
        target = root / rel
        if not target.is_file():
            print(f'  MISSING   {rel}')
            missing += 1
            continue
        actual = sha256_file(target)
        if actual == expect:
            print(f'  OK        {rel}')
            ok += 1
        else:
            print(f'  MISMATCH  {rel}\n            expected {expect}\n            actual   {actual}')
            bad += 1
    return ok, bad, missing


def verify_example_seal(root: Path) -> bool:
    prereg = root / 'EXAMPLE' / 'PRE_REGISTRATION.md'
    sidecar = root / 'EXAMPLE' / 'PRE_REGISTRATION.md.sha256'
    if not prereg.is_file() or not sidecar.is_file():
        print('  SKIP      example seal (files not present)')
        return True
    recorded = sidecar.read_text(encoding='utf-8').splitlines()[0].split()[0].strip().lower()
    computed = canonical_prefix_hash(prereg)
    if computed is None:
        print('  FAIL      example seal: no line-anchored "## NN. Seal" marker found')
        return False
    if computed == recorded:
        print(f'  OK        example canonical seal reproduces ({computed[:16]}...)')
        return True
    print(f'  FAIL      example canonical seal\n            sidecar  {recorded}\n            computed {computed}')
    return False


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else Path(__file__).resolve().parent
    version = (root / 'VERSION').read_text(encoding='utf-8').strip() if (root / 'VERSION').is_file() else '?'
    print(f'MethodSeal v{version}')
    print(f'Verifying {root}\n')

    print('Manifest:')
    ok, bad, missing = verify_manifest(root)
    print('\nSeal reproduction:')
    seal_ok = verify_example_seal(root)

    print(f'\n{ok} verified, {bad} mismatched, {missing} missing; '
          f'example seal {"reproduces" if seal_ok else "DOES NOT reproduce"}.')
    if bad or missing or not seal_ok:
        print('RESULT: FAIL -- do not trust this copy. Re-download and compare the '
              'published SHA256SUMS hash.')
        return 1
    print('RESULT: PASS -- every file matches the manifest and the seal algorithm '
          'reproduces the bundled example.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv))
