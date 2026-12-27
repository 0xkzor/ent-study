# Verification report (honest version)

Made 2026-12-27 by program and by looking at the page pictures. This book (PL Dhingra & Shruti Dhingra, *Diseases of Ear, Nose and Throat & Head and Neck Surgery*, 8th ed.) is a PHONE SCAN (CamScanner photos, no hidden text). Every word was read from photos by program; it is not copied from real printed text. Numbers below are what was actually done.

## 1. What was done
| Item | Result |
|---|---|
| Pages in the PDF | 576 photos (one page each). Printed page 335 was photographed twice (used once). |
| Printed pages NOT in the scan (real text lost) | **10, 11, 29, 68, 69, 250, 278, 394, 410, 522** |
| Printed pages not in the scan that are almost surely blank backs | 2, 154, 252, 280, 330, 380, 396, 412, 442, 468, 524 |
| Readers | three runs of the Windows OCR engine on three differently prepared copies of each photo (original; grey + sharpened; background flattened + darkened, for faint pages). Per page the best-scoring reading is the base; the others are compared word by word by position. Places where they disagreed were settled on the photo. |
| Page markers | every page has a `[p. N]` marker (545 printed pages with text); every file part starts with the marker of the page it starts on |
| Tables | 108 numbered tables + 3 unnumbered boxes + 5 tables in Section XI / Appendix = **all typed by hand from the photo**, cell by cell, each with its own picture in `images/`. Then a SECOND check of every table by program (`tools/tcheck.py`: every number and word of the typed table looked for in the readers' text of that box), and every flagged table looked at again on the photo. |
| Figures | 519 numbered captions. **493 have a picture cut out** of the page photo. 23 of those were found MISSING in this round (the cutting program had skipped them) and were cut out by hand. The other **26 captions have no cut-out picture**: under each one there is now a link to the whole page picture. Words inside drawings are listed under the caption as "Labels in the figure". |
| Figures named in the text but not in the scan | 1.17, 4.4, 9.2 (on missing pages); 47.9, 79.5, 90.3 (not found on the nearby pages that were checked) |
| Appendix II (instruments) | mostly drawings, not cut out one by one: each of its 16 pages shows the whole page picture |
| Page pictures | all in `pages/pNNN.jpg` (NNN = printed page) |
| Chapter openings | all found and checked on the photo |
| Hand-typed pages (the program's reading was too mixed to repair) | 216, 246, 372, 416, 420, 421, 430, 440, 447, 452, 469, 490 (part), 509, 528, 534 |

## 1b. Repairs by program over the whole book
Every kind of mistake found on a checked page was then searched for in the WHOLE book and repaired there too (all in `tools/post_fixes.py`, re-run on every build). Examples: words split by a line-end hyphen or a wrong capital ("le- Sion", "progres_ Sive"), glued words ("ofthe", "Ifthe", "ofnormal"), "I" read for "1" in list numbers and units ("I cm", "IO g%"), "Ih" read for "Th" ("Ihus"), "Ill." for "III.", "bc" for "be", "tn" for "in", CO2 / O2 / KTP / Nd:YAG, TNM codes (T1N0), side headings stuck inside paragraphs (60), sentence ends filed as figure labels (33 moved back), item numbers read at the END of a line in the quick-review appendix (29), scrap label lines ("c.", "i..") removed (22), mid-sentence capitals ("are Common in", 22). About 370 exact hand repairs are kept in `tools/post_fixes.json`, each checked on the photo.

## 1c. The 50-page check
- 50 pages picked by chance: printed 18, 26, 47, 50, 51, 57, 64, 170, 174, 192, 206, 207, 216, 240, 246, 261, 267, 271, 287, 288, 295, 298, 347, 348, 349, 350, 352, 362, 372, 375, 414, 443, 447, 450, 461, 471, 472, 486, 496, 498, 501, 503, 509, 520, 533, 550, 551, 555, 556, 559. Every page was opened as a picture next to its built text and compared line by line. Notes per page: `notes/page-check-round1.md`.
- Honest result: about **6 pages were clean** (174, 287, 498, 509, 555, 556), about **14 had only layout slips** (a heading inside a paragraph, a list run together, a caption or labels in the wrong place, a paragraph cut by a figure), and about **30 had at least one wrong, lost or scrambled WORD or NUMBER** (examples: a lost "cm" in "1.0 cm", "7-1()" for "7-10", "IO g%", "ansa" for "ansa cervicalis", two lost items in the ear-laser list, faded corners of pages 454 and 457). Faded or curved pages (372, 447, 216, 246, 416) were the worst; those were typed again by hand.
- On the way, 2 more pages (454, 457) were found faded and fixed from the photo, and figures 94.2 and 96.36 were found missing and added.
- A second round of 30 new random pages was done afterwards: see section 1e.

## 1d. Self-test
`tests/self_test.md`: 20 facts read by eye from 20 page pictures (numbers, list items, sentences) were all found in the files (20 of 20). A model answering 20 questions was NOT tested by me.

## 1e. Second check (2026-12-27)

- 30 new random pages (not among the first 50) were read side by side with their photos: 21, 95, 97, 119, 131, 145, 155, 159, 160, 188, 189, 202, 222, 255, 263, 272, 304, 315, 339, 358, 368, 421, 428, 452, 467, 487, 518, 521, 530, 569. Every fix is listed in notes/page-check-round2.md.
- Result: 4 pages clean apart from one letter (95, 97, 119, 188); the rest had small reading mistakes (a wrong letter, a cut word, a list run together, a figure label out of order). All were fixed and searched for in the whole book.
- Retyped by hand from the photos: the whole quick-review list (Appendix I, pp. 545-550, items 1-146), pages 118 and 145, and the 11 section title pages (the chapter lists were read in a jumble).
- Book-wide repairs from this round: running page heads that had become headings (removed), chapter-number scraps before 4 titles, "Ménière" spelling (about 70), number ranges ("40-60" with the right dash), a list of 107 words cut at the end of a line, "VIth", figure labels on 7 figures.
- The book's own subject index (pp. 567-581, 15 pages, about 2,800 lines) was typed again by hand from the photos. The printed index gives page numbers 23 too low for the two appendices; a note at its top says so.
- Rebuild from the tools gives "REBUILD DONE", no unplaced fixes, 0 broken links.

## 2. What this does NOT prove
- The text of ordinary paragraphs was NOT read by eye on every page. Only the 50 pages above, the places where the readers disagreed, and the pages that looked broken were looked at. On the checked pages roughly 2 to 3 wrong words or numbers in every 1,000 words was still found before repair, so a few such mistakes remain in the unchecked pages.
- Bold and italic are kept only where they were fixed by hand. Subscripts / superscripts are mostly plain digits (CO2, F18).
- The book's own typos are kept as printed (for example "Ophritis", "tonsillars nare", "KTP laser (512 nm)" next to "KTP—532 nm"); see `notes/print-notes.md`.
- Faint spots that could not be read for sure are listed in `notes/unclear.md`.
- The book index was typed by hand once and not compared a second time: check a page number in the picture if it matters.

## 3. Advice for the student
Use the newest Claude model. Before using a dose, a number, a stage or a grade, open the page picture and read it there. The picture is the truth. The 10 missing pages (10, 11, 29, 68, 69, 250, 278, 394, 410, 522) are not in this copy at all.
