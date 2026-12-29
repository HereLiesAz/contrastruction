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

## Encyclopedia and forum material (added 2026-12-29)

All three were saved as web pages by Az and uploaded to the project; text extracted by script from the saved HTML. None was compared against the live page. Each file opens with a provenance header (URL, retrieval date, what was removed).

| File | What it is | Tier |
|---|---|---|
| `Britannica - Deconstruction.txt` | Encyclopaedia Britannica, "Deconstruction" (Britannica Editors, revised by Brian Duignan; page dated 2026-11-01). Article body only; the page's machine-generated "Britannica AI" summaries are removed. | Secondary, encyclopedic |
| `forum/r-askphilosophy - Literary Deconstruction and its Dependence on Other Analyses.txt` | Reddit thread (12 years old). Includes the comment Az linked (cowi3qw, Marshmlol) and a reply quoting Derrida, *Of Grammatology* p. 158 ("The Exorbitant Question of Method"). | Opinion |
| `forum/r-CriticalTheory - Good Examples for deconstruction in action.txt` | Reddit thread (12 years old). Reading recommendations, and a translated German-Wikipedia step list for deconstruction. | Opinion |

How they relate to the other sources:

- **Britannica** is a definition and a pair of standard worked examples (Rousseau, nature/culture; Derrida, speech/writing), both stated as *displacement, not reversal*. That supports the second reading in Morningstar's steps and the project's rule that deconstruction is not inversion. It is not a method text: it gives no steps. Three short quotations are in `evals/real/examples.json` (R14 to R16, tier `secondary_quote`).
- **Morningstar** stays the step source. Britannica and the forum material are consistent with his steps but add none.
- **Culler** (*On Deconstruction*): one forum comment quotes it (p. 22, structuralists/post-structuralists) and several recommend it. Second-hand; the project's own copy governs.
- **Derrida**: the askphilosophy reply quotes *Of Grammatology* p. 158 on the doubling commentary followed by a second reading. Unchecked against the book. A lead for the primary-source version (D-P), not a quotation to rely on.
- **Forum threads** are opinion. Nothing in them is used as a worked example or in `evals/real/`.

### Wording that frames deconstruction as dissection, reduction or destruction (flagged, not adopted)

- Britannica, introduction: "In popular usage the term has come to mean a critical dismantling of tradition and traditional modes of thought." The article reports this as popular usage; its own account (displace, not reverse; show a construction) is the opposite.
- askphilosophy, last reply: "the reader must know what they're dismantling"; "Deconstruction breaks through those guardrails". The same reply also says the second reading "contains the recuperation of what is said", which does not fit "dismantling".
- askphilosophy, a reply: "you crack open a text and find the hidden meaning" is offered as what deconstruction is *not*. The original post's "structuralism is, in reality, deconstructing literature ... breaks literature down" uses the word as dissection.
- CriticalTheory, a linked exercise is described as "breaking the poem down", and the translated Wikipedia steps include "reversing and weakening the found pairs of opposites", which is only the first of two moves.
- askphilosophy, Marshmlol: "inversion/destabilizing" then "suspension of the binary" matches the two-move account; "nothing means anything" is shorthand the same comment immediately qualifies.

None of this wording should be copied into the skill, the training data or the definition.
