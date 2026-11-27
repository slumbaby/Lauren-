# Recovery verification log — 26 November 2026

## Environment checks performed

| Check | Command / method | Result |
|---|---|---|
| Original ZIP integrity | Python `zipfile.ZipFile.testzip()` on each ZIP included in the package | PASS for all inspected ZIPs |
| B1/B2 source syntax | `python -m py_compile b1_format.py b2_bit_fabric.py` | PASS |
| B2 V80 folder verifier | `bash VERIFY_WORKING_FOLDER.sh` from extracted `B2_LAUREN_working/` | PASS; two recorded searches, both exhaustive over 65,536 inputs |
| V80 targeted 58027 test | `python V80_release/test_58027_3plus0.py` | PASS; search found candidate; exhaustive 65,536 agreement; expression SHA-256 `00333d02b73556c6bc34303cfd5fc79d1a7f91a54098c3186b591c3734b117e0` |
| V78 patch test | `PYTHONPATH=core:V80_release:patches python tests/test_58027_v78_patch.py` | PASS; exhaustive 65,536 agreement; same expression SHA-256 |
| V78 static interface test | `node tests/verify_interface.mjs` from extracted `site9/` | PASS: project links, offline/local-only boundary, invalid-input rejection, valid transition, content insertion, and focus handling |

## Invocation note

The first attempt to run `tests/test_58027_v78_patch.py` without the required `PYTHONPATH` failed with `ModuleNotFoundError: No module named 'V58_release'`. It was rerun with the documented path `PYTHONPATH=core:V80_release:patches` and passed. The initial invocation was an environment/path error, not a failing assertion.

## Limits

These tests cover the recovered V80 solver artifact and the recovered V78 static interface artifact. They do **not** execute the November 21 Codex PR source because that source tree was not found in the available backups. They do not test live Cloudflare availability or deploy anything.
