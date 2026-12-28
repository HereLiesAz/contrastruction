# Lessons

## 2026-12-28 contrastruction is not explaining-away; deconstruction is not dissection
- Correction from Az: contrastruction is possible only after deconstruction, which frees the reading from an unjust semantic bias. Examples that merely found an agreeable reading, or framed it as a rebuttal, were wrong.
- Rule: every contrastruction example and record shows (a) the deconstruction that lifts the privilege, then (b) the choice that leaves the default because of it. Enforced by `check_record.py` (`freed`, `default`, `differance`) and `tests/test_dependency.py`.
- Rule: deconstruction is Derrida's. Never write it as taking apart, reducing, destroying or debunking; it discards and refutes nothing. `tests/test_dependency.py::Wording` fails on such phrasing.
- Differance is one step, 5b (between hierarchy and second reading): the signified trusted without justification, its sign, and the quoted passage that betrays the dependence. Az corrected an attempt to make that a second step. Spelling "deferance" was read as différance; confirm with Az.
- Before editing a slice of a source file by index, check what lies between the markers (an `assign_validate` was deleted once that way; tests caught it).

## 2026-12-28 contrastruction is three deconstructions
- Correction from Az: contrastruction takes two separate deconstructions (the opposing text, then your own), then a third that reads them against and with each other. The result is at least common ground, and the checker requires it. This supersedes the "freed reading" framing where they differ.
- Rule: no contrastruction record without `own` and `joint` (common ground non-empty, quotes exact in each text, sides matching the two deconstructions). Enforced by `check_record.py` and `tests/test_dependency.py::ThreeDeconstructions`.
- Rule: the three stages are coarse placeholders. Do not invent finer steps; Az will break them down. Open questions are in `docs/method.md`.
- Check the checker's source argument: betrayal quotes are checked against the opposing text (`resisted`), not the whole input, once there are two texts.
