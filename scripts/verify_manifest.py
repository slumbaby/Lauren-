#!/usr/bin/env python3
"""Verify SHA256SUMS.txt from the repository root."""
from pathlib import Path
import hashlib

root = Path(__file__).resolve().parents[1]
manifest = root / "SHA256SUMS.txt"
if not manifest.is_file():
    raise SystemExit("SHA256SUMS.txt is missing")
errors = []
checked = 0
for line in manifest.read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    expected, rel = line.split("  ", 1)
    path = (root / rel).resolve()
    if not path.is_relative_to(root):
        errors.append(f"unsafe path: {rel}")
        continue
    if not path.is_file():
        errors.append(f"missing: {rel}")
        continue
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    checked += 1
    if actual != expected:
        errors.append(f"hash mismatch: {rel}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"PASS: {checked} files match SHA256SUMS.txt")
