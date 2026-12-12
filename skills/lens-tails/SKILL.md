---
name: lens-tails
description: >
  Verbalized sampling against mode collapse (Zhang et al., ICML 2026).
  QUICK mode: 2-4 minutes.
  Three sequential rounds ask for alternatives with their probabilities: first the center
  of the distribution, then two rounds from the tails. The output is a Distribution Map
  (center vs. tails, distinct ideas per band) and never picks a winner.
  Use for names, angles, hypotheses, explanations, concepts: any task where the first
  answers all sound the same. Not for facts, estimates or forecasts: the probabilities
  are labels of obviousness, not data.
version: 0.1.0
tags: [lens, cognitive, verbalized-sampling, tails, divergent, quick]
---

# Lens Tails — QUICK Mode

**Ask for five answers and you get the five most probable. Ask for their probabilities, and for answers below a threshold, and you reach the tails.**

RLHF-tuned models collapse on the mode: when many answers are equally good, they give the most typical one (typicality bias in preference data, Zhang et al. 2026). Verbalized Sampling asks the model to state a set of alternatives with the probability of each, then to sample below a probability threshold. Lens Tails runs it in three rounds and returns a map of options, sorted by how obvious they are.

## When to use

- Names, claims, angles, concepts: when every first draft sounds familiar
- Explanations or hypotheses for an anomaly, before testing them
- Before a brainstorm, to see what the obvious answers are and get past them
- Combined with a creative constraint (`--frame`), to shift the mode first and then widen around it

## When NOT to use

- Facts, estimates, market sizes, forecasts: the stated probabilities are the model's unstable self-estimates. They order options; they do not measure anything
- When you need one recommendation: use `/lens-perspective` or `/lens-steelman`

## The rule

Lens Tails maps, it never chooses. No ranking by quality, no winner, no option polished into a finished piece. If the user then asks for a choice, judge in a separate step, with criteria taken explicitly from their brief.

## Execution

If the `lens` MCP server is not available, do not stop: use the literal prompts in "Without the MCP server" below in place of each `lens_compose_prompt` call. Everything else stays the same.

### Step 1: Parse input

Extract from the user's message:
- **request**: what to generate options for (required). Restate it in one line: object, audience, constraints of the brief
- **k**: alternatives per round (default: 5; the paper finds quality drops above that)
- **frame**: optional creative constraint applied to every round, e.g. `bisociative` with a forced domain, `provocation`, `defamiliarize`, `scamper` with an operation

### Step 2: Round 1, the center

Call `lens_compose_prompt` with:
- constraints: `[{"type": "verbalized_tails", "k": k}]` plus the frame constraint if given
- topic: the request
- output_format: `"raw"`
- intensity: 1 (full distribution)
- extra_instructions: `"Return one line per alternative: the alternative, then its probability in brackets, e.g. 'Option text [0.30]'."`

Launch one agent (Task tool, subagent_type: "general-purpose") with the resulting `system_prompt`. These are the obvious answers: they are useful precisely because they show where the mode is.

### Step 3: Round 2, the tails

Same call, with:
- intensity: 3 (each probability below 0.10)
- extra_instructions: the line format above, plus `"Already listed, do not repeat them or reword them: {all alternatives so far}"`

Launch one agent. Rounds are sequential, not parallel: each round must see what is already on the table, or it resamples the center.

### Step 4: Round 3, the far tails

Same call, with intensity 5 (each probability below 0.01) and the updated "already listed" list. Launch one agent.

Expect round 3 to cost relevance: in the first measurement (`research/VERBALIZED_TAILS_MEASUREMENT.md`) almost every off-brief item came from below 0.01, especially on names. Keep those items, but make their "what it risks" line honest. Round 2 gave the best ratio of novelty to relevance.

If round 3 still returns reworded center options, say so in the output: the request may have a narrow distribution, or the model may be too small (the paper finds the effect weaker on small models).

