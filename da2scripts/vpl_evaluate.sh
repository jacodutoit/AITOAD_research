#!/bin/bash

REPORT="./_da2_report.tmp"

python3 vpl_report.py > "$REPORT"

{
echo '#!/bin/sh'
echo "cat <<'DA2_REPORT'"
cat "$REPORT"
echo "DA2_REPORT"
} > vpl_execution

chmod +x vpl_execution

rm -f "$REPORT"

exit 0