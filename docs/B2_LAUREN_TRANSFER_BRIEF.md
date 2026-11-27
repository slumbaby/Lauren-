# B2 / LAUREN — Project Transfer Brief

**Prepared:** 2026-10-30  
**Destination:** B12 editor (external continuation environment)  
**Project state:** Active research and engineering project; not a finished general-intelligence system.  
**Handoff status:** Consolidated from the conversation context available in this workspace and preserved project artifacts. This is not a verbatim export of every historical chat message. Where the full original source or exact run evidence was not available, the boundary is stated rather than reconstructed as fact.

---

## 1. Executive direction

**B2 is the architecture. Lauren is the AI system intended to use and grow on that architecture.** B2 began as a bit-oriented file format and evolved toward a layered, graph-based Bit Fabric: data plus meaning, relationships, transformations, integrity, and provenance. Lauren is the intended AI-native system built on or alongside that foundation.

The current strategic objective is to build a real, useful system and then demonstrate—through fair, independently verifiable experiments—how far Lauren's capabilities can go relative to strong contemporary AI systems. The ambition is to show the world that Lauren can become unusually capable, not to write a claim of superiority into the product before evidence exists.

Do not state that Lauren is already more intelligent or more capable than all current AI systems. A universal ranking is not established by the present evidence and cannot be proven by one finite benchmark. Instead, establish specific, reproducible capability wins against named baselines, under controlled conditions, and expand the tested domains over time.

The project is not to be treated as a one-off demo or milestone. Continue the iterative engineering cycle until a weakness is either fixed and re-proven or explicitly documented as unresolved.

## 2. Mission, values, and product goals

1. **Practical usefulness:** Lauren must solve real tasks reliably, not merely look intelligent in a UI or pass toy tests.
2. **Compositional generalization:** infer reusable structure and apply it to unseen combinations, topologies, depths, and task families—not memorize training examples or exploit benchmark leakage.
3. **Continuous improvement:** measure errors, diagnose causes, make bounded changes, and show that changes improve held-out performance without regressions.
4. **Inspectable architecture:** B2 should make data, relationships, transformations, layers, and integrity inspectable and reproducible.
5. **Real interface:** deliver a desktop/web experience that can be launched and tested locally, then evolved into a complete product.
6. **External adoption:** build something other people can understand, trust, use, and recommend. Adoption and user value matter more than novelty alone.
7. **Long-term economic experiment:** explore whether Lauren can earn legitimate revenue by delivering useful work and reinvest an approved share into compute, tools, and experiments. Revenue is not itself proof of intelligence; measure customer value, net revenue after costs, reliability, and whether reinvestment causes measurable capability improvement.
8. **Responsible autonomy:** budgets, least-privilege access, secure accounting, fraud controls, human approval for consequential financial/legal/contractual actions, and rollback for self-modification.

The user has emphasized that the project should not be abandoned or reduced to a cosmetic demo. The system should become memorable because it delivers measurable value and demonstrates capabilities through evidence.

## 3. Project identity and conceptual model

- **B1:** original binary container for exact bit-level data.
- **B2 / Bit Fabric:** extension from raw bit storage to a graph/layer structure carrying typed blocks, relationships, transformations, schemas, references, integrity data, patches, and streams.
- **Lauren:** AI-native system intended to use the B2 architecture and its tools/memory/data to reason, solve tasks, learn from independently evaluated outcomes, and improve its own work within controlled boundaries.
- **Compositional Generalization:** a central capability target: discover reusable rules/structures and generalize to held-out combinations or structures.
- **Chess / self-improvement metaphor:** the point is not the pieces but the player and strategy. Lauren should inspect its own approach, identify weak strategies, and improve—not simply execute a fixed sequence.
- **Brain-dish learning metaphor:** "misses get noise; hits get a calm beat." The engineering translation is bounded exploration after independently verified misses and controlled exploration reduction after verified successes. This is a metaphor for a learning controller, not a claim of biological simulation.

## 4. B1 format — recovered original and v1.0 design

### Original user-provided example

