# DA1 Python test suite

One concern per script. Every script runs standalone and prints a **JSON result
document to stdout** (human summary to stderr). No test script computes a final
grade: aggregation, the 40% cap rule and VPL output formatting live in the
harness (`vpl_report.py` + `vpl_evaluate.sh`, see `09.VPL_auto_marker_generation.md`).

## Scripts

| Script | Test types | TS ids | Rubric items |
|---|---|---|---|
| `ts_build.py` | T1 | TS01 | S1a (5) |
| `ts_static.py` | T3 | TS02–TS07 | S1d/e/f, R1a (2) + H1a/H1b flags |
| `ts_liveness.py` | T8 | TS38–TS39 + TS38f flag | S1b, S1c (1+1) |
| `ts_r1_input.py` | T2/T3/T5 | TS10–TS13, TS31–TS33 | R1b–R1e (8) + defenses (TS12/TS13 are static: eax captured after each input call, full 32-bit) |
| `ts_r2_sum.py` | T2/T6 | TS14, TS15, TS18, TS34 | R2a/b/c (10) + R3c cross-row |
| `ts_r3_product.py` | T2/T6 | TS16, TS17, TS35 | R3a/b (9) |
| `ts_r4_divmod.py` | T2/T6/T8 | TS19–TS22, TS36 | R4 automated (12) |
| `ts_r5_average.py` | T2/T6 | TS23–TS25 | R5 (20) |
| `ts_r6_output.py` | T2/T7 | TS26–TS30, TS37 | R6 automated (15) + H6 flags |
| `vpl_report.py` | — | harness | runs the 9 scripts, aggregates (87), defence routing + 40% cap, renders VPL `Comment :=>>` / `Grade :=>>` output |
| `feedback_af.py` | — | harness | all student-facing Afrikaans strings + the vocabulary contract (no TS/M/E/V/T/H ids in feedback) |
| `vpl_evaluate.sh` | — | harness | VPL entry point: computes the report with everything in the CWD, embeds it into `vpl_execution` |
| `run_all.py` | — | driver | finds every `prog.asm` under a root, runs all 9 scripts per submission, prints full output with per-file headers + grand summary (incl. post-routing total) |

**T4 (TS08–TS09, dynamic structural) is intentionally absent** — it requires
instrumentation design (see `07.Test_specifications.md` §5).

## Running

```bash
# one family on a submission directory containing prog.asm
python3 da1_test_suite/ts_r2_sum.py /path/to/submission

# single test
python3 da1_test_suite/ts_r2_sum.py /path/to/submission --ts TS15

# whole suite on ONE submission
python3 da1_test_suite/run_all.py /path/to/submission

# whole suite over a tree (finds every prog.asm at any depth — e.g. an
# extracted DA1.zip): full output per submission, grand summary at the end
python3 da1_test_suite/run_all.py submissions/
python3 da1_test_suite/run_all.py submissions/ --json   # include JSON docs
python3 da1_test_suite/run_all.py submissions/ --ts TS25  # one test everywhere

# support files (IO.inc / IO32Linux.asm) resolve automatically to
# ../nasm_supporting_files; override with --support or $DA1_SUPPORT_DIR

# harness: what VPL will show the student (Comment/Grade lines to stdout)
python3 da1_test_suite/vpl_report.py /path/to/submission
```

## The VPL harness

`vpl_evaluate.sh` is what VPL runs on the server (Phase A: everything is in
the CWD, so no "files to keep when running" entries are needed):

```bash
bash da1_test_suite/vpl_evaluate.sh   # writes ./vpl_execution
./vpl_execution                       # prints Comment :=>> / Grade :=>> lines
```

Locally you can test it in a staged directory containing `vpl_evaluate.sh`,
all `*.py`, `IO.inc`, `IO32Linux.asm`, the student's `prog.asm` and a
`vpl_environment.sh`. The grade is the automated award **0–87** (scaled only
if `VPL_GRADEMAX ≠ 100`); the human 13 is added in Moodle. Full details,
the feedback vocabulary contract and the deployment checklist are in
`09.VPL_auto_marker_generation.md`.

## Output contract (JSON to stdout)

```json
{
  "script": "ts_r2_sum.py",
  "build": {"ok": true, "stage": null},
  "tests": [
    {"ts": "TS14", "sub_item": "R2a", "awarded": 4.0, "max": 4.0,
     "status": "pass", "detail": "V1 Som 15"}
  ],
  "subtotals": {"R2a": {"awarded": 4.0, "max": 4.0}},
  "totals": {"awarded": 4.0, "max": 4.0}
}
```

- `status`: `pass | partial | fail | flag | skip | not_run`
  - `skip` = a **defence** run crashed or timed out, so the defence could
    not be evaluated: "not evidenced". The row carries `max = 0`, never
    deducts, and the harness renders it as an informational note under the
    criterion (only when that criterion is not already fully awarded).
    The fault itself is still charged once, by TS20/TS38.
- `max == 0` rows are **defences / flags / routing** (TS31–TS37, TS06/TS07):
  they never contribute marks; a `fail` tells the harness which named item to
  reduce (`skip` does not).
- On build failure every test is reported as `not_run` with the failing stage
  (`nasm_prog | nasm_io | ld`) — the build gate (TS01) decides the 40% cap.

## Conventions

- Vectors V1–V8 live only in `vpl_common.py` (transcribed from
  `07.Test_specifications.md` §2 — the single source of truth).
- Expected values come from the documented spec only; previous years'
  auto-eval output is never used as an oracle.
- Programs are run with piped stdin and a 5 s timeout (`--timeout`).
- **V7 policy:** vector V7 (`0 0 0`) never deducts marks — students are not
  expected to validate user input at this stage. Its outcome is reported as
  flag row `TS38f` (misconceptions M15/M38, recorded in `04`, no penalty).
  V7 is excluded from TS38/TS39, from R4d (V8-only) and from the TS18/TS36
  sweeps; faults on ordinary vectors are still charged in full.
- Scripts are idempotent and read-only with respect to the submission
  (build artefacts `prog.o`, `IO32Linux.o`, `prog` are written beside `prog.asm`).
- **One label rule (TS26/TS27/TS28):** a documented label (`som`, `produk`,
  `deel`, `mod`, `gemiddeld`) counts only as a standalone word start — the
  `deel` inside `gedeel deur C` is not the label `Deel antwoord`.
- **B-rule (lecturer decision):** a missing/deviating label word is charged
  once, in TS26; TS27 then grades the order of the labels that are present
  and TS28 the pairing that can be established (see `07` §3).
