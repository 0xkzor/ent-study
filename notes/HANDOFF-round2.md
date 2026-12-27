# Handoff: ENT book, second round of checks (2026-12-27)

Repo: 0xkzor/ent-study (PRIVATE). Work folder: C:\Users\ppriy\Downloads\ent-study.
NOTHING below is rebuilt or pushed yet. Do not touch 0xkzor/harrison-study. Never upload the PDF.

## Done (local only)
- Quick-review list (Appendix I, pp. 545-550, items 1-146) retyped by hand from the photos -> tools/hand/appendix-I.md, hooked at the end of tools/post_fixes.py (replaces from "[p. 545]" to the end of appendix-I_01). Old appendix-I json entry removed.
- Page 118 retyped -> tools/hand/p118.md (added to the hand-page list in post_fixes.py, start "**Fig. 14.13 Hemifacial").
- Word-search fixes (json via tools/addfix.py): p317 differentiation, p365 polite yawning, p433 lists + kidney/nerves, p24 hearing/40 dB SL, p76 "Thin leash", p39 Patients/having/doses, p53 "of CSOM", 1/10th of a bel, mm2. p448 "ory- or" is the BOOK's own typo: leave it.
- Book-wide blocks added at the end of post_fixes.py: hyphen joins ("X- Y" -> "XY" when the word exists), Vlth -> VIth, Xl -> XI.
- 30 new random pages: 21, 95, 97, 119, 131, 145, 155, 159, 160, 188, 189, 202, 222, 255, 263, 272, 304, 315, 339, 358, 368, 421, 428, 452, 467, 487, 518, 521, 530, 569.
  Checked so far: 21, 95, 97 (see notes/page-check-round2.md). Was on 119.

## Left to do
1. Check pages 119 ... 569 the same way: `PYTHONIOENCODING=utf8 python tools/pageview.py N`, then `python tools/cols.py N 0 1` and read scratchpad L.jpg / R.jpg. Fix with tools/addfix.py (format: "@ chNN_xx" / <<< old === new >>>). Note each page in notes/page-check-round2.md. Copy the book exactly, its own typos too. Never type numbers from memory.
2. Full rebuild: `bash tools/rebuild.sh > _build/rb.log 2>&1; grep -E "NOT APPLIED|HAND|DONE|Traceback" _build/rb.log`. Must show REBUILD DONE and no NOT APPLIED / HAND PAGE NOT PLACED. If an entry is NOT APPLIED, update its old text to the text as it stands at that point (block rules change IO->10, Of->of, hyphen joins). Never overwrite an addfig entry (its new text holds a figure).
3. Check: no doubled paragraphs, 0 broken links, 0 unused images.
4. Update verification_report.md (add the round 2 section + appendix retype + p118).
5. Push: `gh auth switch -u 0xkzor`, commit (end message with "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"), push, then `gh auth switch -u axiovfirm-star`.
6. Tell the user briefly what was checked and fixed. Still ask: make 0xkzor/ent-study public? Delete old axiovfirm-star/ophthalmology-study? (no answer yet; do neither without a yes)