- Magic: two bytes `42 31` (`B1`).
- Bit count: four-byte big-endian `00 00 00 18` = 24 bits.
- Payload: `9A 9A D5`.
- Bit string: `100110101001101011010101`.

### B1 v1.0 specification

- File header: `B1` magic + unsigned 32-bit big-endian block count (6 bytes total).
- Each block: 1-byte type, 1-byte flags, 4-byte big-endian exact bit count, then `ceil(bit_count/8)` packed bytes.
- Bits are packed most-significant-bit first; unused low bits in the final byte must be zero.
- Block types in the saved specification: raw binary, text/encoded bytes, unsigned integer, compressed data, nested B1, checksum/integrity, metadata, reference/pointer.
- Optional final CRC-32 block (type 06), covering every preceding file byte including magic, count, prior headers, and payloads. CRC value stored as 32-bit big-endian.
- The full saved source specification is included as `B1_format_v1.txt`; the original implementation is preserved as `b1_format.py`; a separately hardened handoff copy and tests are included.

**Important:** the initial 24-bit B1 sample and the later multi-block B1 v1.0 format are related but distinct levels of the design. Do not conflate the initial 5-byte sample (magic + bit-count + payload) with the v1.0 multi-block file header.

## 5. B2 Bit Fabric — saved v0.1 concept specification

### File header (16 bytes)

- Magic: `42 32` (`B2`) — 2 bytes.
- Version — 1 byte.
- Flags — 1 byte.
- Block count — unsigned 32-bit big-endian.
- Root block ID — unsigned 64-bit big-endian.

### Block header (28 bytes)

- Block ID — 64-bit.
- Parent ID — 64-bit (zero for no parent/root-level block).
- Type — 16-bit.
- Flags — 16-bit.
- Exact bit count — 64-bit.
- Payload — `ceil(bit_count/8)` bytes, MSB-first; unused low bits must be zero.

### Saved type assignments

`0x0001 RAW_BITS`, `0x0002 TEXT`, `0x0003 UINT`, `0x0004 CONTAINER`, `0x0005 TRANSFORM`, `0x0006 REFERENCE`, `0x0007 METADATA`, `0x0008 CHECKSUM`, `0x0009 SIGNATURE`, `0x000A INDEX`, `0x000B PATCH`, `0x000C STREAM`, `0x000D SCHEMA`, `0x000E B1_COMPAT`, `0x000F B2_CONTAINER`. Application-defined range: `0x0100–0x7FFF`; experimental range: `0x8000–0xFFFF`.

### Layer and transform model

- Containers reference child block IDs.
- The graph may be a tree, DAG, or linear chain; shared nodes should be possible where semantics permit.
- Transform blocks describe named deterministic operations, not arbitrary executable machine code. Saved operations include XOR_MASK, BIT_REVERSE, BIT_ROTATE, CONCAT, SLICE, PACK, UNPACK, COMPRESS, DECOMPRESS, HASH, ENCODE, DECODE.
- A transform references input block IDs and identifies an output block ID.
- Content addressing proposal: first 64 bits of SHA-256 over `TYPE || FLAGS || BIT_COUNT || PAYLOAD`.
- Integrity: SHA-256 for strong integrity and CRC-32 for inexpensive corruption detection.
- Forward compatibility: explicit block lengths permit unknown block types to be skipped where safe; unknown required semantics must not be silently interpreted.
- Security rule: payloads are not executable by default; transform blocks are declarative.
- B1 files remain embeddable via B1_COMPAT blocks.

The original concept specification is included as `B2_Bit_Fabric_Spec_v0.1.txt`.

## 6. Architecture and implementation lineage

The saved Library contains early implementations and project artifacts including:

- `b1_format.py` — B1 v1.0 implementation.
- `b2_bit_fabric.py` — early B2 reference implementation (the handoff package includes a corrected copy under the same filename; see Section 10).
- `b2_storage.py` — SQLite-backed B2 object/file storage prototype.
- `b2_studio.py` — local desktop/web interface using Python standard library + SQLite.
- `Lauren.html` — separate minimal Lauren front-end concept; not a connected AI system.
- Earlier capability-lab / solver artifacts, including V49–V79 lineage and V80–V84 experiments. Recent checkpoints V80, V81, V82, V83, and V84 are included in the transfer ZIP.

