# ENT book repo — progress

Book: *Textbook of Diseases of Ear, Nose and Throat*, PL Dhingra (8th ed., "ENT 8th edition Dhingra"). PDF `C:\Users\ppriy\Downloads\parthiv study book 2 ENT.pdf`, 313 MB, 576 pages, scanned with Oken Scanner (CamScanner). Same job and same rules as `../ophthalmology-study/PROMPT.md` (read it), same final shape as that repo.

## Differences from the eye book
- NO hidden text in the PDF. So both readers are mine:
  - reader 1 (base, stored as `raw/vflat/` so the old tools work) = Windows OCR on the original photo.
  - reader 2 (stored as `raw/winocr2/`, compared letters-only) = see decisions.
- Photos 1977 x 2558 (smaller than the eye book's 2852 x 4032): all fixed pixel numbers in the old tools must be scaled by ~0.69.
- Faint show-through of the back page on many pages (mirrored text): must not end up in the text.
- PDF page 20 = printed page 7.

## Done
- 2026-12-27: raw/jpg/001..576.jpg extracted (original JPEGs). Windows OCR running -> raw/winocr/.

## Decisions
- rapidocr_onnxruntime tested as reader 2: ~69 s/page while another job ran, joins words (no spaces). Compare is letters-only, so spaces don't matter; speed decides.

## 2026-12-27 (cont.)
- Readers (all Windows OCR, different picture preparation; rapidocr dropped: 30-50 s/page and worse):
  - reader 1 `raw/win1/` = original photo. Converted to `raw/vflat/` (base format, scale S=2852/1977) by `tools/win2vflat.py`.
  - reader 2 `raw/winocr_enh/` = grey 1.5x sharpened (`tools/enhance.py`) -> `raw/winocr/` by `tools/enh2win.py`.
  - reader 3 `raw/win3/` = background flattened + darkened, 2x (`tools/enhance3.py`). Needed: faint pages (e.g. p. 509) read as nonsense by readers 1-2. PLAN: per page, best-scoring reader = base, second = check.
- All tools work at scale S: `tools/vscale.py` `vimg()` enlarges the photo; table boxes typed in original px are scaled by `tools/tadd.py`.
- Page map `tools/pagemap.py` (measured, 381 page numbers agree, 0 contradict). NOT IN THE SCAN (real text): printed 10, 11, 29, 68, 69, 250, 278, 394, 410, 522. Not in scan, almost surely blank backs of section title pages: 2, 154, 252, 280, 330, 380, 396, 412, 442, 468, 524. Preface/acknowledgements (vii-x) not scanned. PDF 338 = second scan of p. 335 (skipped, `DUP`).
- Chapter map `tools/chapters.json` from the printed contents (`tools/contents.txt`), every opening page found (ch 13 title not read by OCR; checked on photo).
- Tables: blue boxes found by colour (`tools/tablebox.py` -> `_build/tableboxes.json`), each typed from the photo with `tools/tadd.py` (`tools/tcrop.py PDF [box]` makes the crop). Table 1.1 not in scan (probably on missing p. 10/11). Done so far: 1.2 1.3 2.1 2.2 4.1 4.2 5.1-5.6.
- Builder changes for this book (`tools/build_page.py`): header/page-number removal (TOPRE), figure labels by place (between body text and caption), caption continuation = left-aligned lines, competency tag merged into its heading, Fig misreads accepted.

## Tables missed by the caption search (found by the blue-box scan, tools/orphanbox.py, sheet _build/orph.jpg)
- pdf 133 Table 16.1 Tumours of external ear · pdf 238 Table 38.1 · pdf 250 Table 40.2 · pdf 336–337 (a table running over; check its number, 58.1?) · pdf 373 box (66.1?) · pdf 432 strip (end of a table) · pdf 455 Table 76.1 · pdf 517 Table 9x.1 (T1/T2 MRI) · pdf 523 box "Important dates for campaign against cancer" · pdf 530 "Table 1 Categories of hearing disability" · pdf 555 table (tube sizes) · pdf 153 coloured steps box (cochlear implant) — check if figure or box.
- Table 9.1 does not exist as a table (9.1 is a figure). Table 1.1 is on a missing page.
- Boxes with no number are saved as tables with ids "box-pNNN" (printed page). assemble.py must print them as "Box (p. NNN)" instead of "Table box-pNNN" — TODO when building.
