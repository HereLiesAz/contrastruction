# Sources

Jeff Smith-Luedke's two books, included with the author's permission.

| File | What it is |
|---|---|
| `The Absurdity of Philosophy.pdf` | The book (2008). Contrastruction originates in remark 105, pp. 160-162. |
| `The Absurdity of Philosophy.txt` | Text extraction (`pdftotext -layout`). Checked, see below. |
| `you're stupid.pdf` | *You're Stupid: How to Argue Effectively, or The Neo-Machiavellian* (2010). Chapter "Contrastruction". |
| `you're stupid.txt` | Text conversion. Repaired and checked, see below. |
| `you're stupid - conversion fix log.md` | Provenance: every repair made to the conversion. |

## Snapshot of a third-party text

| File | What it is |
|---|---|
| `How To Deconstruct Almost Anything.txt` | Snapshot of Chip Morningstar, "How To Deconstruct Almost Anything: My Postmodern Adventure". The text's own byline reads "by Chip Morningstar, 5-July-1993". |

Original: <https://www.fudco.com/chip/deconstr.html> (the address appears in a web search result under this title; the host was not reachable from the build environment, so the page itself was not compared). Snapshot captured 2026-12-26 from a copy uploaded to the project; its fidelity to the live page is unchecked. The article is not ours; the author's page is authoritative. Used as the method source for deconstruction, not as endorsement.

## Conversion notes

**You're Stupid.** The PDF's font `YZASSZ+Utsaah` has a corrupted character map: extraction returns every lowercase letter shifted by 6 (`chr(code-6)`), plus wrong curly quotes. A plain extraction is therefore unusable. The text was decoded per character, cross-checked page by page against OCR, and jumbled spots were checked against page images. The table of contents, chapter titles and illustrations are images and were transcribed by eye. Page markers are not in the text.

**The Absurdity of Philosophy.** Fonts are standard (WinAnsi/Identity-H with Unicode maps); no shift was found. Extracted text reads as normal English (common-word share about 0.33) and remark 105 matches the page text (printed p. 161 was also checked against the page image earlier). Known quirks, left as extracted: some apostrophes in quoted passages appear as `‟` or `„`, symbol-font characters appear as private-use code points, and running headers and page numbers are interleaved with the text. The PDF is the authority.