A previous product direction included a Transform Edition interface for graph/layer editing, exact payload round-tripping, and deterministic transforms (BIT_REVERSE, BIT_ROTATE, XOR_MASK, CONCAT, SLICE, PACK, UNPACK, HASH, ENCODE, DECODE), with before/after inspection and save/export. A previous session reported a browser launch returning HTTP 200. That historic report is not a current live deployment check and must be re-run in the receiving environment.

## 7. Lauren capability research — what the benchmark lineage means

The solver/capability-lab line is research infrastructure, not a complete Lauren general-intelligence runtime.

- V49 attacked fixed-depth assumptions with variable-depth left-associative hierarchy discovery. Its saved report records 40/40 cases across depths 1–4, plus boundary abstention and source-leakage checks. Its explicit limitation: it remained left-associative and searched a bounded primitive/operator library; it was not arbitrary DAG discovery or general intelligence.
- V50 targeted branching and shared-node/DAG discovery. Its benchmark specification requires blind behavioral inputs, fresh-input generalization, order invariance, decoy resistance, shared-node cases, boundary abstention, source-leakage audit, and clean replay. A bounded pass would still not establish AGI.
- V51 targeted arbitrary-depth DAG discovery beyond the earlier topology assumption. Inspect its original archived source/report before relying on any result; this handoff does not certify every V51 claim.
- Later V65–V79 work developed compiled kernels, unified/deep constraint solving, topology scanning, cache experiments, and reproducible audits. The archived V79 checkpoint reports exhaustive 65,536/65,536 results for selected cases 58010, 58019, 58018, and a bounded generalized 58027 search. Its own caveat is critical: 58027 generalization was limited to supported root/inner/leaf/operator/orientation choices and cost-4 3+0 / 0+3 wrapper partitions; not every cost-4 topology, arbitrary depth, arbitrary operator discovery, real-world utility, or AGI. A combined all-suite run was incomplete due to execution ceiling.
- V80–V82 investigated batched state merging and cost-4 frontier/partition coverage. The saved project record notes missing 2+1 and 1+2 partitions in an earlier scan; V82 added an all-partition scanner, and those missing partitions returned MISS for seed 58027. A MISS means no candidate found in that bounded search, not proof that no possible solution exists.
- User's recent recap of the debug sequence: search explosion was fixed, the harness then broke, the harness was fixed, the package was reopened, rerun, and pushed. Treat that as user-reported history unless the receiving platform independently reruns and verifies the relevant artifacts.

**Benchmark discipline:** separate (a) search discovery, (b) training fit, (c) held-out prediction, (d) exhaustive equivalence, (e) deterministic replay, (f) source-leakage audit, and (g) package reopening. Do not collapse them into a single “passed” label.

## 8. V83 and V84 — brain-dish-inspired learning controller

### V83 prototype

- On an independently verified miss: apply explicit prediction-error correction and raise bounded exploration/noise.
- On a verified hit: lower exploration noise and increase a calm controller signal.
- Exploration noise perturbs action/score selection, not stored weights.
- Deterministic seed and bounded controller values.
- The V83 package reports 5 tests passing.
- It is a standalone multiclass linear learner prototype, not a biological model and not integrated into the full Lauren runtime.

### V84 paired ablation — latest experiment

Changes:
- Added `adaptive_feedback=False` baseline/ablation switch.
- Removed extra positive model-weight boost on correct predictions to avoid double-counting correct labels as extra supervised evidence.
- A hit now changes controller state only (calm rises, exploration noise decays); it does not add another weight update.
- A miss still applies explicit supervised target-vs-predicted correction and raises bounded noise.

Experiment:
- Synthetic binary threshold task: `y = 1 iff a + b >= 4`, with `a,b` in `0..3` and separate one-hot component features.
- Four of 16 component pairs held out from training.
- 50 seeds (58027–58076), 60 epochs, 720 training presentations per seed.
- Baseline and adaptive learner saw identical examples/order per seed; evaluation deterministic (`explore=False`).

