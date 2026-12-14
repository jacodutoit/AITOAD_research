#!/bin/bash
# ---------------------------------------------------------------------------
# DA1 — VPL evaluation entry point (Phase A architecture)
#
# VPL runs this script with EVERYTHING present in the working directory:
# the student's prog.asm, the execution files (IO.inc, IO32Linux.asm,
# vpl_report.py, the ts_*.py family scripts, feedback_af.py, vpl_common.py).
#
# Phase A: the whole test suite runs HERE, where every file exists, and the
# resulting student report is computed once and then EMBEDDED (verbatim, in
# a quoted heredoc) into vpl_execution.  VPL's "files to keep when running"
# removal step therefore cannot break the evaluation, and no file needs to
# be listed there.
#
# VPL parses vpl_execution's stdout for:
#     Comment :=>> <feedback line>      (formative feedback, Afrikaans)
#     Grade :=>> <number>               (last line wins; automated 0-87)
# ---------------------------------------------------------------------------

# On the VPL server every support file sits in the CWD.
export DA1_SUPPORT_DIR="${DA1_SUPPORT_DIR:-$PWD}"

# Optional VPL environment (VPL_GRADEMIN, VPL_GRADEMAX, VPL_MAXTIME, ...).
if [ -f ./vpl_environment.sh ]; then
    . ./vpl_environment.sh >/dev/null 2>&1
fi

REPORT="./_da1_report.tmp"
ERR="./_da1_report.err"

if [ -f ./prog.asm ]; then
    python3 ./vpl_report.py "$PWD" >"$REPORT" 2>"$ERR"
else
    : >"$REPORT"
    echo "prog.asm ontbreek" >"$ERR"
fi

if [ ! -s "$REPORT" ]; then
    # Catastrophic failure: still emit an honest evaluation, never a broken one.
    {
        echo "Comment :=>> - Automatiese evaluering kon nie voltooi word nie."
        echo "Comment :=>> Die evaleringstelsel het geen verslag produseer nie."
        echo "Comment :=>> Fout: $(head -c 300 "$ERR" 2>/dev/null | tr '\n' ' ')"
        echo "Grade :=>> 0"
    } >"$REPORT"
fi

# --- generate vpl_execution: the report, printed verbatim -----------------
{
    echo '#!/bin/sh'
    echo "cat <<'VPL_DA1_REPORT_EOF'"
    cat "$REPORT"
    echo "VPL_DA1_REPORT_EOF"
} > vpl_execution

chmod +x vpl_execution 2>/dev/null
rm -f "$REPORT" "$ERR"
exit 0