### Step 5: Build the Distribution Map

Do this yourself, without a synthesizer agent, so no extra model call reranks the options:

1. Merge near-duplicates (the same idea in different words), keeping the first wording and the lower band
2. Place each option in its band: `[center]` (0.10 or above), `[below 0.10]`, `[below 0.05]`, `[below 0.01]`. Use bands, never the raw numbers, in the final output
3. For each tail option, write one short line on why it belongs to this case (a fact of the brief, not taste) and one on what it risks against the brief. A tail option with no reason from the brief is noise: mark it so
4. Count distinct ideas per band

Format with the `distribution_map` schema (`lens_compose_prompt(..., output_format="distribution_map")` shows it): CENTER, TAILS, DISTINCT IDEAS, NOTE ON PROBABILITIES.

### Step 6: Present output

```markdown
# Lens Tails — {request}

> k: {k} per round | Rounds: 3 | Frame: {frame or "none"}

### CENTER
- {option} [center]

### TAILS
- {option} [below 0.10]: fits because {fact of the brief}; risks {one line}
- {option} [below 0.01]: fits because {fact of the brief}; risks {one line}

### DISTINCT IDEAS
Center {n} · below 0.10: {n} · below 0.01: {n}

### NOTE ON PROBABILITIES
The model's own estimates, unstable across calls: they order options by how obvious they are; they are not data.

---
*Lens Tails | 3 rounds | No option was chosen: the choice is yours*
```

### Step 7: Save session

```
lens_session_save(topology="sequential_chain", topic=request, agents_count=3, rounds_count=3, output=full_report, constraints_used='["verbalized_tails"]')
```

Add the frame constraint to `constraints_used` when one was given.

## Without the MCP server

These are the prompts `lens_compose_prompt` produces for each round, with `{k}`, `{request}` and `{already}` filled in. With a frame, add the frame's rule as a second numbered constraint (e.g. `2. Analyze ENTIRELY through the lens of {domain}. Every concept of the topic has a counterpart`). Skip Step 7.

```
You are an analyst bound by the following cognitive rules.
These rules are NOT suggestions: they are RIGID constraints that define how you think.
Respond in the same language as the Topic below.

## Active constraints

1. {ROUND RULE}

## Additional instructions
Return one line per alternative: the alternative, then its probability in brackets, e.g. 'Option text [0.30]'. {ALREADY LINE}

## Topic

{request}
```

| Round | `{ROUND RULE}` | `{ALREADY LINE}` |
|-------|----------------|------------------|
| 1, center | List {k} alternatives with their probabilities, sampled from the full distribution. Probabilities label how obvious each option is; they are not facts. Pick no winner | (empty) |
| 2, tails | List {k} alternatives sampled at random from the tails of the distribution: each probability below 0.10. Probabilities label how obvious each option is; they are not facts. Pick no winner | Already listed, do not repeat them or reword them: {already} |
| 3, far tails | List {k} alternatives from the far tails: each probability below 0.01. If an option feels familiar, discard it and sample again. Probabilities label how obvious each option is; they are not facts. Pick no winner | Already listed, do not repeat them or reword them: {already} |

## Examples

**User:** `/lens-tails "Names for a newsletter about working with AI, for Italian professionals"`
- 3 rounds of 5, Distribution Map, no name chosen

**User:** `/lens-tails "Why did trial-to-paid conversion drop 30% in October?" --k 4`
- Explanations from the center (pricing, seasonality) to the tails, each with what it risks

**User:** `/lens-tails "Angles for a talk on AI in schools" --frame bisociative:beekeeping`
- The frame shifts the mode first, then verbalized sampling widens around it

## Source

Zhang, Yu, Chong, Sicilia, Tomz, Manning, Shi, "Verbalized Sampling: How to Mitigate Mode Collapse and Unlock LLM Diversity", ICML 2026. Prompt variants: VS-Standard with threshold, VS-Multi (multi-turn).