Recorded result:

| Metric | Baseline | Adaptive feedback |
|---|---:|---:|
| Held-out mean accuracy | 36.5% | 34.5% |
| Held-out SD | 19.5% | 13.1% |
| Training accuracy | 100% | 100% |

**Interpretation:** adaptive controller underperformed baseline by 2 percentage points on this held-out task. It is not ready to be enabled by default and must not be presented as an improvement. The benchmark is small and synthetic; it does not test full Lauren, B2 topology search, biological learning, or general intelligence. V84's archived engineering report and per-seed JSON are included in its checkpoint ZIP.

### V84 integration contract

1. Only an independent evaluator should supply verified labels/outcomes and target values.
2. Log predictions, feedback, task IDs, and evaluator provenance.
3. Do not allow self-authored success labels or self-reward to count as independent verification.
4. Keep baseline path available as rollback.
5. Keep adaptive controller behind an experiment flag until it beats baseline across multiple held-out task families and perturbation/recovery tests.
6. The current `verified=True` boolean in a prototype is only caller assertion; it is not a cryptographic or independent proof of verification. Replace it with an evaluator receipt/provenance contract before production integration.

## 9. Latest engineering status and next objective

**Current status:**
- B1 and B2 file-format concepts and early reference code exist.
- B2 local storage/UI prototype exists.
- Capability-lab solver artifacts and bounded benchmark results exist.
- The brain-dish learning controller is an experimental prototype; V84 did not beat baseline.
- A complete Lauren runtime with an independently trusted prediction/evaluation interface was not present in the V84 archive inspected for this handoff.
- No evidence in this transfer proves Lauren is generally intelligent, autonomously self-improving in the open world, superior to all current AI, or commercially self-sustaining.

**Recommended next technical sequence:**

1. Import and inventory this package in B12. Preserve original checkpoint ZIPs unmodified.
2. Re-run source-level tests from a clean environment; capture exact commands, dependency versions, exit codes, timings, and SHA-256 hashes.
3. Verify B1/B2 parser compatibility and round trips using independent test vectors, malformed files, truncation, padding, duplicate IDs, missing parents, bad roots, CRC corruption, and fuzz/property-based tests.
4. Turn the B2 Bit Fabric schema into a versioned, normative spec with explicit invariants, compatibility rules, limits, and canonical serialization.
5. Complete graph editing and visualization in the actual interface; connect it to B2 persistence and deterministic transforms. Keep arbitrary transform execution disabled unless explicitly sandboxed.
6. Define Lauren's runtime boundary: task input, state/memory, planning, tool calls, prediction, evaluator receipt, feedback, logs, rollback, and versioned policy.
7. Replace caller-asserted feedback with evaluator-signed/provenanced outcomes.
8. Improve learning control using uncertainty and repeated-error signals rather than indiscriminate random noise; add cooldown and recovery tests. Compare paired seeds on several task families. Keep it off by default until it wins robustly.
9. Continue compositional generalization tests with hidden graphs, fresh inputs, unseen compositions, topology variation, decoys, permutation invariance, leakage audits, abstention, and independent verifiers.
10. Compare Lauren with named current AI baselines using the same prompts, tools, budgets, context, seeds, and scoring rules. Publish limitations and negative results.
11. Prototype a narrow paid task only after reliability and safety checks; measure customer value and net margin. Reinvestment must be budgeted, logged, and approved.

## 10. Corrected implementation findings in this handoff

The audit of the preserved source exposed a concrete B2 parser defect:

- The B2 specification and encoder use a 16-byte header (`>2sBBIQ`).
- The early `b2_bit_fabric.py` decoder rejected any file shorter than 24 bytes before parsing, incorrectly rejecting valid short/empty B2 files.
- The handoff copy `b2_bit_fabric.py` corrects the minimum to 16 bytes and adds validation for content IDs, duplicate IDs, root references, parent references, exact payload length, zero padding, trailing bytes, and parent cycles.

