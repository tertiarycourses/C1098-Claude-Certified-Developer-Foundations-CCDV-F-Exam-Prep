#!/usr/bin/env bash
# Build every C1098 deliverable from build/content: deck (+PDF, layout QA, repair gate), LP, LG, lab PDFs, READMEs.
# Usage: bash build/build_all.sh        (from the course folder)
set -euo pipefail
cd "$(dirname "$0")/.."
SOFFICE=/Applications/LibreOffice.app/Contents/MacOS/soffice
python3 build/check_mcq.py                       # answer-key bias gate: fails the build on bias
DECK=$(python3 -c "import sys; sys.path.insert(0,'build'); import course; print(course.DECK)")
python3 build/deck/build_deck.py "courseware/$DECK.pptx" | tee /dev/stderr | grep -q "^PROBLEMS 0" || { echo "deck has layout PROBLEMS"; exit 1; }
python3 ~/.claude/skills/tertiary-ppt-design/ensure_transitions.py "courseware/$DECK.pptx" >/dev/null
python3 ~/.claude/skills/wsq-slides/scripts/pptx_repair_check.py "courseware/$DECK.pptx" --fix
"$SOFFICE" --headless --convert-to pdf --outdir courseware "courseware/$DECK.pptx" >/dev/null 2>&1
python3 build/deck/qa_layout.py "courseware/$DECK.pptx" "courseware/$DECK.pdf" | tail -5
python3 build/docs/build_lp.py
python3 build/docs/build_lg.py
python3 build/build_readmes.py                   # also appends each lab README's Exam angle
python3 build/labs_pdf.py                        # after the READMEs, so the PDFs carry the Exam angle
echo "Next: python3 ~/.claude/skills/wsq-slides/scripts/ppt_open_check/ppt_open_check.py courseware/$DECK.pptx  (must print CLEAN)"
