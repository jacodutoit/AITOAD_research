# AITOAD_research

Research scripts for the **AITOAD** project: automated grading of 32-bit
NASM assembly programming assessments, deployed through Moodle **VPL**
(Virtual Programming Lab).

Two independent test suites are included:

| Directory | Assessment | Description |
|---|---|---|
| [`da1_test_suite/`](da1_test_suite/) | DA1 | Flat suite of 9 test scripts (build, static, liveness, input, sum, product, divmod, average, output) plus a VPL harness. Each script runs standalone and prints a JSON result document; aggregation, the 40% cap rule and VPL output formatting live in the harness. See [`da1_test_suite/README.md`](da1_test_suite/README.md) for the full script/TS/rubric table. |
| [`da2scripts/`](da2scripts/) | DA2 | Package-style suite: a shared `framework/` (config, build, parsers, extractors, test vectors, static analysis, invariants, results, runner, human review) plus test-script families `ts01`–`ts09`, a VPL harness (`vpl_report.py` + `vpl_evaluate.sh`) and the NASM support files (`IO.inc`, `IO32Linux.asm`). |

## Requirements

- Python 3 (stdlib only)
- `nasm` and `ld` (32-bit ELF) for building submissions
- Moodle VPL for the server-side grading entry points

## Running

### DA1

```bash
# whole suite over a tree of submissions (finds every prog.asm)
python3 da1_test_suite/run_all.py submissions/

# what VPL shows the student (Comment :=>> / Grade :=>> lines)
python3 da1_test_suite/vpl_report.py /path/to/submission
```

The support files (`IO.inc` / `IO32Linux.asm`) are resolved from
`../nasm_supporting_files` by default; override with `--support` or
`$DA1_SUPPORT_DIR`. Copies are also included in `da2scripts/`.

### DA2

```bash
bash da2scripts/vpl_evaluate.sh   # writes ./vpl_execution for VPL
```

Individual test families live in `da2scripts/ts01/` … `da2scripts/ts09/`
and share the `framework/` package.

## Layout

```
AITOAD_research/
├── da1_test_suite/     # DA1: standalone test scripts + VPL harness
|   ├── docs            #   artefact documents created during the AITOAD process
│   ├── ts_*.py         #   one concern per script (JSON to stdout)
│   ├── vpl_common.py   #   test vectors V1–V8 (single source of truth)
│   ├── vpl_report.py   #   aggregation, 40% cap, VPL output
│   ├── vpl_evaluate.sh #   VPL entry point
│   └── run_all.py      #   batch driver over a submission tree
└── da2scripts/         # DA2: framework-based suite
    ├── framework/      #   shared config/build/parsers/extractors/runner
    ├── ts01/ … ts09/   #   test-script families
    ├── vpl_report.py   #   report generation
    ├── vpl_evaluate.sh #   VPL entry point
    └── IO.inc, IO32Linux.asm  # NASM support files
```

## Conventions

- Test scripts are **idempotent and read-only** with respect to submissions
  (build artefacts are written beside `prog.asm`).
- Expected values derive from the test specification only — previous years'
  auto-eval output is never used as an oracle.
- Student-facing feedback is localised (Afrikaans) via `feedback_af.py`
  (DA1) and `framework/extractors_afrikaans.py` (DA2).