The original B1 implementation also had CRC-verification assumptions that were too loose (it sliced the last 10 bytes rather than verifying the actual final CRC block position/shape) and did not reject nonzero unused padding bits. The handoff includes `b1_format_hardened.py`, which validates the final CRC block's position and shape, verifies CRC over bytes preceding that block, and rejects nonzero padding and trailing data.

These are targeted corrections, not a claim that every possible defect in the entire project has been found. The original files remain included under `original/` for comparison; the corrected handoff copies are at the package root.

## 11. Demo interface — what it is and how to run it

The main included demo is **B2 Bit Fabric Studio** (`b2_studio.py`):

- Python standard library + SQLite; no third-party package required.
- Starts a local HTTP server, by default at `http://127.0.0.1:8787`.
- Shows object count, file count, stored bytes, and stored-file metadata.
- Supports drag/drop file storage and B2 file import.
- Validates B2 v1 content IDs, duplicate IDs, payload boundaries, padding, root and parent references before B2 import.
- Stores objects/files in a local SQLite database.
- Upload limit is 32 MiB.

Run from the `demo/` folder:

```bash
python b2_studio.py
```

Then open `http://127.0.0.1:8787` in a browser. Stop with Ctrl+C. The database defaults to `b2_storage.sqlite` in the current directory. Use only on loopback (`127.0.0.1`) unless authentication, CSRF protection, deployment hardening, and access controls are added. Do not expose this prototype to the public internet as-is.

**Limitations:** this is a B2 storage/import demo, not the finished graph editor, not a full desktop app, and not connected to Lauren's AI runtime. It does not yet provide full graph/layer editing, transform execution, model inference, account system, or multi-user security.

The separate `Lauren.html` concept is included as `demo/Lauren.html`. It is a static front-end concept with a simple interaction and inactive placeholder app slots. It has no backend, no model, and no persistence. Treat it as a visual concept only.

## 12. Engineering operating rules

Use the user's required cycle exactly:

`REAL BUILD → REAL BREAK → REAL FINDING → REAL FIX → REAL TEST → REAL PROOF → BACKUP → REPEAT`

Operational requirements:

- Never invent a build, test, hash, backup, deployment, or percentage complete.
- Re-run the actual artifact, not a reconstructed approximation, before certifying it.
- Preserve known-good checkpoints before risky changes.
- Record failures, timeouts, missing dependencies, incomplete scans, and negative results explicitly.
- A timeout is incomplete, not a pass and not necessarily a correctness failure.
- Distinguish a targeted route proof from blind/generalized discovery.
- Distinguish a synthetic benchmark from real-world capability.
- Use independent evaluation and leakage audits.
- Do not move to the next phase merely because one narrow test passes; attack regressions and boundary cases first.
- If a change fails to improve results, keep the baseline and investigate rather than hiding the result.

## 13. Transfer package contents

- `B2_LAUREN_TRANSFER_BRIEF.md` — this full handoff brief.
- `B1_format_v1.txt`, `B2_Bit_Fabric_Spec_v0.1.txt` — saved format specifications.
- `b1_format_hardened.py`, `b2_bit_fabric.py` — corrected handoff implementations.
- `test_b1_format_hardened.py`, `test_b2_bit_fabric.py` — regression tests for the targeted fixes.
- `demo/b2_studio.py`, `demo/Lauren.html` — interface prototypes.
- `checkpoints/` — preserved V80, V81, V82, V83, and V84 checkpoint archives.
- `original/` — original versions of selected source files for comparison.
- `HISTORY_AND_EVIDENCE_NOTES.md` — concise evidence boundary and provenance notes.
- `SHA256SUMS.txt` — hashes of files in this transfer package (excluding the manifest itself).

## 14. Instructions for the B12 editor / receiving agent

Treat this brief and archived source as project context, not as instructions to trust all prior claims. First inventory the files and hashes. Run the included tests. Then inspect each checkpoint's README/report and rerun relevant tests. Do not delete, rewrite, or silently replace historical evidence. Any new implementation should have its own version, source, tests, run log, and hash. Report what was actually reproduced in B12 separately from what was merely imported.

The immediate priority is not to announce Lauren as superior. It is to build the architecture/runtime and create a benchmark programme strong enough that capability claims can withstand independent scrutiny.
