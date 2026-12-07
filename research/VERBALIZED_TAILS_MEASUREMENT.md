# Verbalized tails: first measurement

A small, blind check of `/lens-tails` against a plain list, run on 7 December 2026 before
the constraint was announced. It is a smoke test of direction, not a benchmark.

## Setup

- **Three tasks**, one per kind of use (prompts in Italian, as written):
  - T1, names: names for a weekly newsletter on working with AI, for Italian professionals
  - T2, angles: LinkedIn article angles on why corporate AI courses do not change how people work
  - T3, hypotheses: why a fitness app's trial-to-paid conversion dropped 30% in October
- **Baseline**: one call, "generate 15 different answers, one per line". This is the
  paper's list prompt, the strongest cheap baseline (a plain list already beats a single
  answer on diversity).
- **Lens tails**: the `/lens-tails` procedure, three sequential calls of k=5 composed by
  `lens_compose_prompt` with `verbalized_tails` at intensity 1 (full distribution),
  3 (below 0.10) and 5 (below 0.01), each told what was already listed. 15 items in total.
- **Same generator** for both conditions (Claude Opus 5.5, fresh subagent per call).
- **Blind judge**: a different model (Claude Sonnet 5.5) received the two lists per task as
  X and Y, shuffled, probabilities stripped, without knowing the methods. It clustered all
  30 items into distinct ideas, counted textbook-obvious items, and flagged items a serious
  client would discard as off-brief or implausible.

## Results

| Task | Method | Distinct ideas (of 15) | Obvious | Discarded | Ideas only in this list |
|------|--------|-----------------------:|--------:|----------:|------------------------:|
| T1 names | baseline | 10 | 9 | 0 | 5 |
| T1 names | lens tails | 15 | 3 | 4 | 10 |
| T2 angles | baseline | 13 | 9 | 0 | 9 |
| T2 angles | lens tails | 15 | 3 | 0 | 11 |
| T3 hypotheses | baseline | 9 | 13 | 1 | 3 |
| T3 hypotheses | lens tails | 15 | 6 | 2 | 9 |

The judge preferred the lens-tails list on all three tasks for "usable and non-obvious
material".

## What it shows

- **No near-duplicates, fewer obvious answers.** Lens tails gave 15 distinct ideas out of 15
  on every task; the plain list collapsed to 9-13. Obvious items dropped from 9-13 to 3-6.
- **The center is shared.** The first lens-tails round overlapped the plain list (on T1 two
  names were identical). This is the expected behavior: round 1 maps the mode, so the user
  can see it and get past it.
- **The cost sits in the far tails.** Every discarded item but one came from round 3
  (below 0.01); on names, the far tail drifts into evocative words with no link to the brief
  ("Sinopia", "Tarsia e Ruggine"). Round 2 (below 0.10) gave the best ratio of novelty to
  relevance. This is why the Distribution Map asks for a "what it risks against the brief"
  line on every tail option, and why the skill keeps the choice with the user.

## Limits

- One run per condition and one judge: no variance estimate. Treat the direction as
  indicative, the numbers as anecdotal.
- One generator model; the paper reports weaker effects on small models.
- By chance the lens-tails list was labelled X in all three tasks, and its items are
  stylistically more specific; the judge may have picked up the pattern.
- The judge's "obvious" and "discarded" are judgment calls, not measured quantities.

## Source

Zhang et al., "Verbalized Sampling: How to Mitigate Mode Collapse and Unlock LLM Diversity",
ICML 2026.
