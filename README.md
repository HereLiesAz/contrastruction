# Contrastruction

An AI skill that makes a language model actually perform deconstruction, then contrastruction, as a normal part of producing an answer. Not explain them. Do them.

LLMs describe methods fluently and then answer exactly as they always did. This project builds the method so that its effects show up in the answer: a term split into its senses, the real point of disagreement located, a hidden premise surfaced, a draft position changed.

## The method, briefly

- **Deconstruction** (philosophical sense, per Derrida; not dissection, reduction, destruction or debunking) is run as the Morningstar step list with differance added: read, find the distinction, find the privileged side, find the double entendre first (there always is one), then force the deferral (differance: a reading under which the favored side fails and the unfavored side succeeds, so the reader, betraying their own bias for the favored side, defers to the other; docs/differance-p7.md), derive a second reading that shows the first is not the only one, record the residue. Nothing is refuted or discarded. It is run on the opposing text and, separately, on the model's own position.
- **Contrastruction** (Jeff Smith-Luedke) is possible only after deconstruction, which frees the reading from an unjust semantic bias. It takes three deconstructions: of the opposing text, of your own text separately, and a third that reads the two against and with each other, whose result is at least common ground. It then re-reads the position you resist, without changing its words, under an ambiguous sense or context that makes it agreeable, rooted in that common ground. One method, two uses: reshaping yourself, and engaging another party.
- Failing to find common ground or an agreeable reading is a logged skill failure, not an accepted outcome.
- The three stages are coarse placeholders. Each will be broken into granular steps; open questions are in [docs/method.md](docs/method.md).

~~~
prompt -> gate -> draft -> deconstruct (opposing text) -> deconstruct (own position) -> third deconstruction (common ground) -> contrastruct -> revise -> answer
~~~

## Status

Skill v0 exists in `skills/contrastruct/`. Evaluation so far is one smoke test only: `skills/contrastruct/tests/pilot-001/` (10 prompts, one model, scored by the builder, not blind, mechanical checks only). It is not evidence that the skill works. A LoRA adapter is planned only as a fallback, if the skill cannot make the behavior work.

## Layout

~~~
sources/                   the two books (PDF and text) with conversion notes
docs/                      definition, method, skill design, test plan, LoRA fallback, decisions
skills/contrastruct/
  SKILL.md                 trigger, gate, procedure, record format
  references/              method sources and worked examples
  scripts/check_record.py  mechanical checks on a reasoning record
  tests/cases.json         seed test targets with expected outcomes
contrastruct/              scripted pipeline (CLI, backends, Otherwise adapter, prompts)
tests/                     unit tests for the pipeline: python3 -m unittest discover -s tests -t .
~~~

Start with [docs/README.md](docs/README.md). Decisions and open questions: [docs/decisions.md](docs/decisions.md).

## Sources

The two books by Jeff Smith-Luedke are in [`sources/`](sources/README.md), included with the author's permission. A snapshot of Morningstar's article is there too (dated, with a link to the original). The other texts are not included and are referenced only:

- Jeff Smith-Luedke, *The Absurdity of Philosophy* (2008). Remark 105, pp. 160-162, is where contrastruction originates.
- Jeff Smith-Luedke, *you're stupid*. Chapter "Contrastruction", pp. 214-223 (inferred from its table of contents).
- Chip Morningstar, "How To Deconstruct Almost Anything" (1993), snapshot in `sources/`. Used as the method source, not as endorsement.
- Jacques Derrida, "Structure, Sign, and Play in the Discourse of the Human Sciences". Optional background only.

Quotations in `docs/` are short, attributed excerpts, with page references. Every claim that goes beyond the sources is marked `[INFERRED]` or `[EXT]`.

## Scripted pipeline

`python3 -m contrastruct "<text>"` runs the whole procedure as code, with one model call per judgment step, validators between steps, retry, failure logging, and the final `check_record.py`. Backends are pluggable (Claude API via `ANTHROPIC_API_KEY`, any OpenAI-compatible server, or replay). The Otherwise engine is an optional evidence source. See [docs/pipeline.md](docs/pipeline.md). Prototype: mechanics tested, not yet run against a live model.

## Using the skill

Copy `skills/contrastruct/` into a Claude skills directory. To check a record: `python3 skills/contrastruct/scripts/check_record.py record.json source.txt`.
